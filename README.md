# Flipper One Documentation sources

![Flipper One Developer Portal](https://cdn.flipper.net/flipper-one-developer-portal-splash.jpg)

This repository is part of the [Flipper One — Docs](https://docs.flipper.net/one/resources/about-docs) sub-project (also called the Developer Portal). It contains the documentation source files used to generate the [Flipper One Developer Portal](https://docs.flipper.net/one).

## Links

* **Developer Portal:** [docs.flipper.net/one](https://docs.flipper.net/one)
* [**Sub-project overview**](https://docs.flipper.net/one/resources/about-docs)
* [**Task tracker**](https://github.com/orgs/flipperdevices/projects/10)
* [**Miro templates**](https://miro.com/app/board/uXjVJ6y839o=/)
* [**Figma templates**](https://www.figma.com/design/HcwlmmIJlW4LoiQu4RtwwH/Flipper-One-%E2%80%94-Docs?node-id=0-1&p=f&t=aYrPCUA166BloJuV-0)

## How to contribute

This repository contains the source files from which the Developer Portal is generated. You can contribute by editing existing pages and creating new ones.
1. Read [How to contribute](https://docs.flipper.net/one/resources/about-docs#how-to-contribute).
2. Fork this repository.
3. Edit Markdown files (Read the [Markup reference](https://docs.flipper.net/one/resources/about-docs/markup-reference)).
4. Create a pull request.

### DCO sign-off

Every commit must include a `Signed-off-by` line in its message to pass the Developer Certificate of Origin (DCO) check. By signing off, you confirm that you have the right to submit your contribution under the project's license.

Add the sign-off automatically with the `-s` option:

```bash
git commit -s -m "Update documentation"
```

Git appends `Signed-off-by: Your Name <your@email.com>` using the name and email configured in Git.

## Automation

Six GitHub Actions in [`.github/workflows/`](.github/workflows/) run automatically:

- **Update Open-tasks page** runs every hour. It runs the [`tools/generate_open_tasks.py`](tools/generate_open_tasks.py) script, which collects all issues labeled `help wanted` across all Flipper One repositories and regenerates [`docs/Open-tasks.md`](docs/Open-tasks.md) — published as the [Open Tasks](https://docs.flipper.net/one/open-tasks) page. Don't edit that file by hand.
- **Validate** runs on every pull request and on every push to `public-release`. It uses the Archbee CLI (`archbee validate` and `archbee broken-links`) to check `archbee.json` and the docs structure and to find links to missing files. It also runs [`tools/validate_docs.py`](tools/validate_docs.py) to check that internal links and images point to existing files and that anchors match real headings.
- **Test Open Tasks generator** runs when files in `tools/`, `requirements.txt`, or the workflow itself change. It type-checks the scripts in `tools/` with mypy and runs the unit tests for the Open Tasks generator (`tools/test_generate_open_tasks.py`) and the docs validator (`tools/test_validate_docs.py`).

  To run the Open Tasks generator locally, install the Python dependencies from [`requirements.txt`](requirements.txt) first.
- **Render docs preview**, **Publish docs preview**, and **Remove docs preview** handle pull request previews. **Render docs preview** runs when a pull request changes files in `docs/`, `archbee.json`, or `tools/preview/`. It starts the Archbee preview server, saves every page as static HTML with Playwright, and uploads the pages as an artifact. **Publish docs preview** runs after it as a `workflow_run` workflow with write access, sanitizes the pages in [`tools/preview/build_site.py`](tools/preview/build_site.py), pushes them to the `gh-pages` branch under `pr/<number>/`, and updates a bot comment on the pull request with the preview link. **Remove docs preview** deletes that directory when the pull request closes.

  Previews need GitHub Pages served from the `gh-pages` branch. On a repository where Pages is not enabled yet, the first publish creates the branch, then a maintainer enables Pages once (Settings, Pages, Deploy from a branch, `gh-pages`, root). Until then preview links return 404, and the next push publishes them again. Previews are static snapshots with scripts disabled: tabs show all panels, and search, the theme switch, and collapsible sidebar sections do not work. Links between docs pages stay inside the preview, while uploaded images and files load from the pull request commit on GitHub (from the fork for fork pull requests).

## Publishing

Publishing is handled by Archbee's GitHub integration, not a GitHub Action. Every merge to the `public-release` branch triggers Archbee to rebuild and publish the live site at [docs.flipper.net/one](https://docs.flipper.net/one).

## Files structure

```
flipperone-docs/
├── .github/
│   └── workflows/
│       ├── preview-cleanup.yml    # Removes previews for closed pull requests
│       ├── preview-publish.yml    # Sanitizes and publishes previews to gh-pages
│       ├── preview-render.yml     # Renders docs pages for pull request previews
│       ├── test-open-tasks-generator.yml # Tests Open Tasks generator
│       ├── update-open-tasks.yml  # Regenerates Open-tasks.md
│       └── validate.yml           # Validates docs structure and links on PRs
├── archbee.json                   # Sidebar hierarchy + Archbee integration settings
├── README.md                      # Repository overview
├── tools/
│   ├── preview/
│   │   ├── build_site.py          # Sanitizes rendered pages into the static preview site
│   │   ├── package-lock.json      # Lockfile for the preview renderer
│   │   ├── package.json           # Playwright dependency for the preview renderer
│   │   └── snapshot.mjs           # Renders all docs pages with Playwright
│   ├── table_to_archbee/
│   │   └── convert_table_html.py  # Converts complex Markdown tables to Archbee-compatible HTML
│   ├── validate_docs.py           # Checks internal links, anchors, and image paths
│   └── generate_open_tasks.py     # Generates Open-tasks.md from GitHub issues
└── docs/
    ├── Welcome.md                 # Main page at docs.flipper.net/one
    ├── How-to-join.md
    ├── Open-tasks.md              # Auto-generated — do not edit manually
    ├── general/                   # Tech specs, controls, and features
    ├── hardware/                  # 🔌 Hardware sub-project
    ├── mechanics/                 # ⚙️ Mechanics sub-project
    ├── cpu-software/              # 🐧 Linux (CPU Software) sub-project
    ├── mcu-firmware/              # 🕹️ MCU Firmware sub-project
    ├── user-interface/            # 🎨 User Interface sub-project
    ├── testing/                   # 🧪 Testing sub-project
    ├── resources/
    │   ├── docs/                  # Docs sub-project
    │   └── rockchip/              # Rockchip RK3576 reference
    └── files/
        ├── pics/                  # Images and other assets
        └── icons/                 # OS / brand icons used in docs
```

Each section's pages are listed in the sidebar — see [`archbee.json`](archbee.json) for the full hierarchy.
