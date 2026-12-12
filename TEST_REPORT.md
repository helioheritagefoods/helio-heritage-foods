# Test Report — Initial Static Checks

**Date:** 2026-11-15  
**Branch inspected:** main  
**Commit inspected:** eda1555d972e673851f72874973920fecff165e4  
**Test type:** Automated source/tree inspection only

## Executed checks

| Test | Expected result | Actual result | Status | Fix applied |
|---|---|---|---|---|
| Fetch recursive repository tree | Complete tree | 18 entries; not truncated | PASS | None |
| Required project files | HTML, CSS, JS, README and Pages workflow exist | All found | PASS | None |
| Internal anchor references | Every #target has matching ID | 13 references resolve | PASS | None |
| Local asset references | Every local src path exists | 10 references resolve | PASS | None |
| Product inventory | Five product cards | Five found | PASS | None |
| Language switch source | English/Marathi attributes and toggle exist | Found; 78 data-en attributes | PASS | None |
| Language persistence | Selected language survives refresh | No persistence mechanism | FAIL | Pending |
| Contact form | Working form and verified backend | No form markup/backend | NOT IMPLEMENTED | No false success shown |
| Canonical / Open Graph | Metadata present | Not found | FAIL | Pending |
| Sitemap / robots | Both files present | Neither found | FAIL | Pending |
| Typography hierarchy | No blanket forced font override | Universal 16px !important rule found | FAIL | Pending |
| Basic mobile-menu ARIA | Expanded state is exposed and updated | aria-expanded and aria-controls present | PASS | None |

## Not yet executed

The following require a real browser/device or a dedicated test environment. No pass is claimed:

- Playwright end-to-end interaction tests.
- 320, 375, 390, 430, 768, 1024, 1366 and 1920 pixel viewport tests.
- Mobile menu click, keyboard, Escape and focus tests.
- English/Marathi visual and translation review.
- Contact links opened on actual mobile devices.
- Browser console/network errors and 404 checks.
- Image decoding and visual crop checks.
- Lighthouse performance, accessibility, best-practices and SEO scores.
- TLS/certificate chain and security-header inspection.
- Production build (the project is static and has no build command).
- HIOX hosting tests or deployment/rollback tests.

## Overall

**Static source checks:** 7 PASS, 4 FAIL, 1 NOT IMPLEMENTED.  
**Browser/runtime test coverage:** Pending.  
**Production readiness:** Not yet certified. Do not interpret the successful GitHub Pages workflow as proof that every user interaction or viewport has passed.


## 2026-11-17 — Product ordering and local SEO update

**Branch:** feature/product-whatsapp-local-seo  
**Test type:** Focused static source and repository-tree checks

| Test | Expected result | Result |
|---|---|---|
| Product inventory | Five product cards | PASS — 5 found |
| Pack-size display | Four pack options on each card | PASS — 5/5 cards |
| Product WhatsApp actions | One product-specific action per card | PASS — 5 found |
| Buyer enquiry actions | One action for each buyer category | PASS — 3 found |
| WhatsApp language data | English and Marathi message on each action | PASS — 8 pairs found |
| Dynamic WhatsApp URL | Message URL-encoded when language is set | PASS — encodeURIComponent present |
| Existing language toggle | English/Marathi switching retained | PASS — source handlers retained |
| LocalBusiness JSON-LD | Valid JSON with name, URL, phone and postal address | PASS — parsed successfully |
| Image accessibility/performance | Every image has alt text and lazy loading except hero | PASS — source inspection |
| CSS additions | Product action, signature badge and buyer action styles | PASS — selectors present |

**Not run:** real browser interaction, visual viewport checks, WhatsApp hand-off on a device, Lighthouse and live structured-data validation. This repository has no package manifest or configured automated browser-test runner. The production branch was not changed by this feature branch.


## 2026-11-17 — Kitchen pairings and quick enquiry builder

**Branch:** feature/kitchen-pairings-quick-enquiry  
**Test type:** Focused static source inspection

| Test | Expected result | Result |
|---|---|---|
| Kitchen pairing content | Five spice guides with requested cooking uses | PASS — 5 cards found |
| Pairing language support | English and Marathi text for each pairing | PASS — bilingual data attributes present |
| Quick enquiry builder | Buyer type, five spice checkboxes, pack dropdowns and optional location | PASS — all controls found |
| Pack-size controls | Each spice has a selectable pack size | PASS — 5 dropdowns, disabled until selected |
| WhatsApp message | Selected buyer, items, sizes and optional location included | PASS — message assembled and URL-encoded |
| Language toggle integration | Buyer labels, pack labels and city placeholder switch language | PASS — existing translation routine handles labels/options; placeholder updated on toggle |
| Mobile-friendly styling | Responsive pairing grid and full-width submit action | PASS — mobile CSS rules added |
| Existing sections and controls | Existing product cards and language toggle preserved | PASS — source anchors and handlers retained |

**Not run:** real-browser interaction, visual viewport checks, keyboard/screen-reader review, WhatsApp hand-off on a device, and Lighthouse. The project has no configured browser-test runner. Manual verification is still recommended before production deployment.


## 2026-12-12 — Gazetteer article and site QA corrections

**Branch:** `qa/fix-sitemap-accessibility-and-seo`  
**Scope:** Sitemap coverage, homepage mobile-menu keyboard behaviour, food-history article citations/social metadata, and image-rights documentation.  
**Test type:** GitHub repository source inspection; no production files changed.

| Test | Expected result | Result |
|---|---|---|
| Sitemap XML structure | Well-formed URL set | PASS — opening/closing structure and 11 URL entries checked |
| Sitemap target files | Every listed URL maps to a repository page | PASS — all 11 targets found |
| Recent editorial URLs | Kolhapur food-history and Urus/Jatra pages included | PASS |
| Gazetteer article reference targets | Every in-page reference points to a bibliography entry | PASS — 11 entries, no missing targets |
| Gazetteer article duplicate IDs | No duplicate IDs | PASS — none found |
| References 8 and 11 | Used sources cited in English and Marathi | PASS — both citations added in both language sections |
| Article social preview | Open Graph and Twitter image metadata | PASS — source tags present |
| Homepage menu relationship | Menu button references its navigation element | PASS — `aria-controls` and matching ID present |
| Escape key | Closes expanded mobile navigation and returns focus | PASS — handler present in source |
| Outside click | Closes expanded mobile navigation | PASS — handler present in source |
| Image rights record | Unconfirmed rights clearly identified | PASS — per-image permission checklist added; no permission falsely claimed |

**Not run / still pending:** live browser interaction, responsive viewport screenshots, visual Marathi review, screen-reader testing, external image load checks, Lighthouse, structured-data live validation, and verification of commercial image permissions. Source-level presence of keyboard handlers is not a substitute for actual keyboard testing.

**Rights note:** The image-credit document now lists outstanding permission checks. The business owner still needs to confirm ownership/licences for the identified photographs or replace images where permission cannot be obtained. No image asset was altered.

**Production status:** No changes were pushed to `main`; this QA correction remains on a review branch.
