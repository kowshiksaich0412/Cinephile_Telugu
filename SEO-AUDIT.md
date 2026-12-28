# Search metadata and production SEO

The verified live site is https://cinephiletelugu.vercel.app. This origin was read from the GitHub repository homepage setting and checked against live HTTP responses on 28 December 2026. The homepage and existing .html review URLs returned HTTP 200 without changing their paths. Before this release the live sitemap was empty and canonical URLs were absent; this release configures the real origin and generates them.

## Search phrases and page intent

| Page | Main search phrase | Supporting terms used naturally |
| --- | --- | --- |
| Homepage | Telugu movie reviews | Malayalam movie reviews, ratings, verdicts |
| Review archive | movie reviews and ratings | search movie titles, original ratings, publication year |
| Hail Mary | Hail Mary Malayalam movie review | Hail Mary rating, Kunchacko Boban, investigative thriller |
| Cosmic Samson | Cosmic Samson Malayalam movie review | Cosmic Samson rating, Sandeep Pradeep, superhero fantasy |

The new reviews have descriptive visible movie-review headings, language-specific search titles, and individually written descriptions containing the supplied actor names, exact ratings and balanced verdicts. Hail Mary's description is 154 characters; Cosmic Samson's is 159. These are editorial lengths, not fixed limits imposed by search engines. Neither publication dates nor unsupported release details are used to invent release-year keywords.

The homepage and archive have distinct titles and descriptions. Other review descriptions use their existing review excerpts, preserving their published scores and provisional labels. Open Graph and Twitter descriptions match each page's search description. Catalog fields `headline`, `seo.title` and `seo.description` preserve editorial metadata across regeneration.

[Google's title guidance](https://developers.google.com/search/docs/appearance/title-link) recommends concise, descriptive page titles and avoiding keyword stuffing. [Google's description guidance](https://developers.google.com/search/docs/appearance/snippet) recommends relevant page summaries rather than keyword lists. Google [does not use meta-keyword tags](https://developers.google.com/search/docs/crawling-indexing/special-tags); search phrases are incorporated into meaningful titles, headings, descriptions and links. No obsolete meta-keyword tag or invented rating markup is added.

## Production implementation

- All 192 source HTML pages have unique page titles and descriptions. The upload package contains 187 HTML pages and 196 files.
- All 172 reviews retain their source-supported content, authors, original or new website publication dates, exact ratings and provisional status. Article structured data uses the visible review headline.
- Eligible public pages have absolute canonical URLs and matching og:url values. Article, publisher, website and breadcrumb identities use the verified origin.
- sitemap.xml contains exactly 154 indexable URLs. robots.txt advertises https://cinephiletelugu.vercel.app/sitemap.xml.
- The 38 intentionally noindex source pages comprise 24 reviews with unresolved source details, seven empty categories, five local templates, the placeholder contact page and the 404 page. Excluding local templates leaves 33 noindex pages in the public package.
- Canonical URLs for directory indexes use the directory URL. Review paths retain the verified .html format. The 404 page has no canonical and uses root-aware assets and navigation.
- Text-only pages remain text-only. No unsupplied posters, social artwork, official logo, credits, aggregate scores or reviewRating fields are invented.
- Private source screenshots, draft files, inspection captures, audit data, configuration, authoring scripts and templates are excluded from the public package. The publishing catalog is tracked authoring input and is not fetched by the website.

## Verification and publishing

```text
python scripts/render-reviews.py
python scripts/prepare-deployment.py
```

Release preparation validates source content and dates, exact ratings, archive ordering, the latest six homepage entries, all local links/assets, production SEO, allowlisted folder/ZIP parity, HTTP directory indexes, custom missing-page responses and exclusion of private files. Optional local checks cover canonical URL subpaths, indexing decisions, provisional scores, breadcrumb identity and repeatable SEO output. Browser checks cover desktop and true 390px mobile rendering, menu behavior and archive search/reset.

After the Git push, verify the new review URLs, canonical/social metadata, robots.txt and the production sitemap on the live host. Search Console submission and actual search impressions require the owner's search property access; they are not claimed by local validation. Search engines choose their own result titles/snippets and ranking.
