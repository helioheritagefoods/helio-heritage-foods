# Helio Heritage Foods — Editorial Redesign QA

## Release record
- Branch: `feature/helio-editorial-redesign-2026-12`
- Pull request: #87
- Intended production target: GitHub Pages via push to `main`
- Production deployment is triggered by the repository's Pages workflow after merge.

## Implemented
- Rebuilt the homepage as an editorial publication experience with a new masthead, navigation, lead feature, topic discovery, regional section, publication statement and footer.
- Preserved the 11 existing homepage story cards, their article destinations, category filters, search and English/Marathi copy.
- Retained all 33 HTML article pages and existing article URLs.
- Added a shared editorial design system to `brand-theme.css`, including warm ivory/charcoal palette, serif editorial headings, Devanagari typography, article reading widths, source panels, responsive layouts and reduced-motion support.
- Standardized the publication name in the metadata and visible publisher labels of all 18 active editorial articles; removed legacy `/roots-and-reasons/` navigation targets from those active articles; retained the 15 legacy redirect pages unchanged.
- Added Article JSON-LD to ten active articles that lacked it, using verified page title, description, canonical URL, language and available featured image. Existing Article/Breadcrumb schema was preserved on the other eight active articles. No author or publication dates were invented.
- Added Organization and WebSite JSON-LD to the homepage.
- Corrected `sitemap.xml` to include only canonical destinations: homepage, 18 active editorial articles and two policy pages (21 URLs total). Redirect-only URLs are excluded. Reciprocal language alternates are retained for six verified English/Marathi pairs.

## Static checks completed
- 33 article HTML pages retained.
- Homepage has a unique title and canonical URL, one H1, main/navigation landmarks and a skip link.
- All 11 retained homepage article cards remain present.
- Checked 48 local homepage links and asset references against the repository tree: no missing paths found.
- Checked all 21 sitemap locations against the repository tree: no missing paths found.
- Re-fetched all 18 active editorial pages: no legacy publication labels or legacy navigation paths remain; checked JSON-LD blocks parse as valid JSON.
- Homepage image alt attributes present on all 12 images.
- Search and language-switch controls and their source-level handlers are present.
- Responsive CSS breakpoints, visible focus styles and reduced-motion support are present.
- Adjusted editorial accent tokens to `--hh-gold: #8f570d` and `--hh-rust: #98452f`. Against the homepage paper background `#f3efe5`, their calculated contrast ratios are approximately 5.17:1 and 5.67:1 respectively (WCAG AA normal-text threshold: 4.5:1).

## Browser and external checks not completed
A hosted preview of the feature branch was not available during QA. The following were therefore not verified against the branch:
- Actual desktop, tablet and mobile browser rendering.
- Runtime JavaScript interactions and browser console errors.
- Keyboard/screen-reader behaviour in a real browser.
- Lighthouse / Core Web Vitals on the feature branch.
- External Google Rich Results Test / Schema Markup Validator results.
- Full manual review of article source references, image credits and Marathi readability.

A previous Lighthouse sample of the then-live production site (not this branch) showed homepage performance 94 desktop / 87 mobile, with mobile LCP around 3.8 seconds. This is a historical baseline only, not a score for the redesigned branch.

## Release note
The static source checks and palette contrast correction are complete. Browser-based visual/runtime QA and external schema validation remain outstanding and should be completed after the production deployment or on a separate preview.

## Follow-up homepage UX polish — 2026-12-25
- Added the approved Marathi publication tagline: “अन्न, परंपरा आणि आपल्या मातीच्या गोष्टी.” and an English counterpart: “Stories of food, tradition and the land we call home.”
- Replaced the generic homepage hero wording with a publication-specific headline and revised introductory copy in both languages.
- Added a cache-busted stylesheet URL and critical inline homepage styles so the primary layout remains styled even if the external stylesheet is delayed or unavailable.
- Refined responsive homepage layout rules for the masthead, language control, navigation, featured story, filters/search, article cards, topic grid, regional feature and footer.
- Source-level follow-up checks passed for tagline, new bilingual headline, stylesheet cache-busting, inline fallback styles, language toggle, search and category filters.
- Browser rendering still needs real desktop/mobile verification. In particular, confirm the live CSS request succeeds and inspect the language switch and story filters in a browser.
