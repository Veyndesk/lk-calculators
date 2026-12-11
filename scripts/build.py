#!/usr/bin/env python3
"""Builds the Sri Lanka Calculators pages into docs/. Run: python3 scripts/build.py

Every page shares the header, footer, SEO + structured data, a "quick answer" summary
(for search engines and AI assistants), FAQ, and the tools grid.
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent / "docs"
BASE = "https://veyndesk.github.io/lk-calculators/"
UPDATED = "2026-12-10"
UPDATED_TXT = "December 2026"

TOOLS = [
    ("nic/", "🪪", "NIC number decoder", "Birthday, age and gender from a NIC. Old ↔ new NIC converter."),
    ("salary-calculator/", "💰", "Salary & APIT calculator", "Take-home pay after APIT (PAYE) tax and EPF, plus ETF."),
    ("ceb-bill-calculator/", "💡", "CEB bill calculator", "Electricity bill from units, with the current domestic tariff."),
    ("loan-calculator/", "🏦", "Loan & lease calculator", "Monthly instalment, total interest and payment schedule."),
]
SISTER = [("https://veyndesk.github.io/sinhala/", "අ", "Sinhala tools", "Singlish to Sinhala typing, keyboard, FM to Unicode."),
          ("https://veyndesk.github.io/Locationtracker/tools/", "📍", "Location tools", "Where am I, postal code, land area in perches."),
          ("https://veyndesk.github.io/device-test/", "✓", "Device tests", "Mic, webcam, speaker, keyboard, mouse and dead pixel tests.")]

LOGO = ('<svg class="logo" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#2f6bff"/>'
        '<text x="16" y="22" text-anchor="middle" font-size="15" font-weight="800" fill="#fff" '
        'font-family="system-ui, sans-serif">Rs</text></svg>')
MOON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>')
GRID = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/>'
        '<rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>')

CSS = """
@font-face{font-family:"Noto Sans Sinhala";font-weight:400;font-display:swap;src:url(%(up)svendor/fonts/noto-sans-sinhala-sinhala-400-normal.woff2) format("woff2")}
@font-face{font-family:"Noto Sans Sinhala";font-weight:700;font-display:swap;src:url(%(up)svendor/fonts/noto-sans-sinhala-sinhala-700-normal.woff2) format("woff2")}
body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans Sinhala","Iskoola Pota",sans-serif}
.si{font-family:"Noto Sans Sinhala","Iskoola Pota","Nirmala UI",sans-serif}
textarea{font:inherit;font-size:18px;line-height:1.7;width:100%%;min-height:150px;padding:14px;border:1px solid var(--border);border-radius:14px;background:var(--surface-2);color:var(--text);resize:vertical}
textarea:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.out{font-size:clamp(20px,4.6vw,26px);line-height:1.75;min-height:120px;white-space:pre-wrap;overflow-wrap:anywhere;padding:14px;border-radius:14px;background:var(--surface);border:1px dashed var(--border)}
.out:empty::before{content:attr(data-empty);color:var(--muted);font-size:16px}
.answer{border-left:4px solid var(--accent);background:var(--surface);border-radius:12px;padding:14px 16px;box-shadow:var(--shadow)}
.answer p{margin:0}
.map-table{width:100%%;border-collapse:collapse;font-size:15px}
.map-table th,.map-table td{padding:8px 10px;border-bottom:1px solid var(--border);text-align:left}
.map-table th{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.map-table td.si{font-size:22px}
.map-table code{font-size:14px}
.tablewrap{overflow-x:auto;-webkit-overflow-scrolling:touch}
.cols{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(min(100%%,300px),1fr))}
.updated{font-size:13px;color:var(--muted);margin:6px 0 0}
"""


def href(slug, depth):
    if slug.startswith("http"):
        return slug
    up = "../" * depth
    return up + slug if slug else (up or "./")


def tools_grid(current, depth, sister=True):
    items = TOOLS + (SISTER if sister else [])
    out = []
    for slug, icon, name, desc in items:
        cur = ' aria-current="page"' if slug == current else ""
        out.append(f'<a class="tool" href="{href(slug, depth)}"{cur}><span class="ic si" aria-hidden="true">{icon}</span>'
                   f'<div><b>{html.escape(name)}</b><span>{html.escape(desc)}</span></div></a>')
    return '<div class="tools">' + "".join(out) + "</div>"


def page(p):
    slug, depth = p["slug"], (1 if p["slug"] else 0)
    up = "../" * depth
    url = BASE + slug
    faq = p.get("faq", [])
    graph = [
        {"@type": "WebApplication", "@id": url + "#app", "name": p["app_name"], "alternateName": p.get("alt_names", []),
         "url": url, "description": p["description"], "inLanguage": ["en", "si"],
         "applicationCategory": p.get("category", "FinanceApplication"), "operatingSystem": "Any (web browser)", "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "dateModified": UPDATED,
         "featureList": p.get("features", []),
         "publisher": {"@type": "Organization", "name": "Veyndesk", "url": "https://veyndesk.github.io/", "sameAs": ["https://github.com/veyndesk"]}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Sri Lanka Calculators", "item": BASE}] + (
            [{"@type": "ListItem", "position": 2, "name": p["app_name"], "item": url}] if slug else [])},
    ]
    if p.get("steps"):
        graph.append({"@type": "HowTo", "name": p.get("steps_title", "How to use " + p["app_name"]),
                      "step": [{"@type": "HowToStep", "position": i, "name": t, "text": html.unescape(d)} for i, (t, d) in enumerate(p["steps"], 1)]})
    if faq:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    ld = {"@context": "https://schema.org", "@graph": graph}

    steps = "".join(f'<div class="card"><h3><b>{i}</b>{html.escape(t)}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(p.get("steps", []), 1))
    faq_html = "".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in faq)
    info = f'<div class="answer"><p><b>Quick answer:</b> {p["answer"]}</p><p class="updated">{p.get("basis", "")}Updated {UPDATED_TXT} · Free · No sign-up · Nothing is uploaded</p></div>'
    if steps:
        info += f'<div><h2>{html.escape(p.get("steps_title", "How to use it"))}</h2></div><div class="steps">{steps}</div>'
    info += p.get("extra", "")
    if faq_html:
        info += f'<div class="card faq"><h2 style="font-size:18px;margin:0 0 14px">Frequently asked questions – නිතර අසන ප්‍රශ්න</h2>{faq_html}</div>'
    info += '<div><h2>More free Sri Lanka calculators</h2></div>' + tools_grid(slug, depth)
    crumbs = "" if not slug else f'<p class="crumbs"><a href="{up}">Sri Lanka Calculators</a> › {html.escape(p["app_name"])}</p>'
    scripts = "".join(f'<script src="{up}{s}"></script>' for s in p.get("scripts", []))

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(p["title"])}</title>
<meta name="description" content="{html.escape(p["description"])}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}"><link rel="alternate" hreflang="si" href="{url}"><link rel="alternate" hreflang="x-default" href="{url}">
<meta name="theme-color" content="#f5f6f8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0b0d12" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website"><meta property="og:site_name" content="Veyndesk">
<meta property="og:title" content="{html.escape(p["title"])}"><meta property="og:description" content="{html.escape(p["description"])}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}og-image.png"><meta property="og:locale" content="en_US"><meta property="og:locale:alternate" content="si_LK">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<link rel="preload" href="{up}vendor/fonts/noto-sans-sinhala-sinhala-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/tools.css">
<style>{CSS % {"up": up}}{p.get("css", "")}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="{up or './'}">{LOGO}<span>Sri Lanka Calculators<small>by Veyndesk</small></span></a>
    <div class="spacer"></div>
    <a class="btn small-btn" href="{up or './'}#tools" aria-label="All calculators">{GRID}<span>All</span></a>
    <button class="icon-btn" id="themeBtn" aria-label="Toggle dark mode">{MOON}</button>
  </div>
</header>
<main class="wrap">
  {crumbs}
  <div class="hero"><h1>{p["h1"]}</h1><p>{p["intro"]}</p></div>
  {p["body"]}
  <section class="info" id="tools">{info}</section>
</main>
<footer>
  <div class="wrap">
    <span>© <span id="year"></span> <a href="https://veyndesk.github.io/">Veyndesk</a></span>
    <a href="{up or './'}">Sri Lanka Calculators</a>
    <a href="https://veyndesk.github.io/sinhala/">Sinhala tools</a>
    <a href="https://veyndesk.github.io/Locationtracker/tools/">Location tools</a>
    <a href="https://github.com/veyndesk/lk-calculators" rel="noopener">Source on GitHub</a>
    <span>Estimates only. Nothing you enter is uploaded.</span>
  </div>
</footer>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="{up}assets/calc.js"></script>
{scripts}
<script>
{p.get("js", "")}
</script>
</body>
</html>
"""



EXTRA_CSS = """
.form{display:grid;gap:12px}
.form label.field{font-size:14px}
.big-in{font-size:22px!important;font-family:var(--mono);min-height:56px!important;letter-spacing:.02em}
.lines{display:grid;gap:0;margin:0}
.lines>div{display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-bottom:1px solid var(--border);font-size:15.5px}
.lines>div:last-child{border-bottom:0}
.lines{min-width:0}.lines>div>span{min-width:0}.lines b{font-family:var(--mono);text-align:right;overflow-wrap:anywhere;font-size:15px}
.lines .total{font-weight:700;font-size:17px}
.lines .minus b{color:var(--bad)}
.err{color:var(--bad);font-size:14.5px;margin:8px 0 0;min-height:1.4em}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.chips button{min-height:36px;padding:4px 12px;font-size:13.5px;border-radius:99px;font-family:var(--mono);font-weight:500}
.rates-note{font-size:13.5px;color:var(--muted)}
.map-table td.num,.map-table th.num{text-align:right;font-family:var(--mono)}
input[type=checkbox]{width:20px;height:20px;accent-color:var(--accent)}
"""

PAGES = []

# ------------------------------------------------------------------ hub
PAGES.append(dict(
    slug="", app_name="Sri Lanka Calculators", alt_names=["Sri Lanka online calculators"], no_more=False,
    title="Sri Lanka Calculators – NIC, Salary & APIT, CEB Bill, Loan",
    description="Free Sri Lanka calculators: NIC number to birthday, take-home salary with APIT and EPF, CEB electricity bill and loan or lease instalments. Current 2026 rates.",
    h1='Sri Lanka calculators <span class="si" style="color:var(--muted);font-weight:600">· ගණක යන්ත්‍ර</span>',
    intro="Quick, accurate calculators made for Sri Lanka, using the rates in force today. Free, no sign-up, and nothing you enter leaves your phone.",
    features=["NIC number decoder and old/new NIC converter", "Salary, APIT (PAYE), EPF and ETF calculator", "CEB domestic electricity bill calculator", "Loan and lease instalment calculator"],
    body="%%GRID%%",
    answer="This site has four free calculators for Sri Lanka: a NIC decoder (birthday, age and gender from a NIC number), a salary calculator (APIT tax, EPF and take-home pay), a CEB electricity bill calculator using the tariff effective 11 May 2026, and a loan or lease instalment calculator.",
    faq=[("Are these calculators free?", "Yes. All calculators are free, with no sign-up and no ads."),
         ("Are the rates up to date?", "Each page shows the rate table it uses and the date it took effect. The salary calculator uses the APIT table in force since 1 April 2025, and the CEB calculator uses the domestic tariff effective 11 May 2026."),
         ("Is my NIC number or salary stored?", "No. Every calculation runs in your browser. Nothing is sent to a server.")],
))

# ------------------------------------------------------------------ NIC
PAGES.append(dict(
    slug="nic/", app_name="NIC number decoder", alt_names=["NIC birthday finder", "Old NIC to new NIC converter", "ජාතික හැඳුනුම්පත් අංකය"],
    category="UtilitiesApplication",
    title="NIC Birthday Finder – Sri Lanka NIC to Date of Birth & Gender",
    description="Find the birthday, age and gender from a Sri Lankan NIC number, and convert an old NIC (9 digits + V) to the new 12-digit NIC. Free, instant, nothing stored.",
    h1='NIC number decoder <span class="si" style="color:var(--muted);font-weight:600">· හැඳුනුම්පත් අංකය</span>',
    intro="Type a Sri Lankan NIC number to see the date of birth, age and gender, and to convert between the old and new formats.",
    features=["Date of birth, age, weekday and gender from a NIC", "Old 9-digit NIC to new 12-digit NIC and back", "Validation with clear error messages"],
    body="""
<div class="stack">
  <div class="card">
    <label class="label" for="nic">NIC number (old or new)</label>
    <input type="text" id="nic" class="big-in" style="margin-top:8px" inputmode="text" autocapitalize="characters" autocomplete="off" spellcheck="false" maxlength="14" placeholder="911042754V or 199110402754">
    <div class="chips"><button type="button" data-n="741922757V">741922757V</button><button type="button" data-n="199260100123">199260100123</button></div>
    <p class="err" id="err" role="alert"></p>
  </div>
  <div class="result hidden" id="res" aria-live="polite">
    <div class="k">Date of birth · උපන් දිනය</div>
    <div class="v" id="dob" style="font-size:clamp(28px,8vw,44px)"></div>
    <p class="sub" id="dobSub"></p>
    <div class="row"><button class="primary big-btn" id="copyBtn">📋 Copy details</button></div>
  </div>
  <div class="card hidden" id="detail">
    <div class="lines" id="lines"></div>
  </div>
</div>""",
    js=r"""
const { $, copy } = UI;
let last = null;
function run() {
  const r = LK.decodeNIC($('nic').value); last = r.ok ? r : null;
  $('err').textContent = r.ok ? '' : r.error;
  $('res').classList.toggle('hidden', !r.ok); $('detail').classList.toggle('hidden', !r.ok);
  if (!r.ok) return;
  $('dob').textContent = r.dobText;
  $('dobSub').textContent = r.weekday + ' · ' + r.gender + ' (' + r.genderSi + ') · ' + r.age + ' years old';
  const rows = [['Gender · ස්ත්‍රී/පුරුෂ', r.gender], ['Age today · වයස', r.age + ' years'], ['Born on a', r.weekday], ['Date (YYYY-MM-DD)', r.iso],
    ['New NIC (12 digits)', r.newNic], ['Old NIC', r.oldNic || 'No old-format number exists'], ['Format entered', r.format === 'old' ? 'Old (9 digits + letter)' : 'New (12 digits)']];
  if (r.voter) rows.push(['Letter', r.voter]);
  $('lines').innerHTML = rows.map(([k, v]) => '<div><span>' + k + '</span><b>' + v + '</b></div>').join('');
}
$('nic').addEventListener('input', run);
document.querySelectorAll('.chips [data-n]').forEach((b) => b.addEventListener('click', () => { $('nic').value = b.dataset.n; run(); }));
$('copyBtn').addEventListener('click', () => last && copy('NIC ' + $('nic').value.trim().toUpperCase() + '\nDate of birth: ' + last.dobText + ' (' + last.weekday + ')\nGender: ' + last.gender + '\nAge: ' + last.age + '\nNew NIC: ' + last.newNic + (last.oldNic ? '\nOld NIC: ' + last.oldNic : ''), 'Details'));
""",
    answer="A Sri Lankan NIC number contains the holder's birth year and the day of the year they were born. In an old NIC such as 741922757V, 74 is the year 1974 and 192 is the day number, which is 10 July. If the day number is above 500 the holder is female, and you subtract 500. The new 12-digit NIC writes the year in full: 197419202757.",
    steps=[("Type the NIC number", "Old format (9 digits and V or X) or the new 12-digit format."),
           ("Read the birthday", "The date of birth, age, weekday and gender appear instantly."),
           ("Convert the format", "The same card in the other format is shown below, ready to copy.")],
    steps_title="How to find a birthday from a NIC number",
    extra="""<div><h2>How a NIC number is built</h2></div>
<div class="cols">
 <div class="card tablewrap"><div class="card-h"><h3 class="label">Old NIC · 74 192 275 7 V</h3></div><table class="map-table"><tbody>
  <tr><td><code>74</code></td><td>Birth year (1974)</td></tr><tr><td><code>192</code></td><td>Day of the year. Add 500 for women (692).</td></tr>
  <tr><td><code>275</code></td><td>Serial number</td></tr><tr><td><code>7</code></td><td>Check digit</td></tr><tr><td><code>V</code></td><td>V or X letter</td></tr></tbody></table></div>
 <div class="card tablewrap"><div class="card-h"><h3 class="label">New NIC · 1974 192 0275 7</h3></div><table class="map-table"><tbody>
  <tr><td><code>1974</code></td><td>Birth year in full</td></tr><tr><td><code>192</code></td><td>Day of the year (same rule)</td></tr>
  <tr><td><code>0275</code></td><td>Serial number with a 0 added in front</td></tr><tr><td><code>7</code></td><td>Check digit</td></tr></tbody></table></div>
</div>""",
    faq=[("How do I convert an old NIC to the new NIC number?", "Put 19 in front of the number, add a 0 after the fifth digit of the old number, and drop the letter. 741922757V becomes 197419202757."),
         ("How do I know the gender from a NIC?", "Look at the three-digit day number. If it is 500 or more, the holder is female and the real day number is that value minus 500. Below 500 means male."),
         ("Why is the birthday one day off on some websites?", "The NIC day number always counts February as 29 days, even in years that are not leap years. So 1 March is always day 61. Tools that ignore this show the wrong date for birthdays after February in non-leap years."),
         ("What do V and X mean at the end of an old NIC?", "V generally meant the holder was eligible to vote when the card was issued, and X meant not eligible. The new 12-digit NIC has no letter."),
         ("Is the NIC number I type saved?", "No. The number is decoded in your browser and is never sent anywhere.")],
))

# ------------------------------------------------------------------ Salary
PAGES.append(dict(
    slug="salary-calculator/", app_name="Sri Lanka salary & APIT calculator", alt_names=["APIT calculator", "PAYE tax calculator Sri Lanka", "Take-home salary calculator", "EPF ETF calculator"],
    title="Salary Calculator Sri Lanka 2026 – APIT (PAYE), EPF & Take-Home",
    description="Calculate your take-home salary in Sri Lanka for 2026. Shows APIT (PAYE) tax, EPF 8%, employer EPF 12% and ETF 3% from your gross monthly salary. Free and private.",
    h1="Salary & APIT calculator – Sri Lanka",
    intro="Enter your gross monthly salary to see your APIT (PAYE) tax, EPF deduction and take-home pay, plus what your employer pays on top.",
    features=["APIT (PAYE) tax using IRD Table 01", "EPF 8%, employer EPF 12%, ETF 3%", "Monthly and yearly view", "Cost to company"],
    basis="Uses the APIT table in force since 1 April 2025 (2025/26 and 2026/27). ",
    body="""
<div class="grid2">
  <div class="card form">
    <label class="field">Gross monthly salary (Rs) · දළ මාසික වැටුප
      <input type="text" id="gross" class="big-in" inputmode="decimal" autocomplete="off" value="250,000"></label>
    <div class="chips"><button type="button" data-g="100000">100k</button><button type="button" data-g="150000">150k</button><button type="button" data-g="200000">200k</button><button type="button" data-g="300000">300k</button><button type="button" data-g="500000">500k</button></div>
    <label class="field">EPF-liable salary (Rs), if different
      <input type="text" id="base" inputmode="decimal" autocomplete="off" placeholder="Same as gross"></label>
    <p class="rates-note">EPF and ETF are paid on your basic salary and fixed allowances, not on overtime. Leave this blank if you are not sure.</p>
  </div>
  <div class="stack">
    <div class="result" aria-live="polite">
      <div class="k">Take-home pay per month · අතට ලැබෙන වැටුප</div>
      <div class="v" id="net" style="font-size:clamp(30px,9vw,48px)"></div>
      <p class="sub" id="netSub"></p>
      <div class="row"><button class="primary big-btn" id="copyBtn">📋 Copy breakdown</button></div>
    </div>
    <div class="card"><div class="card-h"><h2>Your payslip</h2></div><div class="lines" id="lines"></div></div>
    <div class="card"><div class="card-h"><h2>Paid by your employer on top</h2></div><div class="lines" id="er"></div></div>
  </div>
</div>""",
    js=r"""
const { $, copy, num } = UI; const M = LK.money;
let last = null;
function run() {
  const r = LK.salary(num('gross'), $('base').value.trim() === '' ? null : num('base')); last = r;
  $('net').textContent = M(r.net, 0);
  $('netSub').textContent = M(r.net * 12, 0) + ' a year · tax is ' + (r.effective * 100).toFixed(1) + '% of gross' + (r.marginal ? ' · top band ' + (r.marginal * 100) + '%' : ' · no APIT at this salary');
  $('lines').innerHTML = '<div><span>Gross salary</span><b>' + M(r.gross) + '</b></div>' +
    '<div class="minus"><span>APIT (PAYE) tax</span><b>− ' + M(r.apit) + '</b></div>' +
    '<div class="minus"><span>EPF, employee 8%</span><b>− ' + M(r.epf) + '</b></div>' +
    '<div class="total"><span>Take-home pay</span><b>' + M(r.net) + '</b></div>';
  $('er').innerHTML = '<div><span>EPF, employer 12%</span><b>' + M(r.epfEr) + '</b></div><div><span>ETF 3%</span><b>' + M(r.etf) + '</b></div>' +
    '<div><span>Total into your EPF + ETF each month</span><b>' + M(r.retirement) + '</b></div><div class="total"><span>Cost to company</span><b>' + M(r.costToCompany) + '</b></div>';
}
['gross', 'base'].forEach((id) => $(id).addEventListener('input', run));
document.querySelectorAll('.chips [data-g]').forEach((b) => b.addEventListener('click', () => { $('gross').value = (+b.dataset.g).toLocaleString('en-LK'); run(); }));
$('copyBtn').addEventListener('click', () => copy('Gross salary: ' + M(last.gross) + '\nAPIT (PAYE): ' + M(last.apit) + '\nEPF 8%: ' + M(last.epf) + '\nTake-home: ' + M(last.net) + '\nEmployer EPF 12%: ' + M(last.epfEr) + '\nETF 3%: ' + M(last.etf), 'Breakdown'));
run();
""",
    answer="In Sri Lanka, salary up to Rs 150,000 a month (Rs 1,800,000 a year) is free of APIT. Above that, tax is 6% on the next Rs 1,000,000 a year, then 18%, 24% and 30% on each next Rs 500,000, and 36% on the rest. Employees also pay 8% EPF. For example, a gross salary of Rs 250,000 pays Rs 8,000 APIT and Rs 20,000 EPF, leaving Rs 222,000.",
    steps=[("Enter your gross monthly salary", "Your total pay before any deductions."),
           ("Adjust the EPF salary if needed", "Only if part of your pay, such as overtime, is not EPF-liable."),
           ("Read your take-home pay", "With APIT, EPF and employer contributions shown line by line.")],
    steps_title="How to calculate take-home salary in Sri Lanka",
    extra="%%APIT_TABLE%%",
    faq=[("How much salary is tax free in Sri Lanka?", "Rs 150,000 a month, which is Rs 1,800,000 a year, is free of APIT for a resident employee. This relief has applied since 1 April 2025."),
         ("How is APIT calculated on a salary of Rs 200,000?", "Rs 200,000 a month is Rs 50,000 above the tax-free amount, taxed at 6%. APIT is Rs 3,000 a month."),
         ("Is EPF deducted before calculating APIT?", "No. APIT is calculated on your gross salary. The 8% EPF contribution does not reduce your taxable income."),
         ("What are the EPF and ETF rates?", "The employee pays 8% EPF. The employer pays 12% EPF and 3% ETF on top of the salary, so 23% of your EPF-liable salary goes to your funds each month."),
         ("Does this cover bonuses and second jobs?", "No. It covers regular monthly pay from your main employment (IRD Table 01). Bonuses, lump sums and second employment use other tables."),
         ("Is this an official tax calculation?", "No. It is an estimate based on the published Inland Revenue table. Your employer's payroll figure is the official deduction.")],
))

# ------------------------------------------------------------------ CEB
PAGES.append(dict(
    slug="ceb-bill-calculator/", app_name="CEB electricity bill calculator", alt_names=["CEB bill calculator", "LECO bill calculator", "විදුලි බිල ගණනය"],
    category="UtilitiesApplication",
    title="CEB Bill Calculator 2026 – Sri Lanka Electricity Bill by Units",
    description="Calculate your CEB or LECO home electricity bill from the units used. Uses the domestic tariff effective 11 May 2026, with fixed charge and SSCL shown line by line.",
    h1='CEB bill calculator <span class="si" style="color:var(--muted);font-weight:600">· විදුලි බිල</span>',
    intro="Enter the units on your meter reading to see your home electricity bill, block by block. Works for CEB and LECO domestic connections.",
    features=["Domestic tariff effective 11 May 2026", "Block-by-block breakdown with fixed charge", "Billing-period (days) adjustment", "Optional SSCL 2.5% line"],
    basis="Uses the domestic tariff approved by PUCSL, effective 11 May 2026. ",
    body="""
<div class="grid2">
  <div class="card form">
    <label class="field">Units used (kWh) · භාවිත කළ ඒකක
      <input type="number" id="units" class="big-in" inputmode="numeric" min="0" max="5000" value="120"></label>
    <div class="chips"><button type="button" data-u="30">30</button><button type="button" data-u="60">60</button><button type="button" data-u="90">90</button><button type="button" data-u="120">120</button><button type="button" data-u="180">180</button><button type="button" data-u="250">250</button></div>
    <label class="field">Days in the billing period
      <input type="number" id="days" inputmode="numeric" min="1" max="92" value="30"></label>
    <label class="row" style="font-size:15px"><input type="checkbox" id="sscl" checked> Add SSCL (2.5% levy)</label>
    <p class="rates-note" id="tip"></p>
  </div>
  <div class="stack">
    <div class="result" aria-live="polite">
      <div class="k">Estimated bill · බිල් මුදල</div>
      <div class="v" id="total" style="font-size:clamp(30px,9vw,48px)"></div>
      <p class="sub" id="sub"></p>
      <div class="row"><button class="primary big-btn" id="copyBtn">📋 Copy breakdown</button></div>
    </div>
    <div class="card"><div class="card-h"><h2>Breakdown</h2></div><div class="lines" id="lines"></div></div>
  </div>
</div>""",
    js=r"""
const { $, copy, num } = UI; const M = LK.money;
let last = null;
function run() {
  const r = LK.cebBill(num('units'), num('days') || 30, $('sscl').checked); last = r;
  $('total').textContent = M(r.total);
  $('sub').textContent = r.units + ' units in ' + r.days + ' days · tariff band: ' + r.band + (r.units ? ' · ' + M(r.perUnit) + ' per unit overall' : '');
  $('lines').innerHTML = r.lines.map((l) => '<div><span>' + l.units + ' units × Rs ' + l.rate.toFixed(2) + '</span><b>' + M(l.amount) + '</b></div>').join('') +
    '<div><span>Fixed charge</span><b>' + M(r.fixed) + '</b></div>' + (r.sscl ? '<div><span>SSCL 2.5%</span><b>' + M(r.sscl) + '</b></div>' : '') +
    '<div class="total"><span>Total</span><b>' + M(r.total) + '</b></div>';
  // show the cliff edges honestly
  const f = (n) => Math.floor(n * r.days / 30); let tip = '';
  if (r.units > f(60) && r.units <= f(60) + 15) tip = 'You are just over ' + f(60) + ' units. At ' + f(60) + ' units this bill would be ' + M(LK.cebBill(f(60), r.days, $('sscl').checked).total) + ', because the whole bill moves to higher rates above that.';
  else if (r.units > f(180) && r.units <= f(180) + 30) tip = 'You are just over ' + f(180) + ' units. At ' + f(180) + ' units this bill would be ' + M(LK.cebBill(f(180), r.days, $('sscl').checked).total) + '.';
  else if (r.units <= f(60) && r.units > f(60) - 10) tip = 'Staying at or under ' + f(60) + ' units keeps you on the lowest rates.';
  $('tip').textContent = tip;
}
['units', 'days', 'sscl'].forEach((id) => $(id).addEventListener('input', run));
document.querySelectorAll('.chips [data-u]').forEach((b) => b.addEventListener('click', () => { $('units').value = b.dataset.u; run(); }));
$('copyBtn').addEventListener('click', () => copy('Electricity bill estimate (' + last.units + ' units, ' + last.days + ' days)\n' + last.lines.map((l) => l.units + ' × Rs ' + l.rate.toFixed(2) + ' = ' + M(l.amount)).join('\n') + '\nFixed charge: ' + M(last.fixed) + (last.sscl ? '\nSSCL: ' + M(last.sscl) : '') + '\nTotal: ' + M(last.total), 'Breakdown'));
run();
""",
    answer="A Sri Lankan home electricity bill is the units used multiplied by block rates, plus one fixed charge. Up to 60 units a month costs Rs 5 for the first 30 and Rs 9 for the next 30. If you use more than 60, the whole bill is priced at higher rates starting at Rs 14, and above 180 units it is Rs 32.50 for the first 180 and Rs 100 for each unit after. For example, 120 units costs Rs 3,280 before the 2.5% SSCL.",
    steps=[("Enter the units", "The difference between this month's and last month's meter readings."),
           ("Check the days", "Rates are for 30 days. If your bill covers more or fewer days, change the number."),
           ("Read the bill", "Each block, the fixed charge and the levy are listed separately.")],
    steps_title="How to calculate a CEB bill from units",
    extra="%%CEB_TABLE%%",
    faq=[("How many units is free or cheapest?", "There are no free units. The cheapest rates apply if you use 60 units or fewer in a 30-day month: Rs 5 a unit for the first 30 and Rs 9 for the next 30."),
         ("Why did my bill jump when I used just over 60 units?", "The domestic tariff has two ladders. At 60 units the bill is Rs 630. At 61 units every unit is re-priced on the higher ladder, so the bill is Rs 1,260 before the levy."),
         ("What happens above 180 units?", "The whole bill is re-priced: Rs 32.50 for each of the first 180 units, Rs 100 for each unit above 180, and a fixed charge of Rs 2,500."),
         ("Is the LECO rate the same as CEB?", "Yes. LECO and CEB domestic customers are billed on the same tariff schedule approved by PUCSL."),
         ("What is SSCL on the bill?", "The Social Security Contribution Levy, 2.5%, added on top of the energy and fixed charges. You can switch it off above to compare with the tariff table."),
         ("Will this match my bill exactly?", "It is an estimate. Your bill may differ because of the exact number of days, arrears, or a tariff change after May 2026.")],
))

# ------------------------------------------------------------------ Loan
PAGES.append(dict(
    slug="loan-calculator/", app_name="Loan and lease calculator", alt_names=["EMI calculator Sri Lanka", "Leasing calculator Sri Lanka", "ණය වාරික ගණනය"],
    title="Loan & Leasing Calculator Sri Lanka – Monthly Instalment (EMI)",
    description="Calculate the monthly instalment for a loan or vehicle lease in Sri Lanka. See total interest, total repayment and a full payment schedule. Free and private.",
    h1='Loan & lease calculator <span class="si" style="color:var(--muted);font-weight:600">· ණය වාරික</span>',
    intro="Find the monthly instalment for a personal loan, housing loan or vehicle lease, and see how much interest you pay in total.",
    features=["Monthly instalment (EMI) on a reducing balance", "Vehicle price and down payment option", "Total interest and total repayment", "Year-by-year payment schedule"],
    body="""
<div class="grid2">
  <div class="card form">
    <label class="field">Loan amount or vehicle price (Rs) · ණය මුදල
      <input type="text" id="amount" class="big-in" inputmode="decimal" autocomplete="off" value="5,000,000"></label>
    <label class="field">Down payment (Rs), optional
      <input type="text" id="down" inputmode="decimal" autocomplete="off" placeholder="0"></label>
    <div class="row">
      <label class="field grow">Interest rate (% a year) · පොලිය
        <input type="number" id="rate" inputmode="decimal" min="0" max="60" step="0.05" value="13"></label>
      <label class="field grow">Period (years) · කාලය
        <input type="number" id="years" inputmode="decimal" min="0.25" max="30" step="0.25" value="5"></label>
    </div>
    <div class="chips"><button type="button" data-y="1">1y</button><button type="button" data-y="3">3y</button><button type="button" data-y="5">5y</button><button type="button" data-y="7">7y</button><button type="button" data-y="10">10y</button><button type="button" data-y="20">20y</button></div>
    <p class="rates-note">Use the yearly rate your bank or leasing company quotes. This uses the reducing-balance method, which banks apply to loans and leases.</p>
  </div>
  <div class="stack">
    <div class="result" aria-live="polite">
      <div class="k">Monthly instalment · මාසික වාරිකය</div>
      <div class="v" id="emi" style="font-size:clamp(30px,9vw,48px)"></div>
      <p class="sub" id="sub"></p>
      <div class="row"><button class="primary big-btn" id="copyBtn">📋 Copy summary</button></div>
    </div>
    <div class="card"><div class="lines" id="lines"></div></div>
    <div class="card tablewrap"><div class="card-h"><h2>Year by year</h2></div><table class="map-table" id="sched"></table></div>
  </div>
</div>""",
    js=r"""
const { $, copy, num } = UI; const M = LK.money;
let last = null;
function run() {
  const financed = Math.max(0, num('amount') - num('down')), months = Math.max(1, Math.round((num('years') || 0) * 12));
  const r = LK.loan(financed, num('rate'), months); last = r;
  $('emi').textContent = M(r.emi);
  $('sub').textContent = r.months + ' payments · ' + M(financed, 0) + ' financed';
  $('lines').innerHTML = '<div><span>Amount financed</span><b>' + M(r.amount) + '</b></div><div><span>Total interest</span><b>' + M(r.totalInterest) + '</b></div>' +
    '<div class="total"><span>Total you repay</span><b>' + M(r.totalPaid) + '</b></div><div><span>Interest as % of the loan</span><b>' + (r.amount ? (r.totalInterest / r.amount * 100).toFixed(1) : '0.0') + '%</b></div>';
  let html = '<thead><tr><th>Year</th><th class="num">Principal</th><th class="num">Interest</th><th class="num">Balance</th></tr></thead><tbody>';
  for (let y = 0; y * 12 < r.rows.length; y++) {
    const part = r.rows.slice(y * 12, y * 12 + 12);
    const p = part.reduce((a, x) => a + x.principal, 0), i = part.reduce((a, x) => a + x.interest, 0);
    html += '<tr><td>' + (y + 1) + '</td><td class="num">' + M(p, 0) + '</td><td class="num">' + M(i, 0) + '</td><td class="num">' + M(part[part.length - 1].balance, 0) + '</td></tr>';
  }
  $('sched').innerHTML = html + '</tbody>';
}
['amount', 'down', 'rate', 'years'].forEach((id) => $(id).addEventListener('input', run));
document.querySelectorAll('.chips [data-y]').forEach((b) => b.addEventListener('click', () => { $('years').value = b.dataset.y; run(); }));
$('copyBtn').addEventListener('click', () => copy('Loan: ' + M(last.amount) + ' at ' + num('rate') + '% for ' + last.months + ' months\nMonthly instalment: ' + M(last.emi) + '\nTotal interest: ' + M(last.totalInterest) + '\nTotal repayment: ' + M(last.totalPaid), 'Summary'));
run();
""",
    answer="A loan or lease instalment is calculated on a reducing balance: EMI = P × r × (1 + r)ⁿ ÷ ((1 + r)ⁿ − 1), where P is the amount financed, r is the monthly interest rate and n is the number of months. For example, Rs 5,000,000 at 13% a year over 5 years is Rs 113,765.37 a month, with Rs 1,825,922 total interest.",
    steps=[("Enter the amount", "The loan amount, or the vehicle price and your down payment."),
           ("Enter the rate and period", "The yearly interest rate quoted to you, and the number of years."),
           ("Read the instalment", "With total interest and a year-by-year schedule.")],
    steps_title="How to calculate a loan instalment",
    faq=[("How is a leasing instalment calculated in Sri Lanka?", "Banks and leasing companies use the reducing-balance method. Each month you pay interest on the balance still owed, plus part of the principal, in equal instalments."),
         ("Why is my quoted instalment different?", "Quotes can include insurance, documentation fees, VAT on charges or a different effective rate. Ask for the annual effective rate and enter that."),
         ("Does a bigger down payment help?", "Yes. It reduces the amount financed, so both the instalment and the total interest fall. Try a few values to compare."),
         ("What is the difference between flat rate and reducing rate?", "A flat rate charges interest on the full original amount for the whole period. A reducing rate charges interest only on what you still owe, so the same percentage costs less.")],
))


def apit_table():
    rows = [("Up to 150,000", "0%", "No tax"), ("150,001 – 233,333", "6%", "6% × salary − 9,000"), ("233,334 – 275,000", "18%", "18% × salary − 37,000"),
            ("275,001 – 316,667", "24%", "24% × salary − 53,500"), ("316,668 – 358,333", "30%", "30% × salary − 72,500"), ("Above 358,333", "36%", "36% × salary − 94,000")]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    ex = [100000, 150000, 200000, 250000, 300000, 400000, 500000, 1000000]
    js = ("global.window={};" f"require({json.dumps(str(ROOT / 'assets/calc.js'))});"
          f"process.stdout.write(JSON.stringify({json.dumps(ex)}.map(g=>{{const r=window.LK.salary(g);return [g,r.apit,r.epf,r.net]}})))")
    import subprocess
    data = json.loads(subprocess.check_output(["node", "-e", js]))
    ebody = "".join(f'<tr><td class="num">{g:,.0f}</td><td class="num">{a:,.0f}</td><td class="num">{e:,.0f}</td><td class="num">{n:,.0f}</td></tr>' for g, a, e, n in data)
    return ('<div><h2>APIT tax table 2026 (monthly)</h2><p class="lead muted" style="margin:4px 0 0">IRD Table 01 for resident employees, in force since 1 April 2025 and still current for 2026/27.</p></div>'
            '<div class="cols"><div class="card tablewrap"><table class="map-table"><thead><tr><th>Monthly salary (Rs)</th><th>Rate</th><th>Monthly APIT</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>'
            '<div class="card tablewrap"><table class="map-table"><thead><tr><th class="num">Gross</th><th class="num">APIT</th><th class="num">EPF 8%</th><th class="num">Take-home</th></tr></thead>'
            f'<tbody>{ebody}</tbody></table></div></div>')


def ceb_table():
    rows = [("0 – 60 units", "First 30", "5.00", "80"), ("", "31 – 60", "9.00", "210"), ("61 – 180 units", "First 60", "14.00", "–"), ("", "61 – 90", "20.00", "400"),
            ("", "91 – 120", "28.00", "1,000"), ("", "121 – 180", "44.00", "1,500"), ("Above 180 units", "First 180", "32.50", "2,500"), ("", "Above 180", "100.00", "2,500")]
    body = "".join(f'<tr><td>{a}</td><td>{b}</td><td class="num">{c}</td><td class="num">{d}</td></tr>' for a, b, c, d in rows)
    ex = [30, 60, 61, 90, 120, 150, 180, 181, 250]
    js = ("global.window={};" f"require({json.dumps(str(ROOT / 'assets/calc.js'))});"
          f"process.stdout.write(JSON.stringify({json.dumps(ex)}.map(u=>[u,window.LK.cebBill(u,30,false).total,window.LK.cebBill(u,30,true).total])))")
    import subprocess
    data = json.loads(subprocess.check_output(["node", "-e", js]))
    ebody = "".join(f'<tr><td class="num">{u}</td><td class="num">{a:,.2f}</td><td class="num">{b:,.2f}</td></tr>' for u, a, b in data)
    return ('<div><h2>CEB domestic tariff 2026</h2><p class="lead muted" style="margin:4px 0 0">Rates per unit (kWh) for a 30-day month, effective 11 May 2026. One fixed charge applies, from the last block you reach.</p></div>'
            '<div class="cols"><div class="card tablewrap"><table class="map-table"><thead><tr><th>Monthly use</th><th>Block</th><th class="num">Rs / unit</th><th class="num">Fixed (Rs)</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>'
            '<div class="card tablewrap"><table class="map-table"><thead><tr><th class="num">Units</th><th class="num">Bill (Rs)</th><th class="num">With SSCL</th></tr></thead>'
            f'<tbody>{ebody}</tbody></table></div></div>')


def main():
    global CSS
    CSS = CSS + EXTRA_CSS.replace("%", "%%")
    for p in PAGES:
        p["body"] = p["body"].replace("%%GRID%%", tools_grid("", 0, sister=False))
        if "extra" in p:
            p["extra"] = p["extra"].replace("%%APIT_TABLE%%", apit_table() if "APIT" in p["extra"] else "").replace("%%CEB_TABLE%%", ceb_table() if "CEB" in p["extra"] else "")
        out = ROOT / p["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(p), encoding="utf-8")
        print("wrote", out.relative_to(ROOT.parent))
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{BASE}{p['slug']}</loc><lastmod>{UPDATED}</lastmod><priority>{'1.0' if not p['slug'] else '0.8'}</priority></url>\n" for p in PAGES) + "</urlset>\n", encoding="utf-8")
    print("wrote docs/sitemap.xml")


if __name__ == "__main__":
    main()
