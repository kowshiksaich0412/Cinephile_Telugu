# The Cinephile Telugu

A static editorial website using HTML5, CSS3 and Vanilla JavaScript. Open `index.html` directly or serve the public folder with any static host. No install, framework, database, API, backend or runtime build is required. All articles and archive cards are ordinary HTML; JavaScript only improves navigation and filters existing review cards.

## Complete Instagram archive import

All 168 original screenshots were inspected individually, identifying 168 unique reviews and original post URLs. All have independent HTML pages. The previously extracted 159 posters and the sample review image were removed at the owner’s request before the first website Git push; the current archive is text-only. The original screenshots were not altered. See `IMPORT-VERIFICATION.md`, `review-import-report.csv` and the private audit file `review-import-data.json` for counts, source mappings and verification notes. The audit JSON is never fetched by the website.

Publication years: 2026 (51), 2025 (46), 2024 (65) and 2023 (10). The owner confirmed that dates displayed without a year belong to 2026, supplying 45 complete dates from the original day/month labels. The owner also confirmed Vrushakarma as 4 December 2026 and Alias Rukmini as 10 December 2026. These confirmations are recorded separately from the original screenshot labels in the private audit data. All 172 reviews now have complete publication dates, are sorted newest to oldest, and the homepage shows the latest six. No publication dates remain pending.

The 12-point review structure is applied only where supported by the original writing. Unsupported sections are absent. The first Bhagavanth Kesari review retains only Screenplay, Direction and Music & Background Score, dated 19 October 2023, with no rating or invented verdict. Opinions, language and tone are preserved with light editing. Source captions and technical observations are retained under relevant sections without padding a short review. Numerical ratings preserve original precision; CSS star fill uses the exact value. Visual-only ratings retain their original labels. Mirzapur Season 3 has conflicting source ratings and no selected rating component.

All 24 reviews with substantive source uncertainties are marked on-page and in the CSV. No reviews remain unprocessed. Verification flags identify incomplete dates, clipped captions, unreadable credit details, rating discrepancies . Review the source before correcting these fields; use the original day/month and the owner-confirmed 2026 year for yearless date labels; do not derive exact relative dates from screenshot timestamps or release dates. Original Instagram links were transcribed from the screenshots; live availability has not been tested.

Other editorial categories are text-only and say “Articles coming soon.” Public fictional demonstration articles and their links were removed after inspection; all five reusable templates remain. The official `assets/images/logo.png` is missing, so the existing temporary wordmark remains. No replacement logo was generated.


Avengers: Doomsday was added as a new website review on 17 December 2026, and DADA was added on 25 December 2026, at the owner’s request. Their 3/5 and 1.5/5 ratings respectively remain explicitly provisional. Hail Mary and Cosmic Samson were added as new website reviews on 28 December 2026, preserving the supplied 3.25/5 and 2.5/5 ratings respectively. Their date records the new website publication, since no earlier source publication date was supplied. The archive now contains 172 reviews: 168 imported Instagram reviews plus four manually supplied articles. No poster or Instagram post URL was supplied for these four reviews. The publishable records in `review-catalog.json` preserve all four articles across regeneration; private source records remain in `.local/manual-reviews.json`. The screenshot CSV continues to account for exactly the 168 original screenshots. The live website still reads only static HTML.

## Publish manually

1. Copy the appropriate template into a category folder one level below the root; use a descriptive hyphenated filename.
2. For a review, use `templates/movie-review-template.html`. Replace headline, metadata, author, original date, clean poster, verified credits, original introduction and supported numbered sections. Remove absent information, empty sections and the rating component when unrated. Never invent credits, dates, opinions or ratings.
3. For a numerical rating edit both the printed value and `--rating`; e.g. 3.25 fills 65% of five stars. Preserve the original denominator/precision in the printed label. Keep the rating below the verdict. Add the source post URL and related review links.
4. Update Article JSON-LD and original publication metadata; remove noindex only after verification. Use Telugu language attributes on Telugu passages. The template's date and rating are clearly labelled examples and must be replaced.
5. Add static archive cards under the correct year, in reverse original-date order. Add a filter option/group for a newly verified year. Update the homepage's six latest verified-date reviews and the pending sitemap paths.
6. Validate, then rebuild the public package. Temporary local import scripts are optional authoring utilities, never runtime dependencies.

## Validate and package safely

Run `python scripts/validate-site.py` and `node --check assets/js/main.js` plus `node --check assets/js/review-filters.js`. The optional private filter behavior check is `node .local/check-filter.cjs`. Validation checks all HTML links/assets, section mappings, transcribed audit text, original date metadata, ratings, archive order, homepage selection, report coverage and screenshot integrity. These checks do not replace owner review of source uncertainties or real browser testing.

In the authoring workspace, the validator also uses private source OCR and visually re-read rating evidence to corroborate 121 source full-date labels, 45 source day/month labels with the owner-confirmed 2026 year, two owner-confirmed exact dates, and 158 numerical ratings independently of the generated pages. A second source check corrected Raayan to 26 July 2024, Robin Hood to 28 March 2025 and Kannappa to 28 June 2025. See the verification report for details. Private evidence is excluded from deployment.

Run `python scripts/prepare-deployment.py` to regenerate production SEO, validate source and public output, rebuild dist/ and public-site.zip, and run temporary loopback HTTP checks. The verified production URL is https://cinephiletelugu.vercel.app. For a different hosting origin, pass its actual HTTPS site root with `--site-url`. Preview mode remains available for unconfigured local checkouts. See DEPLOYMENT.md.

Deploy ONLY `dist/` or the contents of `public-site.zip`, never the whole workspace. `.gitignore` alone does not protect local uploads. Original screenshots, private CSV/JSON audit data, inspection images and scripts are excluded by the packager. The sanitized review-catalog.json is tracked as authoring data but is not deployed or fetched at runtime. `.vercelignore` provides additional exclusion for workspace-based tooling; the allowlisted output remains the recommended deployment source. The existing live site was verified at https://cinephiletelugu.vercel.app; this release updates its previously missing canonical URLs and empty sitemap. The project is connected to https://github.com/kowshiksaich0412/Cinephile_Telugu. Original screenshots, private drafts, import JSON/CSV audit files and caches remain ignored and are not staged. `review-screenshots/` is ignored for future initialization.

## Sitewide SEO

All 192 source/authoring HTML pages, including five local templates, have unique titles/descriptions, consistent social text and page-appropriate structured data. `SEO-AUDIT.md` explains the complete audit; `seo-audit-report.csv` records each page's metadata and indexing decision. There are 154 indexable source pages and 38 intentionally noindex source pages: 24 reviews with substantive source uncertainty, seven empty categories, five templates, the placeholder contact page and 404. Missing posters alone no longer prevent indexing. Original dates, opinions and exact/provisional ratings are preserved.

Run `python scripts/optimize-seo.py` after changing source records or page metadata, followed by `python scripts/validate-seo.py`. Review regeneration reapplies SEO automatically. Unknown newly authored pages are rejected before rewriting; register their real source information before using automated SEO, or maintain their HTML manually. All five templates include SEO publishing comments and stay noindex until replaced with genuine content.

The verified production URL is configured as `https://cinephiletelugu.vercel.app` in `seo-config.json`. Review regeneration writes absolute canonical and social URLs, linked publisher and breadcrumb relationships, and a sitemap containing the 154 indexable pages. Use `python scripts/validate-seo.py --production` for source and `python scripts/validate-seo.py --root dist --production` for the 187-page public package. Search titles and descriptions include relevant movie, language and rating terms while preserving source opinions. See SEO-AUDIT.md for the keyword plan and validation scope.

All review images have been removed, including their page, archive and social-metadata references. The publishing catalog and reusable review template are text-only. Existing favicon/wordmark branding is preserved. Original source screenshots remain private; no screenshot or replacement artwork is published.

## Production configuration

The production origin was taken from the GitHub repository homepage and verified against the live homepage, review routes, robots.txt and sitemap.xml on 28 December 2026. The generated sitemap uses this origin, and robots.txt advertises its absolute URL. Reviews awaiting substantive source verification remain noindex and stay outside the sitemap. Configure official contact/social information and supply the official logo when available.

## Deployment package

The current text-only upload package contains 196 files and 187 public HTML pages, including all 172 reviews. The five reusable templates and their demonstration SVG poster remain local and are excluded from deployment. _headers provides optional headers on hosts supporting that file format. Deep missing-page URLs use correctly rooted 404 assets and navigation. Upload dist/ or the extracted contents of public-site.zip; no backend, framework or runtime build is required. The package uses the verified production URL and passes production SEO validation. The packaging command does not upload files. See DEPLOYMENT.md and the private .local/deployment-readiness.json for preparation results.

All 196 public files are checked by the deployment HTTP test. Missing/private/template paths return the custom HTTP 404 page with functioning deep-route styles and navigation. Packaging rollback/private-file-exclusion tests pass. Local Chrome desktop and true 390px mobile checks pass; the mobile menu and archive search/reset work. Screenshots were visually inspected, and the desktop menu toggle is correctly hidden. These are local preparation checks, not verification of a live host's HTTPS or redirect configuration.

## Publish future reviews

Use the image-free review-catalog.json and run `python scripts/render-reviews.py` to generate independent HTML pages, the archive, homepage and SEO. Private import screenshots, OCR results and audit files are optional and are not required in a fresh checkout. See PUBLISHING.md for the complete publishing and Git workflow. The source repository is https://github.com/kowshiksaich0412/Cinephile_Telugu; the verified live site is https://cinephiletelugu.vercel.app.
