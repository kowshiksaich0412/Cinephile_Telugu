# Deploy The Cinephile Telugu

The site is entirely static. Upload the contents of `dist/`, or unzip `public-site.zip` and upload its contents. `index.html` must be at the hosting publish root. No framework, runtime installation, backend, database, CMS or API is needed.

## Prepared output

The image-free upload folder contains 170 standalone reviews, the homepage, editorial/category and policy pages, a custom 404 page, shared CSS/JavaScript, branding assets, robots.txt, sitemap.xml and an optional `_headers` file supported by Netlify/Cloudflare Pages. Reusable templates and their demonstration artwork remain in the authoring workspace and are not uploaded. Original screenshots, private drafts, import data, reports, configuration, scripts and caches are excluded by an explicit file allowlist.

## Preview upload — no production URL required

```text
python scripts/prepare-deployment.py --preview
```

This optimizes static SEO, checks the source, safely replaces `dist/` and `public-site.zip`, checks the public package, and runs a temporary loopback HTTP test. It preserves original publication dates and ratings. The temporary test server is not shipped and is not a website runtime dependency.

The current `site_url` is not configured. The package can be uploaded to obtain a provider's public URL, including a free hosted URL; no purchased domain is required. Preview readiness does **not** mean absolute canonical/social URLs and the production sitemap have been finalized. No fictional URL is inserted.

## Final production preparation

After the intended public URL is known, replace the uppercase value below with that actual HTTPS site root, including any repository subfolder:

```text
python scripts/prepare-deployment.py --site-url "YOUR_ACTUAL_HTTPS_SITE_URL"
```

The command saves the real URL in `seo-config.json`, creates absolute canonical/social/schema URLs and the XML sitemap, enforces production SEO checks, rebuilds the package and verifies it again. It refuses missing or placeholder production URLs unless `--preview` is explicitly used. Once configured, subsequent releases can use:

```text
python scripts/prepare-deployment.py
```

Upload the newly rebuilt package after setting the URL. No tool in this preparation command uploads the site, changes DNS or creates a hosting account.

## Hosting settings

- Choose a static site/manual upload. Publish directory: `dist`. When uploading the ZIP, extract it so there is no extra enclosing folder above index.html.
- Keep ordinary static-file/directory-index routing. There is no SPA or dynamic router; do not add an `/* -> /index.html` rewrite.
- Serve missing URLs with the included 404.html and an actual HTTP 404 status. The error page uses site-root/subfolder-aware asset and navigation links, so deep missing URLs remain styled and usable.
- Use HTTPS. Verify the provider's final URL format. The source uses explicit .html article links; if a provider redirects them to extensionless URLs, align canonical URLs with the provider's final URL format before calling production SEO complete.
- `_headers` supplies lightweight response headers on hosts supporting that format. It sets no long-lived immutable caching and has no restrictive script policy that would break the existing static pages. Other hosts must configure equivalent headers themselves if desired.
- `robots.txt` must be available at the origin root to configure the whole origin. For repository-subfolder hosting, confirm the host's robots behavior; a nested robots file cannot control the parent origin.

## Verified locally

The release command checks the allowlisted folder and ZIP, unique page metadata, original dates/ratings, local links/assets, source screenshot integrity and archive ordering. The HTTP test requests every packaged file, checks root/category directory indexes, verifies custom HTTP 404 responses for missing/private/template paths, and loads the deep 404 page's styles/scripts/navigation.

Packaging uses a uniquely named workspace staging directory, builds a fresh folder and ZIP before promotion, and restores the last good folder if promotion fails. Checked staging paths are removed afterward; rebuilding does not accumulate old deployment backups. Originals and authoring files are never moved or deleted.

`.local/deployment-readiness.json` records the last preparation mode and file counts. `.local/deployment-http-check.json` records HTTP checks. Both stay private.

## After uploading

Verify the live homepage, archive, a nested review, a poster and an unknown deep URL. Confirm HTTPS, status codes, the actual response headers and the final canonical URL targets. Submit the generated sitemap to Search Console and inspect representative live pages. Local HTTP tests do not certify a hosting provider's TLS, redirects or headers.

Review posters were removed at the owner’s request and no placeholders are shipped. The missing official logo/contact information and unresolved source-verification flags remain documented in SEO-AUDIT.md. Existing wordmark branding is retained; no replacement logo or ratings have been invented. Pages with substantive unresolved source issues and empty categories remain intentionally noindex.

Local Chrome browser checks now pass at 1366px desktop and a true 390px mobile viewport. Screenshots were visually inspected; mobile navigation opens/closes and archive search/reset works with all 170 review cards. A desktop-only menu-toggle visibility bug found during that test was fixed. The earlier browser-startup limitation was resolved for this local test using Chrome DevTools and Node's built-in WebSocket, with no installed browser framework or hosting dependency. This smoke test covers representative pages, not every page/device or the live host. On this Windows authoring machine it can be repeated with `node .local/check-browser-deployment.cjs` after preparing dist/. Its screenshots and results remain private.

References: [Netlify publish-folder configuration](https://docs.netlify.com/build/configure-builds/file-based-configuration/), [Netlify custom headers](https://docs.netlify.com/manage/routing/headers/), [Cloudflare static routing and 404 behavior](https://developers.cloudflare.com/pages/configuration/serving-pages/).

Repository publishing update: all review image files and references have been removed. The package now contains 194 files / 185 public HTML pages. The 170-review publishing catalog and static renderer work without private import material; see PUBLISHING.md. Git commits exclude source screenshots, private import audit data, browser captures, dist/ and ZIP files.
