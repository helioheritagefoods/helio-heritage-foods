# HELIO HERITAGE FOODS

A bilingual editorial publication exploring food, history, heritage and culture, beginning with Kolhapur and western Maharashtra and extending to stories from across India.

## Technologies

- HTML
- CSS
- Vanilla JavaScript
- Static hosting with GitHub Pages Actions

## Local preview

Open `index.html` in a browser, or serve the repository root using any simple local static web server. No package installation or build step is currently required.

## Publish with GitHub Pages

The workflow in `.github/workflows/pages.yml` publishes the site from the root of the `main` branch. In repository Settings → Pages, set the source to **GitHub Actions**. A push to `main` or a manual workflow dispatch triggers deployment.

Do not merge unreviewed changes into `main`: production deployment is automatic on pushes to that branch.

Photo sources and license notes are in [`assets/IMAGE-CREDITS.md`](assets/IMAGE-CREDITS.md).

## Editorial metadata and QA

- The homepage story count is derived from the rendered story-card data.
- Eight shared topic categories drive both card labels and the topic filters.
- Publication dates are derived from the first Git commit for each article; last-reviewed dates are explicitly recorded by the editorial audit.
- The build emits Article structured data and uses the publication editorial desk as the author Organization when no individual author is recorded. Add named author metadata to a story before emitting a Person entity; do not invent author identities.
- Remote editorial images are downloaded to the build artifact, resized/encoded as WebP, and given intrinsic dimensions. Image rights and caption mismatches, duplicate use, missing source credits, and unverified external links are listed in `_site/EDITORIAL_AUDIT.md` for human follow-up.

## Editorial standards

- Research and verify claims before publication; distinguish documented evidence, interpretation and oral tradition.
- Write naturally in English and idiomatic Marathi; do not translate mechanically.
- Cite credible primary and secondary sources, and record image credits and licences.
- Keep SEO reader-first and avoid unsupported claims or keyword stuffing.
