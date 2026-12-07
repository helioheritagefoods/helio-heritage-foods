# Helio Heritage Foods — SEO review checklist

Branch: `seo/organic-growth-review-2026-12`
Target: `main`
Status: review only. Do not merge or deploy until the owner approves.

## Changes in this review

- Homepage title and meta/OG description now lead with turmeric powder while retaining Kolhapuri spice relevance.
- Homepage includes Schema.org `LocalBusiness` JSON-LD using the supplied business name, Turambe address, business phone and email. No opening hours, ratings, coordinates or unsupported claims were invented.
- Existing turmeric cooking article has been rewritten with practical use, measuring, storage and buying guidance, and an internal WhatsApp enquiry link.
- Turmeric quality article has been consolidated. Repeated buyer checklists and repeated home-test warnings were removed; it now clearly states that sensory/home tests do not prove purity or safety.
- Marathi spice guide metadata now targets natural Marathi terms and declares `inLanguage: mr-IN` in Article structured data. Homepage footer links directly to the Marathi guide.
- Product-card images now reserve a consistent 4:3 display area. Existing images already use lazy loading and asynchronous decoding.
- Homepage queues `whatsapp_enquiry_click` events for WhatsApp links and the product enquiry-list form. Event parameters include source, link text, URL, page path and language.

## Sitemap audit

All 25 URLs currently listed in `sitemap.xml` were checked against repository files on the review branch's base revision; every listed target exists, including the homepage, blog index, product and wholesale pages, 17 article pages and policy pages. No sitemap URL was removed or added because no broken target was found.

## Image optimisation — remaining manual step

This review improves layout stability but does **not** re-encode the source image files. The connected GitHub file interface exposes text updates, not a safe image-processing pipeline. Before merging, optimise the largest original product photographs with a verified image encoder (for example, Sharp or ImageMagick):

1. Keep the original files as backups.
2. Generate WebP (and AVIF only if the hosting/browser fallback is configured) at the actual display dimensions; use a maximum 1200 px long edge for large editorial/product imagery and about 640 px for card thumbnails.
3. Start around quality 80–85, compare each output visually, and retain the original if fine spice texture or label text degrades.
4. Add `srcset`/`sizes` only when matching responsive variants exist; do not point HTML at files that have not been generated.
5. Recheck actual byte sizes and mobile loading after the variants are deployed.

## WhatsApp analytics — activation required

No GA4 Measurement ID or Google Tag Manager container was present in the homepage source when reviewed. The code queues the event, but **no analytics reporting will occur until an analytics destination is connected**.

1. Owner supplies/approves the GA4 Measurement ID or GTM container ID.
2. Install the corresponding Google tag/GTM snippet through the approved configuration.
3. In GTM, create a Custom Event trigger for `whatsapp_enquiry_click` and a GA4 Event tag with the same event name.
4. Map `enquiry_source`, `link_text`, `link_url`, `page_path` and `page_language` as event parameters.
5. Test both ordinary WhatsApp links and the multi-product enquiry form in GTM Preview and GA4 DebugView/Realtime before marking the event as a key event.

Do not add a made-up Measurement ID or report enquiries as measured until this setup is tested.

## Review and validation checklist

- [ ] Check the rendered homepage title and description in a browser.
- [ ] Validate LocalBusiness JSON-LD with Google's Rich Results Test / Schema Markup Validator; confirm the displayed address and contact details.
- [ ] Check both turmeric articles on mobile and desktop; verify all internal links and source links.
- [ ] Check Marathi page text, fonts, metadata and WhatsApp link.
- [ ] Run an HTML validator and inspect browser console errors.
- [ ] Confirm every sitemap URL still resolves after deployment; submit the sitemap in Search Console after an approved production release.
- [ ] Run PageSpeed Insights before/after and complete the image-byte optimisation step above.
- [ ] Configure and test GA4/GTM before treating WhatsApp event counts as a KPI.

## Explicit non-actions

No changes were made to `main`. No pull request merge, GitHub Pages deployment, production publication, Search Console submission or analytics account configuration was performed.
