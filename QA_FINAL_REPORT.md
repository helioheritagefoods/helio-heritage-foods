# Helio Heritage Foods — Release Candidate QA Report

**Date:** 27 December 2026  
**Branch:** `release/final-bilingual-and-image-qa`  
**Base:** `86bd6a39ab83bd669e4b2d4cba1b96b6d2b3fb77`

## Completed in this release candidate

1. Added six standalone Marathi article editions:
   - `healthy-kolhapur-plate-mr.html`
   - `history-of-food-culture-kolhapur-mr.html`
   - `how-to-check-turmeric-quality-mr.html`
   - `how-to-use-turmeric-powder-mr.html`
   - `kolhapur-jatra-urus-utsav-mr.html`
   - `turambe-history-mr.html`
2. Added canonical URLs, Marathi language metadata, reciprocal English/Marathi hreflang links, Article structured data, one H1, accessible image alt text, table of contents, source lists and links to the English editions.
3. Added reciprocal hreflang declarations to the six English pages. The standalone Marathi pages contain Marathi-only article bodies (no hidden English duplicate blocks); the four long articles reuse their complete embedded Marathi editorial copy, and the two turmeric guides use their complete translated content blocks.
4. Replaced the unverified red-chilli hero and the third-party Jyotiba Yatra image in the article and homepage placements with Wikimedia Commons photographs licensed CC BY-SA 4.0. Both are displayed with photographer attribution, source links and licence links. Both are used without modification.
5. Updated `assets/IMAGE-CREDITS.md` and removed the two unresolved image-permission entries from the active-image checklist.
6. Fixed the homepage Explore topics target by adding `id="topics"`.
7. Updated and deduplicated `sitemap.xml` with all six new Marathi pages and reciprocal language alternates.

## Static QA results

| Check | Result |
|---|---|
| Six Marathi pages exist | PASS |
| Each new Marathi page has one H1, title, description, canonical, mr-IN language, Article JSON-LD, alt text, source section and English-edition link | PASS |
| Six English pages declare their Marathi alternate and link to the Marathi edition | PASS |
| Standalone Marathi article bodies contain no hidden English duplicate content | PASS |
| Marathi article text volume (approx. words; varies by source and language) | 1,701; 2,369; 740; 1,130; 1,868; 1,655 |
| Sitemap URL count | 115 |
| Sitemap duplicate URLs | 0 |
| Sitemap paths missing from repository | 0 |
| English article URLs in sitemap | 56 |
| Marathi article URLs in sitemap | 56 |
| Every English sitemap article has a Marathi pair | PASS |
| Every Marathi sitemap article has an English pair | PASS |
| Homepage story cards | 55 |
| Homepage topic navigation anchor | PASS |
| Homepage old unverified image URLs | 0 |
| Replacement photo attribution and licence recorded | PASS |
| Previous Jyotiba image URL and local red-chilli asset removed from active article placements | PASS |

## Image sources and licences

- Food-history feature: AnsLibFan, **Dried Red Chillies Used in Indian Cooking.jpg**, [Wikimedia Commons source](https://commons.wikimedia.org/wiki/File:Dried_Red_Chillies_Used_in_Indian_Cooking.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This is a general Indian dried-chilli illustration, not a claim about a specific Kolhapur chilli variety.
- Jatra feature: Lovelitjadhav, **Jyotiba-temple-palkhi-view.jpg**, [Wikimedia Commons source](https://commons.wikimedia.org/wiki/File:Jyotiba-temple-palkhi-view.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This photograph depicts the Jyotiba temple and palkhi procession in Kolhapur district.

## Visual and runtime validation

The two Commons file pages and the red-chilli image itself were opened and visually inspected; the source pages identify the photographers and CC BY-SA 4.0 terms. The Jyotiba Commons file page also confirms the photographer and licence. The repository environment does not provide a network-connected browser session, so a full rendered check against the unmerged branch, mobile viewport screenshots, browser console/network inspection and Lighthouse run could not be completed here.

After merge and GitHub Pages deployment, perform the live visual check at:
- Desktop: 1366px and 1920px.
- Tablet: 768px and 1024px.
- Mobile: 320px, 375px, 390px and 430px.

Also test homepage search, all topic filters, sort order, English/Marathi switching, article anchors, image loads, keyboard focus and browser console/network errors. Recheck the live Pages workflow before calling production final.

## Remaining unrelated asset note

The image-credit register still contains separate legacy turmeric/farmland asset ownership questions. They were not among the two article images replaced in this task and are not marked as cleared by this release.
