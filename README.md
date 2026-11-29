# Cygnix Labs skills hub: skills.cygnixlabs.com

A two-page, 3D site (home `index.html` + `pricing.html`) for Cygnix Labs SEO + AEO tools, packages and contact. It's a static site served from GitHub Pages.

## Structure
- `template.html`: homepage source (problem → what our tools find → results process → tools → FAQ → contact). No prices on the homepage.
- `pricing-template.html`: pricing page (white-label audit $99 / 4 for $299, monthly plans, one-time, how payment works, pricing FAQ, booking form).
- **Packages and payment copy live in `build.py`** (`packs`, `BOOK`, `PAY_SHORT`, `PAY_LEAD`, `PAY_NOTE`). Change them there when a payment method (PayPal, Wise, bank) is chosen, then rebuild. Buttons open the contact form with the package preselected; `pricing.html?package=<exact option>#contact` also preselects.
- `build.py`: writes `index.html`, `pricing.html`, `llms.txt`, `sitemap.xml` and `robots.txt` from the template plus `feed/cygnix-listings.json`
  - `python3 build.py --fetch` pulls the latest feed from `cygnixlabs-cmd/cygnix-seo-skills/feed/` first
  - At runtime the page also refreshes the tool cards from the same raw GitHub feed, so new listings appear without a rebuild. The cards are prerendered in HTML for crawlers.
- `assets/js/scene.js`: the Three.js hero, with the eagle core, orbiting tool cards, and "not indexed" pages being scanned and fixed. Three.js r160 is vendored in `assets/vendor/`.
  - The scene only loads on desktop with WebGL. Mobile, low-memory devices and `prefers-reduced-motion` get a light CSS 3D fallback.
- `assets/js/main.js`: renders the feed, the contact form, and the "Talk to us" guided assistant.
- The excluded actor slugs (`EXCLUDE`) in both `build.py` and `main.js` keep other projects' actors off the site.

## Forms (no backend)
Public contact is **sales@cygnixlabs.com** and **+965 5178 5758** only (set in `build.py` as `EMAIL`/`PHONE`, used via `{{EMAIL}}`, `{{PHONE}}`, `{{TEL}}` in the templates). Owner decision 29 Nov 2026: sales@ is the main public address; info@ is not being used for now.
- FormSubmit shut down (formsubmit.co returns 521; formsubmit.io announced the shutdown for 15 July 2026), so it is no longer used.
- Backend: [Formgong](https://formgong.com) free plan (1,000 submissions a month). The existing Formgong account and access key were created with info@cygnixlabs.com, so form submissions still arrive in that inbox until the owner changes the Formgong delivery address to sales@cygnixlabs.com. Put the public `fk_…` access key in `FORM_KEY` at the top of `assets/js/main.js` and redeploy.
- While `FORM_KEY` is empty, the contact form and the chat handoff open the visitor's email app with the message addressed to sales@cygnixlabs.com.
- `?package=consultation` (also `free-check`, `sample`, or any exact package name) preselects the package. The "Book a free 15-min consultation" buttons use it.

## Deploy
- `main` holds the source. `./deploy.sh` builds the site and publishes it to the `gh-pages` branch, which GitHub Pages serves.
- Live now at https://cygnixlabs-cmd.github.io/cygnix-skills-site/
- **Custom domain:** add a DNS record `CNAME  skills  →  cygnixlabs-cmd.github.io`, then set the domain:
  `gh api -X PUT repos/cygnixlabs-cmd/cygnix-skills-site/pages -f cname=skills.cygnixlabs.com`
  Then run `./deploy.sh` again. It copies `CNAME` into gh-pages once the domain is set. Turn on "Enforce HTTPS" when the certificate is issued:
  `gh api -X PUT repos/cygnixlabs-cmd/cygnix-skills-site/pages -F https_enforced=true`

## Content rules
- No fake testimonials or stats.
- Mock screens are labelled EXAMPLE or SAMPLE LAYOUT.
- The chat says it is an automated guide, and the team replies by email.

## Motion layer (`assets/js/motion.js`)
- GSAP 3.12.5, ScrollTrigger and Lenis 1.1.20 are vendored in `assets/vendor/`. Motion only animates transform and opacity.
- An inline head script sets `html.motion`, which turns motion on unless reduced motion is requested. It also sets `html.motion-lg` on desktops (981px or wider) with 4 GB of memory or more. The script sets these classes before first paint, so the layout never shifts.
- On `motion-lg`, the site gets smooth scroll, the pinned How it works sequence, the pinned Who it's for carousel, the particle background and the section depth exits.
- Phones get lighter, one-shot reveals.
- With reduced motion turned on, the page is static.

## Problem landing pages (added 2026-11-01)
- Content lives in `problems_data.py` (`PROBLEMS`, `TOOLS`); `build_problems.py` renders `problems.html` (hub) and one root-level page per problem (`<slug>.html`), reusing the pricing page chrome, contact form, chat and footer.
- Flat root URLs on purpose: the JS and chat KB use relative asset/page paths, so sub-folders would break them.
- `build.py` also adds the homepage "Problems we solve" section (`{{PROBLEM_CARDS}}`), nav + footer links, sitemap entries and an llms.txt section.
- Each page: WebPage + Service (free first audit Offer, areaServed incl. Kuwait/Saudi) + FAQPage JSON-LD, canonical, OG/Twitter tags.
- To add a page: append a dict to `PROBLEMS` (tools must be live Cygnix Apify slugs in `TOOLS`), then `./deploy.sh`.
