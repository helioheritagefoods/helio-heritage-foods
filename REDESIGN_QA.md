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
- Updated the visual identity in existing article headers and return links without rewriting article content.
- Added Organization and WebSite JSON-LD to the homepage.
- Expanded `sitemap.xml` to include the homepage, 33 article pages and the two policy pages (36 URLs total), with alternate language references where matching `-mr` pages exist.
- Kept the existing `robots.txt` sitemap declaration.

## Automated/static checks completed
- Repository tree contains 33 article HTML pages; none were deleted.
- Homepage has a unique title and canonical URL.
- Homepage contains two JSON-LD blocks (Organization and WebSite).
- All 11 retained homepage article cards remain present.
- Checked 48 local homepage links and asset references against the repository tree: no missing paths found.
- Checked all 36 sitemap locations against the repository tree: no missing paths found.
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
- Full article-by-article SEO metadata and Article/Breadcrumb structured-data audit. The homepage has Organization and WebSite schema; Article schema still needs to be added and validated per article. Some legacy article metadata and visible copy may still carry older Roots & Reasons wording.

## Release recommendation
**Do not merge or deploy yet.** Treat this as a first reviewable redesign pass. Complete the outstanding article metadata/schema pass and browser-based QA before production release.
