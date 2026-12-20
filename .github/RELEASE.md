# Codefy site release checks

GitHub Actions builds an approved set of public files from main and deploys that folder to GitHub Pages. Visitors receive a static site. Python and the minifiers run only during the build.

## One-time setup and asset policy

- Before pushing the workflow, select **Settings → Pages → Build and deployment → Source → GitHub Actions**. Keep the existing custom domain and DNS. Confirm HTTPS is enforced. Verify the domain in the owner's GitHub Pages settings as well as in Search Console. Disable any other deployment that uploads the whole repository.
- Keep the repository private if your plan supports private source with public Pages. A public repository exposes its history and editable sources independently of Pages. Keep credentials and unpublished client material out of Git. Revoke any exposed credential. Existing public copies can persist in caches and archives.
- Edit the original CSS and JavaScript as usual. The build publishes versioned, minified copies, retains vendor notices and omits source maps. Every file delivered to a browser can still be saved. Allow crawlers to load the same resources as visitors.
- Review new assets before listing their exact paths in `.github/public-assets.txt`. Only referenced entries are packaged. Check dynamically constructed paths manually. Update the page list in the checker and sitemap for new indexable pages. Review `build_pages.py` for new static root files, asset formats or external services. Google ownership HTML files must contain the matching verification line. The content security policy allows the existing map and local scripts. Revisit it before adding analytics or a form endpoint.
- For an optional local production preview, use a Python virtual environment with `python -m pip install rcssmin==1.2.1 rjsmin==1.2.4`, run `python .github/build_pages.py ../codefy-preview` with a new output path, then `python -m http.server 8080 --bind 127.0.0.1 --directory ../codefy-preview`. CI pins the Linux wheels by hash.

## Publishing

1. Run `python3 .github/check_release.py` from the repository root. Preview with `python3 -m http.server 8080 --bind 127.0.0.1` at [localhost](http://localhost:8080/). Paths use the root of the custom domain.
2. Check the displayed prices, phone numbers, inbox, Instagram and Facebook destinations with the business owner. Confirm the BCI description and testimonial permissions. Keep financial outcomes, testimonials and support commitments tied to verified records. Confirm paid integrations, taxes, recurring costs and ownership with each quote.
3. Push to main and wait for **Publish Codefy** to finish. Check the Pages deployment commit, HTTPS setting and custom domain. Run `python3 .github/check_release.py --live` against the published version. Investigate any mismatch, HTTP error or intermittent failure. Verify the legacy detail URLs in a browser. The two compatibility pages use immediate static refreshes.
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
