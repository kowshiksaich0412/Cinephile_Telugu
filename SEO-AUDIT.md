# Sitewide SEO audit

All 190 source/authoring HTML files have page-specific SEO metadata and are checked by `python scripts/validate-seo.py`. This includes 170 reviews, the homepage, category and policy pages, the not-found page and five local reusable templates. Templates and their demonstration artwork are excluded from the 185-page upload package. `seo-audit-report.csv` records the title, description, indexing decision, structured-data types and outstanding production requirements for every page.

## Verification results

PASS: all 190 source pages and 185 deployed HTML pages pass local SEO checks. All 5,440 source and 5,307 deployed local links/assets resolve; source content, dates, ratings and 168 original screenshot hashes pass their existing checks. The 194-file public folder and ZIP match the explicit allowlist and current source bytes. SEO regeneration is byte-identical on a second pass. URL/subpath, indexing, provisional-rating and breadcrumb identity regressions pass. Production validation correctly refuses to pass while site_url is unset. No live search-engine, social crawler or hosted rendering check is claimed.

## Completed

- Unique, descriptive titles and original-content-based descriptions. Review descriptions include the movie title and original rating where supplied, without cutting words mid-sentence or inventing opinions. Unrated reviews remain unrated; Avengers: Doomsday and DADA stay explicitly provisional.
- Matching Open Graph and Twitter text, page types, locale and author metadata. Existing review posters have sharing-image descriptions, exact dimensions and MIME types. Wide, sufficiently large artwork uses a large-image Twitter card; smaller or portrait posters use a summary card. No stock posters, new logos or invented sharing artwork were generated.
- Correct Article structured data on all 170 reviews, retaining the original or owner-confirmed publication date, author, publisher and original Instagram source where supplied. Publisher, website, about, contact, collection and general webpage entities match the appropriate pages. No fake aggregate ratings, final ratings, publication times, update dates, release dates or movie credits were added.
- Visible breadcrumbs, one h1 per page, accessible image text and explicit image dimensions to reserve the correct aspect ratio. Existing layout, styling, review content and responsive CSS are preserved. Source-verification and copy-editing boilerplate is marked to avoid dominating generated search snippets.
- Consistent indexing policy: **152 indexable pages, 38 intentionally noindex**. The latter are 24 reviews with unresolved content/credit/rating issues, seven empty editorial categories, five unpublished templates, the placeholder contact page and 404.html. A missing poster alone no longer excludes a complete text review from search; Scene, Aakasamlo Oka Tara and Alias Rukmini are indexable.
- Robots rules allow crawlers to read page-level noindex directives. The old template crawl block was removed. Private source folders remain excluded by the deployment allowlist; robots rules are not used as a privacy mechanism.
- `sitemap-pending-paths.txt` contains only the 152 indexable paths. Templates, empty categories, 404, placeholder contact content and reviews withheld for substantive source verification are excluded. No false modification dates or priority/change-frequency claims are emitted.
- Static SEO regeneration and regression checks. Movie review regeneration reapplies SEO automatically so later imports do not silently remove metadata. The live website has no runtime build, backend, API requests or CMS dependency.

## Production URL still required

`seo-config.json` currently has `"site_url": null` because no actual production URL has been supplied. The audit deliberately does not report production readiness. No canonical domain, social URL or fake sitemap URL has been invented.

Set `site_url` to the actual HTTPS site root, including any GitHub Pages repository subpath, then run:

```text
python scripts/optimize-seo.py
python scripts/validate-seo.py --production
python scripts/validate-site.py
```

This adds absolute canonical URLs, matching og:url values, absolute poster URLs, stable publisher/website identifiers, page-linked Article entities and BreadcrumbList markup, and creates the real XML sitemap plus its robots.txt reference. Directory index pages canonicalize to the corresponding directory URL; repository subpaths are retained. Placeholder domains are rejected. Without a configured origin, local metadata and relative poster references remain available, while URL-dependent properties are explicitly pending.

Run `python scripts/prepare-deployment.py` after configuration to build fresh allowlisted output and perform release/HTTP checks; see DEPLOYMENT.md. Staged promotion supports rollback and removes temporary build folders afterward. Validate both source and deployment copies:

```text
python scripts/validate-seo.py --root dist --production
python scripts/validate-site.py
```

If using repository-subpath hosting, make sure robots.txt is actually served where the search engine expects it at the host root; a file beneath a repository path does not configure the whole origin. Verify the host's HTTPS redirects and actual HTTP 404 response after deployment. Submit the finished sitemap and inspect representative live pages in Search Console and Google's Rich Results Test. These hosted checks cannot be claimed from local files.

## Remaining source and asset requirements

The 24 remaining source-verification notes concern substantive content, credit or rating uncertainty. Poster-availability notes were removed because the owner explicitly requested an image-free archive. Resolve those entries before enabling their indexing. Add real articles before indexing empty categories and official contact details before indexing the contact page. Templates must remain noindex after copying until their placeholder content is fully replaced.

The official `assets/images/logo.png` and a supplied brand sharing image are unavailable. No replacement logo was generated. Text-only reviews and non-review pages therefore have text-only social previews; review posters are used only where actually available. No article body images were added to text-only categories. Local Chrome desktop/390px mobile smoke tests now pass, including mobile-menu and archive search/reset behavior, superseding the earlier browser-startup limitation. Live crawler/social-platform and hosting checks still require the uploaded site.

## Future publishing

Keep real review source records in the existing authoring data and `.local/manual-reviews.json`, regenerate the HTML and re-run the SEO audit. A completely new, unregistered article is rejected before automatic SEO rewriting, so existing authored metadata cannot be silently replaced with generic category metadata. The site can still be edited manually as static HTML; copied templates contain comments reminding authors to replace metadata, dates and placeholders. Local scripts, configuration, reports, drafts and screenshots are excluded from public output.

## Reference guidance

- [Google: descriptive and concise title links](https://developers.google.com/search/docs/appearance/title-link)
- [Google: relevant page-specific descriptions](https://developers.google.com/search/docs/appearance/snippet)
- [Google: canonical URLs](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls)
- [Google: Article structured data](https://developers.google.com/search/docs/appearance/structured-data/article)
- [Google: BreadcrumbList](https://developers.google.com/search/docs/appearance/structured-data/breadcrumb)
- [Google: noindex directives must be crawlable](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag)
- [Google: XML sitemap requirements](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap)
- [Open Graph protocol](https://ogp.me/)

Deployment packaging follow-up: the 185-page public package has 152 indexable pages and 33 intentionally noindex pages; the source audit additionally covers five local-only templates. The 404 page now uses site-root/subfolder-aware paths. Live host redirects, TLS and response headers remain checks for after upload.

Text-only release update: the owner requested removal of every existing review image before Git push. All 159 extracted posters and the sample review image are deleted; body/card images and Open Graph/Twitter/Article image references are removed. Every review remains readable with its original date and rating. No replacement posters or image placeholders are used. The sanitized review-catalog.json is authoring input only and contains no private screenshot paths or crop coordinates.
