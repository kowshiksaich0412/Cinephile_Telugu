# Publish a movie review

The current archive is text-only at the owner's request. All 159 extracted review posters and the sample poster asset were removed before the first website commit. Branding remains separate. There are 172 existing reviews; original dates, content and exact/provisional ratings are preserved.

## Add the source record

Edit `review-catalog.json`. Add one record with the same fields as an existing manual review (Avengers: Doomsday). Set:

- `title`, a unique lowercase hyphenated `slug`, and `path` equal to `reviews/SLUG-review.html`.
- Optional `headline` for a descriptive visible heading. Optional `seo.title` controls the search title before the publisher suffix; `seo.description` supplies a concise, source-supported summary. Include the exact rating, its provisional status when applicable, and relevant movie/language terms naturally. Keep descriptions readable rather than listing keywords. Without overrides, descriptions use the existing review excerpt.
- `date` to the actual publication date in YYYY-MM-DD format. Never use the screenshot capture date. Set `source_kind` to `manual` for a new website review.
- The real author and the original review paragraphs under the supported numbered `sections`. Only sections with source content are required. `intro`, `credits`, `additional` and `emphasis` are optional; do not invent missing details.
- `rating` to the exact published five-point value as a string, or null when unrated. Set `rating_status` to `provisional` and include “Provisional” in `rating_label` while a score is provisional. No rounding or inferred ratings.
- `poster` to null for the current text-only format. `url` is the specific original Instagram URL only when one exists; otherwise null. `missing` records substantive unresolved source information.

The catalog contains publishable editorial content only. Original screenshots, source capture filenames, crop coordinates, private drafts and import audit files are not committed or deployed. The browser never fetches this JSON; every review and listing is generated into static HTML.

## Render and check

```text
python scripts/render-reviews.py
python scripts/prepare-deployment.py --preview
```

The first command creates independent HTML review pages, refreshes the year groups in descending publication-date order, updates the six latest homepage reviews and regenerates SEO. The second produces the clean upload folder/ZIP and runs site, SEO, integrity and local HTTP checks. Text-only publishing uses Python's standard library; no website framework, database, CMS, backend or npm installation is needed.

Once the actual public HTTPS URL has been configured in `seo-config.json`, run `python scripts/prepare-deployment.py` without --preview for production checks. A GitHub repository URL is not automatically a public website URL; hosting has not been enabled by the Git push.

## Commit and push

Review `git status` and `git diff`, then commit the catalog, generated review/listing pages and any relevant source changes. Push with `git push origin main`. Private screenshots/import data, drafts, caches, dist/ and the ZIP remain ignored. No generated review image files are included in the initial website commit.

Alternatively, use the reusable HTML templates for manual publishing and keep the corresponding catalog metadata consistent. Existing validation catches mismatched publication dates, ratings, descriptions and article content. Do not remove noindex from templates, empty categories or substantively unverified reviews merely to make them indexable.
