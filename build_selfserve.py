# Generates prompts.html and freelancers.html from the partner.html page chrome. Run: python3 build_selfserve.py (after build.py).
import re, json, html, pathlib
SITE = 'https://skills.cygnixlabs.com'
START = 'https://mcp.cygnixlabs.com/?utm_source=skills&amp;utm_medium=site&amp;utm_content=CONTENT#signup'
PDF = 'assets/docs/cygnix-sample-audit-skills-cygnixlabs-2026-12-14.pdf'
base = open('partner.html', encoding='utf-8').read()
def e(t): return html.escape(t, quote=True)
def page(slug, title, desc, ogt, ogd, crumb, ld_extra, style, main, cta_label, cta_href):
    s = base
    s = re.sub(r'<title>.*?</title>', '<title>' + e(title) + '</title>', s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + e(desc) + '">', s, count=1)
    s = s.replace(SITE + '/partner.html', SITE + '/' + slug)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="' + e(ogt) + '">', s, count=1)
    s = re.sub(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="' + e(ogt) + '">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + e(ogd) + '">', s, count=1)
    s = re.sub(r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="' + e(ogd) + '">', s, count=1)
    url = SITE + '/' + slug
    graph = [{"@type": "WebPage", "@id": url + "#page", "url": url, "name": title, "description": desc, "inLanguage": "en",
              "isPartOf": {"@id": SITE + "/#site"}, "publisher": {"@id": SITE + "/#org"}, "dateModified": "2026-12-14",
              "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}},
             {"@type": "Organization", "@id": SITE + "/#org", "name": "Cygnix Labs", "url": SITE + "/", "logo": SITE + "/apple-touch-icon.png", "email": "sales@cygnixlabs.com"},
             {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Cygnix Labs", "publisher": {"@id": SITE + "/#org"}}] + ld_extra
    ldj = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + ldj + '</script>', s, count=1, flags=re.S)
    s = re.sub(r'<style>.*?</style>', lambda m: '<style>' + style + '</style>', s, count=1, flags=re.S)
    s = re.sub(r'<nav aria-label="Main">.*?</nav>', '<nav aria-label="Main"><a href="./">Home</a><a href="./#start">How it works</a><a href="prompts.html">Prompts</a><a href="freelancers.html">Freelancers</a><a href="problems.html">Problems we solve</a><a href="pricing.html">Pricing</a></nav>', s, count=1, flags=re.S)
    s = re.sub(r'<a class="btn btn-p btn-sm" href="mailto:[^"]*">Apply</a>', '<a class="btn btn-p btn-sm" href="' + cta_href + '">' + cta_label + '</a>', s, count=1)
    s = re.sub(r'<main id="main">.*?</main>', lambda m: '<main id="main">\n' + main + '\n</main>', s, count=1, flags=re.S)
    assert 'Apply</a>' not in s.split('<main')[0], slug
    open(slug, 'w', encoding='utf-8').write(s)

STYLE = '''
  .wrapn{max-width:980px;margin:0 auto}
  .pgrp{margin:34px 0 0}.pgrp>h2{text-align:left;margin:0 0 6px}.pgrp>p{color:var(--muted);margin:0 0 14px}
  .plist{display:grid;grid-template-columns:1fr 1fr;gap:14px}
  .pcard{padding:18px;display:flex;flex-direction:column;gap:10px}
  .pcard .pt{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13.5px;color:var(--text);background:#08101F;border:1px solid var(--line);border-radius:10px;padding:10px 12px;white-space:pre-wrap}
  .pcard .pw{color:#CBD5E1;font-size:14px;margin:0}.pcard .pw b{color:var(--cyan2)}
  .pcard .row{display:flex;justify-content:space-between;align-items:center;gap:10px}.pcard small{color:var(--muted)}
  .steps3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.steps3 .glass{padding:20px}.steps3 b.n{font-size:13px;letter-spacing:.1em;color:var(--cyan2)}
  .steps3 h3{margin:6px 0 8px}.steps3 p{margin:0;color:#CBD5E1}
  .fl2{display:grid;grid-template-columns:1fr 1fr;gap:18px}.fl2 .glass{padding:22px}.fl2 ul{margin:8px 0 0;padding-left:20px;color:#CBD5E1}
  @media (max-width:860px){.plist,.steps3,.fl2{grid-template-columns:1fr}}
'''
COPYJS = '''<script>
document.addEventListener('click',function(ev){var b=ev.target.closest('[data-copy]');if(!b)return;var t=document.getElementById(b.getAttribute('data-copy'));if(!t)return;
 var txt=t.textContent;var done=function(){var o=b.textContent;b.textContent='Copied';setTimeout(function(){b.textContent=o},1500)};
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(done,function(){sel(t);})}else{sel(t)}
 function sel(n){var r=document.createRange();r.selectNodeContents(n);var s=getSelection();s.removeAllRanges();s.addRange(r);b.textContent='Press Ctrl+C'}});
</script>'''

GROUPS = [
 ("Fix my SEO", "Find what's wrong and get the fixes written for you.", [
  ("Audit https://yoursite.com and give me the top 5 fixes, highest impact first.", "A score for each page and the 5 biggest issues, with which pages they affect and the tool that fixes each."),
  ("Fix my titles and meta descriptions on https://yoursite.com.", "Ready-to-paste title tags and meta descriptions, length- and pixel-checked, with where to paste them."),
  ("Check https://yoursite.com/page for on-page SEO problems.", "A 0-100 on-page score with every check, from headings and alt text to canonical tags and Open Graph."),
  ("Write the JSON-LD schema my homepage https://yoursite.com is missing.", "Ready-to-paste structured data built from what the page already shows, validated against schema.org."),
  ("I've published the fixes. Verify them and show me before and after.", "A free re-check of the same pages, with before/after scores and each issue marked Fixed or Still open."),
 ]),
 ("Get found by AI (AEO)", "Make your site easy for ChatGPT, Claude, Perplexity and Google AI Overviews to read and cite.", [
  ("Why doesn't ChatGPT mention my business? My site is https://yoursite.com.", "An AI-search readiness score, which AI crawlers can reach you, and what to fix first."),
  ("Can ChatGPT, Claude and Perplexity crawl https://yoursite.com? Check my robots.txt.", "What each AI crawler token controls, whether it's allowed, and any control mistakes."),
  ("Is https://yoursite.com eligible for Google AI Overviews and AI Mode?", "A pass/fail list for snippet eligibility and the preview card (title, image, description)."),
  ("Create an llms.txt file for https://yoursite.com.", "A ready-to-upload llms.txt in the llmstxt.org format, built from your homepage and sitemap."),
 ]),
 ("Content", "Plan pages that answer what people search and ask.", [
  ("Write a content brief for \"emergency dentist in Kuwait\" for a local clinic.", "Search intent, title options, a meta draft, an H2 outline and the questions the page should answer."),
  ("Group these keywords into topics and tell me which page each group should target: (paste your list)", "Topic clusters with a pillar keyword each, so one cluster becomes one page."),
  ("Which of my Search Console queries are quick wins for https://yoursite.com?", "Queries with good positions but weak clicks, and pages close to page one. Needs Search Console connected."),
 ]),
 ("For freelancers and clients", "Turn the results into client work.", [
  ("Audit my client's site https://clientsite.com and write a client-ready summary with the top 5 fixes in plain English.", "The audit plus a short summary you can paste into an email or proposal."),
  ("Give me ready-to-paste fixes for my client's top 3 issues, with steps for their WordPress site.", "The fix code and where to paste it in WordPress (Yoast or Rank Math), Shopify, Wix or plain HTML."),
  ("Turn this audit into a white-label PDF report for my client \"Client Name\".", "A client-ready PDF with your own branding. Needs the Agency plan."),
 ]),
]
n = 0; parts = []; howto = []
for g, gd, items in GROUPS:
    cards = []
    for q, w in items:
        n += 1; pid = 'p%d' % n
        cards.append('<div class="pcard glass"><div class="pt" id="%s">%s</div><p class="pw"><b>What you get:</b> %s</p><div class="row"><small>%s</small><button class="btn btn-g btn-sm" type="button" data-copy="%s">Copy prompt</button></div></div>' % (pid, e(q), e(w), e(g), pid))
    parts.append('<div class="pgrp"><h2>%s</h2><p>%s</p><div class="plist">%s</div></div>' % (e(g), e(gd), "\n".join(cards)))
print('prompts', n)
main_p = '''<section class="phero" id="top" aria-label="Prompt library"><div class="wrap"><div>
  <span class="pill"><span class="dot"></span>Prompt library · %d prompts</span>
  <h1>Copy a prompt. <span class="c">Let AI do the SEO.</span></h1>
  <p class="lead">Plain-English prompts for Claude and ChatGPT with the Cygnix connector. Copy one, swap in your own address, and paste it into a chat. Each card says what you get back.</p>
  <div class="ctas"><a class="btn btn-p" href="%s">Start free</a><a class="btn btn-g" href="https://mcp.cygnixlabs.com/connect?utm_source=skills&amp;utm_medium=site&amp;utm_content=prompts_connect">How to connect</a></div>
  <ul class="ticks"><li><span class="dot"></span>Works in Claude and ChatGPT</li><li><span class="dot"></span>Free plan: 50 tool calls a week</li><li><span class="dot"></span>No SEO jargon needed</li></ul>
</div></div></section>
<section id="library"><div class="wrap"><div class="wrapn">
%s
<h3 style="text-align:center;margin:36px 0 6px">New to Cygnix?</h3>
<p class="muted-note" style="color:var(--muted);text-align:center;margin-top:0">Connect Cygnix in <a href="https://mcp.cygnixlabs.com/setup/claude?utm_source=skills&amp;utm_medium=site&amp;utm_content=prompts_claude">Claude</a> or <a href="https://mcp.cygnixlabs.com/setup/chatgpt?utm_source=skills&amp;utm_medium=site&amp;utm_content=prompts_chatgpt">ChatGPT</a>, then come back and copy a prompt.</p>
</div></div></section>
%s''' % (n, START.replace('CONTENT', 'prompts_hero'), "\n".join(parts), COPYJS)
ld_p = [{"@type": "ItemList", "@id": SITE + "/prompts.html#list", "name": "Cygnix prompt library", "numberOfItems": n,
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": q} for i, q in enumerate([q for _, _, it in GROUPS for q, _ in it])]}]
page('prompts.html', 'SEO and AEO prompts for Claude and ChatGPT | Cygnix', 'Copy-paste prompts that let Claude or ChatGPT do your SEO and AEO with the Cygnix connector: audits, fixes, AI search, content and client work.',
     'SEO and AEO prompt library for Claude and ChatGPT', 'Copy a prompt, paste it into Claude or ChatGPT with Cygnix connected, and get the audit, the fixes and ready-to-paste code.', 'Prompt library', ld_p, STYLE, main_p,
     'Start free', START.replace('CONTENT', 'prompts_nav'))

main_f = '''<section class="phero" id="top" aria-label="For freelancers"><div class="wrap"><div>
  <span class="pill"><span class="dot"></span>For freelancers and small agencies</span>
  <h1>Client SEO + AEO audits <span class="c">in about 10 minutes</span></h1>
  <p class="lead">Connect Cygnix to Claude or ChatGPT, audit a client's site, and get the score, the top fixes and ready-to-paste code. Turn it into a client report with your own branding on the Agency plan.</p>
  <div class="ctas"><a class="btn btn-p" href="%s">Start free</a><a class="btn btn-g" href="%s">See a sample report (PDF)</a></div>
  <ul class="ticks"><li><span class="dot"></span>Free plan to try it on a real client site</li><li><span class="dot"></span>White-label PDF reports on the Agency plan</li><li><span class="dot"></span>Before/after re-checks to prove your work</li></ul>
</div>
<div><a href="%s" style="display:block;max-width:420px;margin:0 auto"><img src="assets/docs/sample-report-page1.jpg" width="720" height="1019" alt="First page of the Cygnix sample audit report for skills.cygnixlabs.com" style="width:100%%;height:auto;border-radius:14px;border:1px solid var(--line);box-shadow:0 20px 60px rgba(0,0,0,.45)"></a></div>
</div></section>
<section id="workflow"><div class="wrap"><div class="wrapn">
 <p class="eyebrow">The workflow</p><h2>From client URL to client report</h2>
 <div class="steps3">
  <div class="glass"><b class="n">1 · AUDIT</b><h3>Run the audit</h3><p>Ask: "Audit https://clientsite.com and give me the top 5 fixes." Cygnix checks up to 10 pages plus robots.txt, the sitemap and llms.txt, and ranks what matters most.</p></div>
  <div class="glass"><b class="n">2 · FIX</b><h3>Get the fixes</h3><p>Ready-to-paste titles, meta descriptions, schema, llms.txt and robots.txt, with steps for WordPress, Shopify, Wix or plain HTML. You or the client paste them in.</p></div>
  <div class="glass"><b class="n">3 · PROVE</b><h3>Verify and report</h3><p>A free re-check shows before/after scores. On the Agency plan, turn the results into a PDF report with your agency's name, logo and colours.</p></div>
 </div>
</div></div></section>
<section id="sample"><div class="wrap"><div class="wrapn">
 <p class="eyebrow">Real example</p><h2>What your client gets</h2>
 <div class="fl2">
  <div class="glass"><h3 style="margin-top:0">Sample report</h3><p>A real Cygnix audit of our own site, skills.cygnixlabs.com, from 14 Dec 2026: scores, plain-English fixes and ready-to-paste code. This one carries the Cygnix brand. White-label reports carry yours.</p>
   <p><a class="btn btn-g btn-sm" href="%s">Open the sample report (PDF)</a></p></div>
  <div class="glass"><h3 style="margin-top:0">The result, after the fixes</h3><p>We pasted the fixes Cygnix wrote and re-checked the same day:</p>
   <ul><li>Average page score <strong>85 → 100</strong> across 4 pages</li><li><strong>3 of 3</strong> top issues fixed</li><li>Verified 14 Dec 2026 with the built-in before/after check</li></ul></div>
 </div>
</div></div></section>
<section id="pricing-links"><div class="wrap"><div class="wrapn">
 <p class="eyebrow">Pricing</p><h2>Do it yourself, or hand it to us</h2>
 <div class="fl2">
  <div class="glass"><h3 style="margin-top:0">Self-serve with Cygnix in Claude or ChatGPT</h3><ul><li>Free plan: 50 tool calls a week, no card</li><li>Agency plan: $99/month, 100,000 tool calls a month plus white-label PDF reports</li></ul>
   <p><a class="btn btn-p btn-sm" href="https://mcp.cygnixlabs.com/?utm_source=skills&amp;utm_medium=site&amp;utm_content=freelancers_pricing#pricing">See all hosted plans</a></p></div>
  <div class="glass"><h3 style="margin-top:0">Done-for-you, under your brand</h3><ul><li>White-label AI visibility audit: $99 per client site, or 4 for $299</li><li>Our team runs the audit and delivers it under your agency's brand</li></ul>
   <p><a class="btn btn-g btn-sm" href="pricing.html#agencies">White-label pricing</a> <a class="btn btn-g btn-sm" href="partner.html">Partner programme</a></p></div>
 </div>
 <p style="text-align:center;color:var(--muted);margin-top:22px">Ready-made prompts for client work are in the <a href="prompts.html">prompt library</a>.</p>
</div></div></section>''' % (START.replace('CONTENT', 'freelancers_hero'), PDF, PDF, PDF)
page('freelancers.html', 'Client SEO + AEO audits for freelancers | Cygnix Labs', 'Run client SEO and AEO audits in Claude or ChatGPT with Cygnix: score, top fixes, ready-to-paste code and white-label PDF reports.',
     'Client SEO + AEO audits in about 10 minutes', 'Audit a client site in Claude or ChatGPT with Cygnix and turn it into a white-label report. See a real sample report.', 'For freelancers', [], STYLE, main_f,
     'Start free', START.replace('CONTENT', 'freelancers_nav'))
print('pages ok')
