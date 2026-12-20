# Codefy site release checks

The site publishes from the repository root on GitHub Pages. Keep CNAME, the new story directories and the assets together. No Python, server process or build step runs on the website. The optional checker uses the Python 3 standard library on a maintainer’s machine.

## Publishing

1. Run `python3 .github/check_release.py` from the repository root. Preview with `python3 -m http.server 8080` at [localhost](http://localhost:8080/). Paths use the root of the custom domain.
2. Check the displayed prices, phone numbers, inbox, Instagram and Facebook destinations with the business owner. Confirm the BCI description and testimonial permissions. Keep financial outcomes, testimonials and support commitments tied to verified records. Confirm paid integrations, taxes, recurring costs and ownership with each quote.
3. Publish through the existing Pages branch. Check the Pages deployment commit, HTTPS setting and custom domain. Run `python3 .github/check_release.py --live` against the published version. Investigate any mismatch, HTTP error or intermittent failure. Verify the legacy detail URLs in a browser. The two compatibility pages use immediate static refreshes.
4. In the verified Search Console property, submit [sitemap.xml](https://www.codefy.in/sitemap.xml). Inspect all nine URLs for crawl access, selected canonical and rendered text. Check the organization and breadcrumbs with Google’s Rich Results Test and Schema.org validator. Preview shared links after caches refresh.
5. Test each plan on desktop and mobile. Confirm the correct draft, an editable message, a working call link and the copy fallback. With approval, send a test from each channel and confirm one receipt. No form data or secret belongs in the repository.
6. Check mobile menus, carousel controls, FAQ, image previews and project filters with keyboard and touch. Retest with JavaScript disabled. Repeat the same mobile performance test after asset changes. Check field LCP, INP and CLS at the 75th percentile once data is available.

## Weekly lead and search review

The shared script emits a DOM event named `codefy:interaction`. It also pushes to an existing dataLayer if configured. No remote analytics, identifiers or contact fields are sent by the event code. An authorised analytics integration may listen to the DOM event or the data layer. Choose one to avoid double counting.

| Event | Meaning |
| --- | --- |
| plan_select | A website plan was selected |
| contact_click | A call, email or WhatsApp action was attempted |
| product_click | An outbound product link was selected |

A click does not confirm receipt. Record a lead only after the team receives a message or call. Keep customer identifiers out of analytics. If adding a hosted form later, require a confirmed provider response and deduplicate before recording generate_lead.

Use the following columns in a private weekly tracker. Leave unavailable data blank. Compare the latest 28 days with the preceding 28 days by landing page and device.

| Week | Landing page | Device | Query group | Impressions | Clicks | Organic sessions | Plan selections | Contact clicks | Received | Qualified organic enquiries | Product clicks | Activations |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Group Search Console queries by Codefy, DocFixer, Minty and non-brand services. Calculate click-through rate as clicks divided by impressions. Divide attributable qualified enquiries by organic sessions for the enquiry rate. Confirm product sign-ups independently on each product. Review total counts alongside rates and annotate publication dates and promotions.

At day 30, review pricing questions and snippet performance. At day 60, check which service and project pages bring qualified visits and seek client-approved references. At day 90, use actual enquiries and product outcomes to select new case studies. If Minty receives a new domain, update its links, structured data and event hostname together and test redirects before announcing it.
