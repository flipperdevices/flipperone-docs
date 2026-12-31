#!/usr/bin/env python3
"""Builds the static pull request preview site from rendered pages.

The pages come from an untrusted pull request build, so this script treats
them as hostile input: it rebuilds every document from scratch, keeps only
a safe subset of tags and attributes, drops all scripts and event handlers,
rewrites internal links and uploaded files, and adds a CSP that disables
scripts. It runs in the privileged workflow_run workflow without checking
out the pull request code.

Usage:
    python3 tools/preview/build_site.py --pages artifact --output site --pr 123 --sha <40 hex>
"""

from __future__ import annotations

import argparse
import html
import posixpath
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qsl, quote, unquote, urlencode, urlsplit, urlunsplit

REPO = "flipperdevices/flipperone-docs"
LIVE_DOCS = "https://docs.flipper.net/one"

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
    "meta", "param", "source", "track", "wbr",
}

# Tags whose whole content is dropped.
SKIP_CONTENT_TAGS = {
    "script", "noscript", "template", "object", "applet", "frame",
    "frameset", "select", "textarea", "foreignobject",
}

# Tags dropped together with their attributes, but without their content.
DROP_TAGS = {
    "base", "meta", "link", "input", "embed", "param", "slot", "portal",
    "animate", "animatemotion", "animatetransform", "set", "discard",
    "mpath", "handler", "listener",
}

ALLOWED_STYLESHEET_HOSTS = {
    "cdnjs.cloudflare.com", "unpkg.com", "fonts.googleapis.com",
}
ALLOWED_FRAME_HOSTS = {"personal-viewer.365.altium.com"}
ALLOWED_MEDIA_HOSTS = {"cdn.flipperzero.one"}
ALLOWED_IMAGE_HOSTS = {
    "api.archbee.com", "app.archbee.com", "cdn.flipper.net",
    "cdn.flipperzero.one", "cdn.images.archbee.com", "images.unsplash.com",
}
RAW_GITHUB_HOST = "raw.githubusercontent.com"

MAX_PAGES = 500
MAX_PAGE_BYTES = 5_000_000


def build_csp(asset_repo: str) -> str:
    image_sources = [f"https://{host}" for host in sorted(ALLOWED_IMAGE_HOSTS)]
    image_sources.append(f"https://{RAW_GITHUB_HOST}/{asset_repo}/")
    return "; ".join([
        "default-src 'none'",
        "script-src 'none'",
        "object-src 'none'",
        "base-uri 'none'",
        "form-action 'none'",
        "connect-src 'none'",
        f"img-src {' '.join(image_sources)} data:",
        "media-src https://cdn.flipperzero.one",
        "frame-src https://personal-viewer.365.altium.com",
        "style-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com https://unpkg.com https://fonts.googleapis.com",
        "font-src https://fonts.gstatic.com https://cdnjs.cloudflare.com https://unpkg.com data:",
    ])

OVERRIDE_CSS = """
.docs-preview-banner{background:#16181d;color:#f5f6f8;font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;padding:8px 16px;display:flex;flex-wrap:wrap;gap:4px 14px;align-items:center;justify-content:center;border-bottom:3px solid #ff8200}
.docs-preview-banner a{color:#ffb35c;text-decoration:underline}
.docs-preview-banner .docs-preview-sep{opacity:.45}
body{opacity:1!important}
[role="tabpanel"]{display:block!important}
"""


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", required=True, help="Directory with rendered pages")
    parser.add_argument("--output", required=True, help="Directory for the static site")
    parser.add_argument("--pr", required=True, type=int, help="Pull request number")
    parser.add_argument("--sha", required=True, help="Head commit of the pull request")
    parser.add_argument("--repo", default=REPO, help="GitHub repository (owner/name)")
    parser.add_argument("--asset-repo", default=REPO,
                        help="GitHub repository (owner/name) that hosts the uploaded files at --sha")
    parser.add_argument("--landing", default="Welcome", help="Route served at the preview root")
    args = parser.parse_args(argv)
    if args.pr <= 0:
        parser.error("--pr must be positive")
    if not re.fullmatch(r"[0-9a-f]{40}", args.sha):
        parser.error("--sha must be a 40 character lowercase commit SHA")
    for name, value in (("--repo", args.repo), ("--asset-repo", args.asset_repo)):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", value):
            parser.error(f"{name} must look like owner/name")
    return args


def find_pages(pages_dir: Path) -> dict[str, Path]:
    pages_dir = pages_dir.resolve()
    routes: dict[str, Path] = {}
    for index in sorted(pages_dir.rglob("index.html")):
        if index.is_symlink() or any(parent.is_symlink() for parent in index.parents):
            raise SystemExit(f"Refusing to read symlinked path: {index}")
        rel = index.parent.relative_to(pages_dir)
        segments = rel.parts
        if not segments:
            continue
        for segment in segments:
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", segment):
                raise SystemExit(f"Unexpected page directory name: {segment!r} in {rel}")
        routes["/".join(segments)] = index
    if not routes:
        raise SystemExit(f"No rendered pages found in {pages_dir}")
    if len(routes) > MAX_PAGES:
        raise SystemExit(f"Too many pages: {len(routes)} (limit {MAX_PAGES})")
    for route, index in routes.items():
        if index.stat().st_size > MAX_PAGE_BYTES:
            raise SystemExit(f"Page {route} is too large: {index.stat().st_size} bytes")
    return routes


class PageSanitizer(HTMLParser):
    def __init__(
        self,
        *,
        route: str,
        landing: str,
        routes: dict[str, Path],
        prefix: str,
        asset_base: str,
        asset_repo: str,
    ) -> None:
        super().__init__(convert_charrefs=True)
        self.route = route
        self.landing = landing
        self.route_lookup = {name.casefold(): name for name in routes}
        self.prefix = prefix
        self.asset_base = asset_base
        self.asset_repo = asset_repo

        self.current_dir = prefix if route == landing else f"{prefix}/{route}"
        self.title_parts: list[str] = []
        self.body_parts: list[str] = []
        self.shared_styles: list[str] = []
        self.inline_styles: list[str] = []
        self.stylesheets: list[str] = []

        self.in_body = False
        self.in_title = False
        self.in_style = False
        self.style_kind = "page"
        self.style_buf: list[str] = []
        self.skip_depth = 0
        self.stack: list[tuple[str, bool]] = []

    # -- helpers ---------------------------------------------------------

    def _target_dir(self, route: str) -> str:
        return self.prefix if route == self.landing else f"{self.prefix}/{route}"

    def _relative_href(self, target_route: str, suffix: str) -> str:
        target = self._target_dir(target_route)
        rel = posixpath.relpath(target, self.current_dir)
        if rel == ".":
            rel = "./"
        elif not rel.endswith("/"):
            rel += "/"
        return rel + suffix

    def _asset_from_path(self, path: str) -> str | None:
        if path.startswith("/api/assets/files/"):
            rest = path[len("/api/assets/files/"):]
        elif path.startswith("/files/"):
            rest = path[len("/files/"):]
        else:
            return None
        if not rest or rest.startswith("/") or ".." in rest.split("/"):
            return None
        return self.asset_base + quote(rest, safe="/")

    def _resolve_asset(self, src: str) -> str | None:
        src = src.strip()
        if src.startswith("data:image/") and re.match(
            r"data:image/(png|jpe?g|gif|webp);base64,[A-Za-z0-9+/=]+$", src
        ):
            return src
        parsed = urlsplit(src)
        host = (parsed.hostname or "").lower()
        if parsed.scheme in ("http", "https"):
            if host not in ("localhost", "127.0.0.1", "::1"):
                if parsed.scheme == "https":
                    if host in ALLOWED_IMAGE_HOSTS:
                        return src
                    raw_prefix = f"/{self.asset_repo.casefold()}/"
                    if host == RAW_GITHUB_HOST and parsed.path.casefold().startswith(raw_prefix):
                        return src
                return None
            path = unquote(parsed.path)
        elif parsed.scheme == "":
            path = unquote(parsed.path)
        else:
            return None
        return self._asset_from_path(path)

    def _resolve_href(self, href: str) -> str | None:
        raw = href.strip()
        if not raw:
            return None
        if raw.startswith("#"):
            return raw
        parsed = urlsplit(raw)
        scheme = parsed.scheme.lower()
        if scheme in ("javascript", "vbscript", "data", "file", "blob"):
            return None
        if scheme in ("mailto", "tel"):
            return raw
        if scheme not in ("http", "https", ""):
            return None

        host = (parsed.hostname or "").lower()
        local = host in ("localhost", "127.0.0.1", "::1")
        if scheme in ("http", "https") and not local:
            if "localhost:" in raw:
                parts = urlsplit(raw)
                query = [
                    (key, value)
                    for key, value in parse_qsl(parts.query, keep_blank_values=True)
                    if not (key.startswith("utm_") and "localhost" in value)
                ]
                raw = urlunsplit(
                    (parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment)
                )
            return raw

        # Local dev server URL or root relative path: map to a preview route
        # or to a repository file.
        path = parsed.path or "/"
        decoded = unquote(path)
        suffix = ""
        if parsed.query:
            suffix += "?" + parsed.query
        if parsed.fragment:
            suffix += "#" + parsed.fragment

        if decoded.startswith(("/api/assets/files/", "/files/")):
            asset = self._asset_from_path(decoded)
            return asset + suffix if asset else None

        route_path = decoded.lstrip("/").rstrip("/")
        route = None
        if route_path == "":
            route = self.landing
        elif route_path in self.route_lookup.values():
            route = route_path
        else:
            candidate = route_path[:-3] if route_path.endswith(".md") else route_path
            if candidate in self.route_lookup.values():
                route = candidate
            else:
                route = self.route_lookup.get(route_path.casefold())
                if route is None and candidate != route_path:
                    route = self.route_lookup.get(candidate.casefold())
        if route is None:
            return None
        return self._relative_href(route, suffix)

    def _emit(self, text: str) -> None:
        if self.in_body:
            self.body_parts.append(text)

    def _attrs(self, attrs: list[tuple[str, str | None]], keep: set[str] | None = None) -> str:
        out: list[str] = []
        for name, value in attrs:
            lname = name.lower()
            if lname.startswith("on"):
                continue
            if lname in ("href", "src", "srcset", "sizes", "srcdoc", "poster", "xlink:href"):
                continue
            if lname in ("formaction", "formmethod", "action", "ping", "background",
                         "dynsrc", "lowsrc", "manifest", "contenteditable", "autofocus",
                         "accesskey", "xmlns"):
                continue
            if keep is not None and lname not in keep and not lname.startswith(("data-", "aria-")):
                continue
            if value is None:
                value = ""
            value = value.replace("\x00", "")
            out.append(f' {lname}="{html.escape(value, quote=True)}"')
        return "".join(out)

    # -- parser callbacks ------------------------------------------------

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.skip_depth:
            if tag not in VOID_TAGS:
                self.skip_depth += 1
            return
        attr_map = {name.lower(): (value or "") for name, value in attrs}

        if tag in ("html", "head"):
            return
        if tag == "body":
            self.in_body = True
            return
        if tag == "title" and not self.in_body:
            self.in_title = True
            return
        if tag == "style":
            self.in_style = True
            self.style_buf = []
            self.style_kind = attr_map.get("data-preview-css", "page")
            return
        if tag == "link":
            if attr_map.get("rel", "").lower() == "stylesheet":
                href = attr_map.get("href", "")
                parsed = urlsplit(href)
                if parsed.scheme == "https" and (parsed.hostname or "").lower() in ALLOWED_STYLESHEET_HOSTS:
                    self.stylesheets.append(href)
            return
        if tag in ("meta", "base"):
            return

        if tag in SKIP_CONTENT_TAGS:
            self.skip_depth = 1
            return

        if tag == "iframe":
            self._handle_iframe(attr_map)
            self.skip_depth = 1
            return

        if tag in DROP_TAGS:
            if tag not in VOID_TAGS:
                self._push(tag, emitted=False)
            return

        if not self.in_body:
            return

        if tag == "img":
            src = self._resolve_asset(attr_map.get("src", ""))
            if not src:
                return
            keep = {"alt", "title", "width", "height", "class"}
            attrs_out = self._attrs(attrs, keep=keep)
            self._emit(f'<img src="{html.escape(src, quote=True)}"{attrs_out} loading="lazy">')
            return

        if tag in ("video", "audio"):
            src = attr_map.get("src", "")
            if not self._is_allowed_media(src):
                self._push(tag, emitted=False)
                return
            keep = {"style", "width", "height", "controls", "muted", "loop",
                    "autoplay", "playsinline", "preload", "class"}
            attrs_out = self._attrs(attrs, keep=keep)
            self._emit(f'<{tag} src="{html.escape(src, quote=True)}"{attrs_out}>')
            self._push(tag, emitted=True)
            return

        if tag == "source":
            src = attr_map.get("src", "")
            if not self._is_allowed_media(src):
                return
            mime = attr_map.get("type", "")
            type_attr = f' type="{html.escape(mime, quote=True)}"' if re.fullmatch(r"[\w.+-]+/[\w.+-]+", mime) else ""
            self._emit(f'<source src="{html.escape(src, quote=True)}"{type_attr}>')
            return

        if tag == "a":
            attrs_out = self._attrs(attrs, keep={"class", "style", "title", "role"})
            href = attr_map.get("href", "")
            target_attr = ""
            if attr_map.get("target", "") == "_blank":
                target_attr = ' target="_blank" rel="noopener noreferrer"'
            resolved = self._resolve_href(href) if href else None
            if resolved:
                self._emit(f'<a href="{html.escape(resolved, quote=True)}"{attrs_out}{target_attr}>')
            else:
                self._emit(f"<a{attrs_out}>")
            self._push("a", emitted=True)
            return

        attrs_out = self._attrs(attrs)
        self._emit(f"<{tag}{attrs_out}>")
        if tag not in VOID_TAGS:
            self._push(tag, emitted=True)

    def _handle_iframe(self, attr_map: dict[str, str]) -> None:
        src = attr_map.get("src", "")
        parsed = urlsplit(src)
        if parsed.scheme != "https" or (parsed.hostname or "").lower() not in ALLOWED_FRAME_HOSTS:
            return
        keep = {"width", "height", "style", "title", "allowfullscreen", "class"}
        attrs_out = self._attrs(list(attr_map.items()), keep=keep)
        self._emit(f'<iframe src="{html.escape(src, quote=True)}"{attrs_out} loading="lazy"></iframe>')

    @staticmethod
    def _is_allowed_media(src: str) -> bool:
        parsed = urlsplit(src.strip())
        return parsed.scheme == "https" and (parsed.hostname or "").lower() in ALLOWED_MEDIA_HOSTS

    def _push(self, tag: str, *, emitted: bool) -> None:
        self.stack.append((tag, emitted))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag == "iframe":
            self.skip_depth = 0
            return
        if tag not in VOID_TAGS and tag not in ("title", "style", "link", "meta", "base"):
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if self.skip_depth:
            if tag not in VOID_TAGS:
                self.skip_depth -= 1
            return
        if tag in ("html", "head", "body"):
            return
        if tag == "title" and self.in_title:
            self.in_title = False
            return
        if tag == "style":
            if self.in_style:
                css = re.sub(r"</style", r"<\\/style", "".join(self.style_buf), flags=re.IGNORECASE)
                if self.style_kind == "shared":
                    self.shared_styles.append(css)
                else:
                    self.inline_styles.append(css)
            self.in_style = False
            self.style_kind = "page"
            self.style_buf = []
            return
        if tag in VOID_TAGS or tag == "iframe":
            return
        if not self.stack:
            return
        if self.stack[-1][0] == tag:
            _, emitted = self.stack.pop()
            if emitted:
                self._emit(f"</{tag}>")
            return
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                _, emitted = self.stack[index]
                del self.stack[index:]
                if emitted:
                    self._emit(f"</{tag}>")
                return

    # -- text ------------------------------------------------------------

    def handle_data(self, data: str) -> None:
        if self.skip_depth:
            return
        if self.in_title:
            self.title_parts.append(data)
            return
        if self.in_style:
            self.style_buf.append(data)
            return
        if self.in_body:
            self.body_parts.append(html.escape(data, quote=False))

    def handle_comment(self, data: str) -> None:
        return


def render_page(
    raw_html: str,
    *,
    route: str,
    landing: str,
    routes: dict[str, Path],
    prefix: str,
    asset_base: str,
    asset_repo: str,
    repo: str,
    pr: int,
    sha: str,
) -> dict[str, object]:
    parser = PageSanitizer(
        route=route,
        landing=landing,
        routes=routes,
        prefix=prefix,
        asset_base=asset_base,
        asset_repo=asset_repo,
    )
    parser.feed(raw_html)
    parser.close()

    title = " ".join("".join(parser.title_parts).split())
    if not title:
        title = route.replace("/", " ")

    pr_url = f"https://github.com/{repo}/pull/{pr}"
    commit_url = f"https://github.com/{repo}/commit/{sha}"
    banner = (
        '<div class="docs-preview-banner">'
        f"<strong>Preview for pull request #{pr}</strong>"
        '<span class="docs-preview-sep">&middot;</span>'
        f'<span>commit <a href="{html.escape(commit_url, quote=True)}">{sha[:7]}</a></span>'
        '<span class="docs-preview-sep">&middot;</span>'
        f'<a href="{html.escape(pr_url, quote=True)}">pull request</a>'
        '<span class="docs-preview-sep">&middot;</span>'
        f'<a href="{html.escape(LIVE_DOCS, quote=True)}">live docs</a>'
        "</div>"
    )
    return {
        "route": route,
        "title": title,
        "banner": banner,
        "body": "".join(parser.body_parts),
        "shared_styles": parser.shared_styles,
        "styles": parser.inline_styles,
        "stylesheets": list(dict.fromkeys(parser.stylesheets)),
    }


def assemble_document(page: dict[str, object], current_dir: str, prefix: str, csp: str) -> str:
    title = html.escape(str(page["title"]), quote=False)
    assets_dir = posixpath.relpath(f"{prefix}/assets", current_dir)
    stylesheet_href = f"{assets_dir}/preview.css"
    head_parts = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta name="robots" content="noindex">',
        f'<meta http-equiv="Content-Security-Policy" content="{html.escape(csp, quote=True)}">',
        f"<title>{title}</title>",
    ]
    for href in page["stylesheets"]:  # type: ignore[union-attr]
        head_parts.append(f'<link rel="stylesheet" href="{html.escape(str(href), quote=True)}">')
    head_parts.append(f'<link rel="stylesheet" href="{html.escape(stylesheet_href, quote=True)}">')
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en" class="h-full light ab-custom-palette">\n'
        "<head>\n" + "\n".join(head_parts) + "\n</head>\n"
        '<body class="h-full antialiased">\n'
        f"{page['banner']}\n{page['body']}\n"
        "</body>\n</html>\n"
    )


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    pages_dir = Path(args.pages)
    output_dir = Path(args.output)
    routes = find_pages(pages_dir)
    landing = args.landing if args.landing in routes else sorted(routes)[0]
    prefix = f"pr/{args.pr}"
    asset_base = f"https://raw.githubusercontent.com/{args.asset_repo}/{args.sha}/docs/files/"
    csp = build_csp(args.asset_repo)
    output_root = output_dir.resolve()

    pages: list[dict[str, object]] = []
    unique_shared: dict[str, None] = {}
    unique_styles: dict[str, None] = {}
    for route, source in routes.items():
        if source.stat().st_size > MAX_PAGE_BYTES:
            print(f"Page {route} is too large: {source.stat().st_size} bytes", file=sys.stderr)
            return 1
        try:
            raw = source.read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            print(f"Skipping {source}: not UTF-8 ({error})", file=sys.stderr)
            return 1
        page = render_page(
            raw,
            route=route,
            landing=landing,
            routes=routes,
            prefix=prefix,
            asset_base=asset_base,
            asset_repo=args.asset_repo,
            repo=args.repo,
            pr=args.pr,
            sha=args.sha,
        )
        pages.append(page)
        for css in page["shared_styles"]:  # type: ignore[union-attr]
            unique_shared.setdefault(str(css), None)
        for css in page["styles"]:  # type: ignore[union-attr]
            unique_styles.setdefault(str(css), None)

    stylesheet = output_dir / prefix / "assets" / "preview.css"
    stylesheet_content = (
        "\n".join(unique_shared)
        + "\n"
        + "\n".join(unique_styles)
        + "\n"
        + OVERRIDE_CSS.strip()
        + "\n"
    )
    if output_root not in stylesheet.resolve().parents:
        print(f"Refusing to write outside output directory: {stylesheet}", file=sys.stderr)
        return 1
    stylesheet.parent.mkdir(parents=True, exist_ok=True)
    stylesheet.write_text(stylesheet_content, encoding="utf-8")

    for page in pages:
        route = str(page["route"])
        current_dir = prefix if route == landing else f"{prefix}/{route}"
        document = assemble_document(page, current_dir, prefix, csp)
        if route == landing:
            target = output_dir / prefix / "index.html"
        else:
            target = output_dir / prefix / route / "index.html"
        resolved = target.resolve()
        if output_root not in resolved.parents:
            print(f"Refusing to write outside output directory: {target}", file=sys.stderr)
            return 1
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(document, encoding="utf-8")

    print(f"Built {len(routes)} preview pages for PR #{args.pr} in {output_dir / prefix}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
