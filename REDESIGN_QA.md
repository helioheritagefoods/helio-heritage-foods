# Helio Heritage Foods — Editorial Redesign QA

## Change set
- Branch: `feature/helio-editorial-redesign-2026-12`
- Base: `main`
- Production deployment: **Not performed**
- Pull request: review only; no merge requested

## Implemented
- Rebuilt the homepage as an editorial publication experience with a new masthead, navigation, lead feature, topic discovery, regional section, publication statement and footer.
- Preserved the 11 existing homepage story cards, their article destinations, category filters, search and English/Marathi copy.
- Retained all 33 HTML article pages and existing article URLs.
- Added a shared editorial design system to `brand-theme.css`, including warm ivory/charcoal palette, serif editorial headings, Devanagari typography, article reading widths, source panels, responsive layouts and reduced-motion support.
- Standardized the publication name in the metadata and visible publisher labels of all 18 active editorial articles; removed legacy `/roots-and-reasons/` navigation targets from those active articles so navigation returns to the Helio homepage. Retained the 15 legacy redirect pages unchanged.
- Added Article JSON-LD to the ten active articles that lacked it, using only verified page title, description, canonical URL, language and available featured image. Existing Article/Breadcrumb schema was preserved on the other eight active articles. No author or publication dates were invented.
- Added Organization and WebSite JSON-LD to the homepage.
- Corrected `sitemap.xml` to include only canonical destinations: the homepage, 18 active editorial articles and the two policy pages (21 URLs total). Fifteen legacy article URLs that resolve as redirects are intentionally excluded. Reciprocal language alternates are retained for six verified English/Marathi article pairs.
- Kept the existing `robots.txt` sitemap declaration.

## Automated/static checks completed
- Repository tree contains 33 article HTML pages; none were deleted.
- Homepage has a unique title and canonical URL.
- Homepage contains two JSON-LD blocks (Organization and WebSite).
- All 11 retained homepage article cards remain present.
- Checked 48 local homepage links and asset references against the repository tree: no missing paths found.
- Checked all 21 sitemap locations against the repository tree: no missing paths found; redirect-only URLs are excluded.
- Re-fetched all 18 active editorial pages after the branding pass: no legacy publication labels or `/roots-and-reasons/` navigation paths remain; all checked JSON-LD blocks parse as valid JSON.
- Confirmed the sitemap XML has a closing urlset element.
- Confirmed robots.txt allows crawling and points to the sitemap.
- Responsive CSS breakpoints are included for tablet and mobile layouts.
- Visible keyboard focus and reduced-motion styles are included.

## Not yet verified
These checks require a browser or live preview environment and were not run against the feature branch:
- Visual QA at real desktop, tablet and mobile viewport sizes.
- JavaScript console errors and interactive search/filter/language-switch behaviour in a browser.
- Remote image availability, crop quality and third-party image-provider behaviour.
- Lighthouse / Core Web Vitals measurements.
- Screen-reader testing and a complete WCAG contrast audit.
- Automated schema validation with Google's Rich Results Test / Schema Markup Validator; JSON-LD was inserted or preserved, but has not been validated by an external validator.
- Manual review of every article's actual source references, image credits, Marathi readability and cross-language navigation. Existing text and references were not rewritten in this pass.

## Release recommendation
**Do not merge or deploy yet.** The article metadata/schema pass and sitemap correction are complete at source level, but browser-based QA, external schema validation, accessibility and performance checks remain necessary before production release.
