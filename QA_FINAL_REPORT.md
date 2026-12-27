# Helio Heritage Foods — Final QA Review

**Review date:** 27 December 2026  
**Reviewed commit:** 86bd6a39ab83bd669e4b2d4cba1b96b6d2b3fb77  
**Production platform:** GitHub Pages  
**Latest deployment:** successful — run 52047598831

## Overall assessment

The site is publishing successfully and the core publication structure is in place. The homepage contains 55 unique story cards, the article directory contains 50 complete English/Marathi pairs, and the sitemap contains 109 URLs. The site is **not yet ready to be described as fully finalized** because six active article pages have no Marathi counterpart, two active article images still have unresolved reuse permission, and real-browser/device testing remains outstanding.

## Checks completed

| Area | Result | Evidence |
|---|---|---|
| Deployment | PASS | Latest GitHub Pages workflow run 52047598831 completed successfully. |
| Homepage inventory | PASS | 55 story cards; 55 unique article destinations. |
| Homepage local links/assets | PASS | 200 local references checked; no missing local file targets. |
| Homepage fragment links | FIXED IN THIS PR | Navigation linked to `#topics`, but no matching element ID existed. Added `id="topics"` to the discovery panel. |
| Homepage structure | PASS | One H1, one canonical URL, no duplicate IDs, all 57 homepage images have alt attributes. |
| Search and filters | SOURCE CHECK PASS | Search input, four topic filters, sorting, result summary, clear-search and empty-state controls are present. |
| Language switching | SOURCE CHECK PASS | Language toggle and localStorage persistence are present; 50 English/Marathi article pairs are linked. |
| Sitemap and robots | PASS | Sitemap has 109 URLs; all sitemap paths resolve to repository files. robots.txt allows crawling and points to the sitemap. |
| Sitemap language alternates | PASS | All 50 paired article editions have reciprocal alternate references. |
| Sample article templates | SOURCE CHECK PASS | Sampled new English/Marathi pairs have language metadata, canonical URLs, descriptions, H1s, references and image alt text. |
| Structured data | SOURCE CHECK PASS | Homepage Organization and WebSite JSON-LD blocks are present. |
| Image-credit documentation | PARTIAL | New editorial image credits and licences are recorded. Some older active image permissions remain unconfirmed. |

## Confirmed remaining issues

### 1. Six active English articles have no Marathi edition

These pages are included in the sitemap but have no corresponding `-mr.html` page:

- `healthy-kolhapur-plate.html`
- `history-of-food-culture-kolhapur.html`
- `how-to-check-turmeric-quality.html`
- `how-to-use-turmeric-powder.html`
- `kolhapur-jatra-urus-utsav.html`
- `turambe-history.html`

The other 50 active English article pages have matching Marathi editions. The 15 additional unmatched HTML files in the repository are legacy redirect pages and are not sitemap destinations.

### 2. Image permission confirmations required

The image-credit register explicitly marks these active placements as not yet rights-cleared:

- `history-of-food-culture-kolhapur.html` hero: local red-chilli image; source/ownership must be confirmed.
- `kolhapur-jatra-urus-utsav.html` and its homepage card: image credited to Shree Jyotirling Devasthan; permission for reuse must be confirmed or the image replaced.

Do not treat a visible credit or a source link as proof of permission. Retain evidence of ownership, a compatible licence or written permission.

The register also lists older turmeric/farmland assets with unresolved ownership. Confirm whether any are still used on active pages before treating the entire asset library as cleared.

### 3. Browser/device QA still required

The repository is a static HTML/CSS/JavaScript site with no configured package-based test runner or automated browser suite. This review could inspect source, metadata, links and deployment state, but could not certify actual rendering or runtime behaviour in desktop/mobile browsers.

Manual checks still required:
- Desktop widths: 1366px and 1920px.
- Tablet: 768px and 1024px.
- Mobile: 320px, 375px, 390px and 430px.
- Search in both languages, partial keywords, no-result queries, clear-search, all four filters, A–Z/latest sorting, and rapid repeated changes.
- Language switching on homepage and article pages, including back/forward navigation and refresh.
- Keyboard-only navigation, visible focus, skip link, screen-reader labels and reduced-motion behaviour.
- Image loading, external source availability, broken links and browser console/network errors.
- Lighthouse/Core Web Vitals and external structured-data validation.

## Content and image observations

- The 20 latest bilingual articles have corresponding English and Marathi pages. Their word counts vary; sampled new features are roughly 440–600 words, while some older long reads are substantially longer.
- Newer image captions identify contextual illustrations rather than claiming every photograph depicts the exact local dish, farm or place.
- The image register records photographer/source/licence for the 20-article image set, including individual Wikimedia Commons licences.
- The site is a publication, not a turmeric sales storefront. Retired product assets should not reappear as active product promotions.

## Release recommendation

Merge the small `#topics` navigation-anchor correction in this PR. Before calling the site fully finalized, complete the six Marathi editions, resolve the two active image-permission items, and perform the listed real-browser checks. Do not claim those outstanding checks have passed based only on a successful Pages deployment.
