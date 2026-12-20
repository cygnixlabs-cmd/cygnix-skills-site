// Homepage "Check my site": runs the free AI-visibility check inline via POST https://mcp.cygnixlabs.com/v1/free-check.
// Cloudflare Turnstile (sitekey below; skills.cygnixlabs.com is on the widget's hostname list). No cookies, no analytics.
// Without JavaScript the form still works as before: it opens the free check on mcp.cygnixlabs.com (GET, new tab).
(function () {
  "use strict";
  var API = "https://mcp.cygnixlabs.com/v1/free-check";
  var FALLBACK = "https://mcp.cygnixlabs.com/ai-visibility-check";
  var SITEKEY = "0x4AAAAAAGYiP18piCsCyn8s";
  var $ = function (id) { return document.getElementById(id); };
  var form = $("chk-form");
  if (!form || !window.fetch || !window.Promise) return;
  var input = $("chk-url"), btn = $("chk-btn"), out = $("chk-out"), capBox = $("chk-captcha"), res = $("chk-result");
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var fallbackUrl = function (u) { return FALLBACK + "?url=" + encodeURIComponent(u || "") + "&utm_source=skills&utm_medium=site&utm_content=home_check_box"; };

  function say(kind, html) { out.className = "chk-out " + kind; out.innerHTML = html; out.hidden = false; }
  function fail(msg, u) {
    say("err", esc(msg) + ' <a href="' + esc(fallbackUrl(u)) + '" target="_blank" rel="noopener">Run the free check on mcp.cygnixlabs.com</a>.');
  }

  // ---- Turnstile (explicit render, interaction-only: most people never see a challenge) ----
  var ts = { id: null, token: "", waiters: [], failed: false, ready: null };
  function settle(t) { ts.token = t || ""; if (t) { var w = ts.waiters.splice(0); for (var i = 0; i < w.length; i++) w[i](t); } }
  function loadTurnstile() {
    if (ts.ready) return ts.ready;
    ts.ready = new Promise(function (resolve) {
      if (window.turnstile) return resolve(true);
      var s = document.createElement("script");
      s.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
      s.async = true; s.defer = true;
      s.onload = function () { resolve(!!window.turnstile); };
      s.onerror = function () { resolve(false); };
      document.head.appendChild(s);
      setTimeout(function () { resolve(!!window.turnstile); }, 12000);
    }).then(function (ok) {
      if (!ok || !capBox) { ts.failed = true; return false; }
      try {
        capBox.hidden = false;
        ts.id = window.turnstile.render(capBox, {
          sitekey: SITEKEY, appearance: "interaction-only", "refresh-expired": "auto", retry: "auto",
          callback: settle, "expired-callback": function () { settle(""); }, "error-callback": function () { settle(""); }
        });
      } catch (e) { ts.failed = true; return false; }
      return true;
    });
    return ts.ready;
  }
  function waitToken(ms) {
    return loadTurnstile().then(function (ok) {
      if (!ok || ts.failed) return "";
      if (ts.token) return ts.token;
      return new Promise(function (r) { ts.waiters.push(r); setTimeout(function () { r(ts.token); }, ms); });
    });
  }
  function resetToken() { ts.token = ""; if (window.turnstile && ts.id != null) { try { window.turnstile.reset(ts.id); } catch (e) {} } }
  // Preload the widget once the visitor focuses the box, so the token is usually ready on submit.
  input.addEventListener("focus", function () { loadTurnstile(); }, { once: true });

  // ---- render ----
  var allowed = function (v) { return v === true ? '<span class="ok">yes</span>' : v === false ? '<span class="bad">NO</span>' : '<span class="unk">unknown</span>'; };
  function paint(r) {
    var blocked = r.status === "blocked";
    var h = '<h3>Results for <span class="chk-u">' + esc(r.url) + "</span></h3>";
    if (blocked) {
      h += '<p class="chk-out err">' + esc(r.blocked && r.blocked.message || "We could not read this site.") + "</p>";
    } else {
      h += '<div class="chk-score"><b>' + (r.score == null ? "–" : esc(r.score)) + '</b><span>/ 100</span></div>' +
        '<p class="chk-note">AI-search readiness score from 13 weighted checks. It is not a ChatGPT ranking.</p>';
      var ti = r.top_issues || [];
      h += "<h4>" + (ti.length === 1 ? "Top issue" : ti.length ? "Top " + ti.length + " issues" : "Top issues") + "</h4>";
      h += ti.length ? '<ol class="chk-issues">' + ti.map(function (x) {
        return "<li><b>" + esc(x.check) + ' <span class="chk-note">(−' + esc(x.lost_points) + " points)</span></b> " + esc(x.fix) + "</li>";
      }).join("") + "</ol>" : '<p class="chk-note">No issues found. Every check passed on this page.</p>';
      if (r.issues_total > ti.length) h += '<p class="chk-note">' + (r.issues_total - ti.length) + ' more issue(s) in the full fix list on the <a href="' + esc(fallbackUrl(r.url)) + '" target="_blank" rel="noopener">free check page</a>.</p>';
      h += '<div class="chk-cols"><div><h4>Checks</h4><ul class="chk-list">' + (r.checks || []).map(function (c) {
        return "<li><span>" + esc(c.name) + '</span><span class="' + (c.pass ? "ok" : "bad") + '">' + esc(c.points) + "/" + esc(c.max) + "</span></li>";
      }).join("") + '</ul></div><div><h4>AI crawler access (robots.txt)</h4><div class="chk-scroll"><table><thead><tr><th>Crawler</th><th>Owner</th><th>Role</th><th>Allowed</th></tr></thead><tbody>' +
        (r.crawlers || []).map(function (b) { return "<tr><td>" + esc(b.bot) + "</td><td>" + esc(b.owner) + "</td><td>" + esc(b.role) + "</td><td>" + allowed(b.allowed) + "</td></tr>"; }).join("") +
        "</tbody></table></div></div></div>";
    }
    if (r.share_url && /^https:\/\/mcp\.cygnixlabs\.com\//.test(r.share_url)) h += '<p class="chk-note">Share this result: <a href="' + esc(r.share_url) + '" target="_blank" rel="noopener">' + esc(r.share_url) + "</a></p>";
    h += '<div class="chk-cta"><a class="btn btn-p" href="https://mcp.cygnixlabs.com/?utm_source=skills&amp;utm_medium=site&amp;utm_content=home_check_result#signup">Start free</a>' +
      '<a class="btn btn-g" href="' + esc(fallbackUrl(r.url)) + '" target="_blank" rel="noopener">Get the full fix list</a></div>' +
      '<p class="chk-note">Start free at mcp.cygnixlabs.com: connect Cygnix in Claude or ChatGPT and ask it to fix these.</p>';
    res.innerHTML = h; res.hidden = false;
    try { res.scrollIntoView({ behavior: "smooth", block: "start" }); } catch (e) {}
  }

  var busy = false;
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (busy) return;
    var u = input.value.trim();
    if (!u) { fail("Enter your website address, for example yourbusiness.com", ""); input.focus(); return; }
    busy = true; btn.disabled = true; res.hidden = true;
    say("ok", "Checking you're human…");
    waitToken(15000).then(function (tok) {
      if (!tok) {
        fail(ts.failed ? "The human check could not load (an ad or script blocker may be blocking challenges.cloudflare.com)." : "Please wait for the “I am human” check to finish (or tick it), then press the button again.", u);
        return null;
      }
      say("ok", "Reading your site the way AI crawlers do…");
      var ctl = window.AbortController ? new AbortController() : null;
      var timer = ctl ? setTimeout(function () { ctl.abort(); }, 60000) : null;
      return fetch(API, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ url: u, captcha_token: tok }), signal: ctl ? ctl.signal : undefined })
        .then(function (r) { return r.json().catch(function () { return null; }).then(function (j) { return { ok: r.ok, status: r.status, j: j }; }); })
        .then(function (x) {
          resetToken();
          if (timer) clearTimeout(timer);
          if (!x.ok || !x.j || x.j.error) {
            var m = x.j && x.j.error && x.j.error.message;
            if (!m) m = x.status === 429 ? "Too many checks right now. Please try again later." : "Something went wrong.";
            fail(m, u); return;
          }
          out.hidden = true; out.textContent = "";
          paint(x.j);
        });
    }).catch(function () { resetToken(); fail("Network error. Please try again.", u); })
      .then(function () { busy = false; btn.disabled = false; });
  });
})();
