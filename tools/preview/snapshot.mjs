// Renders every docs page from a running `archbee dev` server into
// static HTML files. Runs in the pull request build workflow, where the
// checked out code is untrusted. The output is sanitized later by
// build_site.py before it is published.
//
// Usage:
//   node tools/preview/snapshot.mjs --base-url http://localhost:3000 --docs docs --out /tmp/preview/pages

import fs from 'node:fs/promises';
import path from 'node:path';
import process from 'node:process';
import { chromium } from 'playwright';

function parseArgs(argv) {
  const args = { baseUrl: 'http://localhost:3000', docs: 'docs', out: 'preview/pages', timeout: 30000 };
  for (let i = 0; i < argv.length; i += 2) {
    const key = argv[i];
    const value = argv[i + 1];
    if (!key.startsWith('--') || value === undefined) {
      throw new Error(`Invalid argument: ${key}`);
    }
    if (key === '--base-url') args.baseUrl = value;
    else if (key === '--docs') args.docs = value;
    else if (key === '--out') args.out = value;
    else if (key === '--timeout') args.timeout = Number(value);
    else throw new Error(`Unknown argument: ${key}`);
  }
  args.baseUrl = args.baseUrl.replace(/\/+$/, '');
  return args;
}

async function listRoutes(docsDir) {
  const routes = [];
  async function walk(dir) {
    const entries = await fs.readdir(dir, { withFileTypes: true });
    for (const entry of entries) {
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) {
        if (entry.name === 'files') continue;
        await walk(full);
      } else if (entry.isFile() && entry.name.endsWith('.md')) {
        const rel = path.relative(docsDir, full).split(path.sep).join('/');
        routes.push(rel.slice(0, -3));
      }
    }
  }
  await walk(docsDir);
  routes.sort((a, b) => {
    if (a === 'Welcome') return -1;
    if (b === 'Welcome') return 1;
    return a.localeCompare(b);
  });
  return routes;
}

async function inlineStyles(page) {
  // Replace styles served by the dev server with inline <style> tags.
  // Linked stylesheets are embedded as raw CSS; inline style elements are
  // serialized through CSSOM because some UI libraries (emotion) add rules
  // at runtime with insertRule(), which does not show up in textContent.
  // External stylesheets (fonts, icons) keep their https URLs.
  const collected = await page.evaluate(async () => {
    const shared = [];
    const pageCss = [];
    const localHrefs = new Map();
    for (const sheet of document.styleSheets) {
      const owner = sheet.ownerNode;
      if (sheet.href) {
        const url = new URL(sheet.href);
        if (url.origin !== location.origin) continue;
        if (!localHrefs.has(url.href)) {
          try {
            const response = await fetch(url.href);
            localHrefs.set(url.href, response.ok ? await response.text() : null);
          } catch {
            localHrefs.set(url.href, null);
          }
        }
        const text = localHrefs.get(url.href);
        if (text) shared.push(text);
        continue;
      }
      let text = null;
      try {
        const rules = sheet.cssRules;
        if (rules && rules.length > 0) {
          text = [...rules].map((rule) => rule.cssText).join('\n');
        } else if (owner && owner.tagName === 'STYLE') {
          text = owner.textContent || '';
        }
      } catch {
        if (owner && owner.tagName === 'STYLE') text = owner.textContent || '';
      }
      if (text && text.trim()) pageCss.push(text);
    }
    for (const style of document.querySelectorAll('style')) {
      if (!style.sheet && style.textContent && style.textContent.trim()) {
        pageCss.push(style.textContent);
      }
    }
    return { shared, pageCss };
  });
  await page.evaluate(({ shared, pageCss }) => {
    for (const link of document.querySelectorAll('link[rel="stylesheet"]')) {
      const href = link.getAttribute('href') || '';
      if (href.startsWith('/') || href.startsWith(location.origin)) link.remove();
    }
    for (const style of document.querySelectorAll('style')) style.remove();
    for (const [kind, texts] of [['shared', shared], ['page', pageCss]]) {
      for (const text of texts) {
        const style = document.createElement('style');
        style.setAttribute('data-preview-css', kind);
        style.textContent = text.replace(/<\/style/gi, '<\\/style');
        document.head.appendChild(style);
      }
    }
    for (const el of document.querySelectorAll('script, noscript, template')) el.remove();
    for (const link of document.querySelectorAll('link:not([rel="stylesheet"])')) link.remove();
  }, collected);
}

async function renderRoute(context, route, args) {
  const page = await context.newPage();
  try {
    const url = `${args.baseUrl}/${route.split('/').map(encodeURIComponent).join('/')}`;
    const response = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: args.timeout });
    if (response && !response.ok()) {
      throw new Error(`HTTP ${response.status()} for ${url}`);
    }
    await page.waitForFunction(
      () => document.querySelector('.archbee-editor-v2') !== null,
      null,
      { timeout: args.timeout },
    );
    // Give interactive blocks (tabs, embeds, math) a moment to finish rendering.
    await page.waitForTimeout(500);
    const empty = await page.evaluate(() => {
      const editor = document.querySelector('.archbee-editor-v2');
      return editor === null || (editor.innerText || '').trim().length === 0;
    });
    if (empty) console.warn(`WARNING ${route}: editor rendered without text`);
    await inlineStyles(page);
    const html = await page.content();
    return html;
  } finally {
    await page.close();
  }
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const routes = await listRoutes(args.docs);
  if (routes.length === 0) throw new Error(`No markdown files found in ${args.docs}`);

  const browser = await chromium.launch({
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
  });
  const context = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    serviceWorkers: 'block',
  });
  // The dev server only needs loopback traffic. Block everything else so the
  // snapshot does not depend on external CDNs and cannot leak page views.
  await context.route('**/*', (route) => {
    const requestUrl = route.request().url();
    if (requestUrl.startsWith(`${args.baseUrl}/`) || requestUrl === args.baseUrl) {
      return route.continue();
    }
    return route.abort();
  });

  const rendered = [];
  const failed = [];
  try {
    for (const route of routes) {
      let html = null;
      let lastError = null;
      for (let attempt = 1; attempt <= 2 && html === null; attempt += 1) {
        try {
          html = await renderRoute(context, route, args);
        } catch (error) {
          lastError = error;
        }
      }
      if (html === null) {
        failed.push({ route, error: String(lastError && lastError.message ? lastError.message : lastError) });
        console.error(`FAILED ${route}: ${failed[failed.length - 1].error}`);
        continue;
      }
      const target = path.join(args.out, ...route.split('/'), 'index.html');
      await fs.mkdir(path.dirname(target), { recursive: true });
      await fs.writeFile(target, html, 'utf8');
      rendered.push(route);
      if (rendered.length % 10 === 0 || rendered.length === routes.length) {
        console.log(`Rendered ${rendered.length}/${routes.length} pages`);
      }
    }
  } finally {
    await context.close();
    await browser.close();
  }

  if (failed.length > 0) {
    console.error(`${failed.length} page(s) failed to render:`);
    for (const item of failed) console.error(`  ${item.route}: ${item.error}`);
    process.exitCode = 1;
    return;
  }
  console.log(`Snapshot complete: ${rendered.length} pages in ${args.out}`);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
