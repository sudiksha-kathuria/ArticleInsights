"""Build outputs/dashboard.html: the interactive web dashboard (one self-contained file, no server or internet needed).

Run after index.ipynb, which exports outputs/articles_clean.csv and outputs/summary.json.
"""
import json
import pandas as pd

# Readable names for the topic model and clusters, chosen from their top terms.
# Re-check them if the data or model settings change.
TOPICS = ['Politics & government', 'City news: roads & traffic', 'Festivals & greetings', 'Business & global markets',
          'Health, AI & local (mixed)', 'Finance, IPOs & projects', 'Bengaluru water & blast (mixed)', 'Crime & police',
          'Payments & online security', 'Horoscope & wellbeing']
CLUSTERS = ['Tech & online services', 'Crime & incidents', 'Horoscope & wellness', 'City transport & infrastructure',
            'Business & finance', 'Festivals & devotion', 'Politics', 'Entertainment & weddings']

TEMPLATE = r'''<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ArticleInsights | News analytics dashboard</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%232a78d6'/%3E%3Crect x='7' y='16' width='5' height='9' rx='1.5' fill='white'/%3E%3Crect x='14' y='9' width='5' height='16' rx='1.5' fill='white'/%3E%3Crect x='21' y='13' width='5' height='12' rx='1.5' fill='white'/%3E%3C/svg%3E">
<style>
:root{
  --bg:#f2f5fa;--card:#fff;--ink:#0f172a;--muted:#5b6578;--line:#e4e9f1;--soft:#f6f8fc;
  --brand:#2a78d6;--brand-ink:#1d5fb0;--pos:#17a673;--neu:#9ca6b6;--neg:#e0443f;
  --c-topic:#6b5bd2;--c-cl:#2a78d6;--c-auth:#3d4f82;--c-kw:#d98a00;--c-ent:#17a673;--c-len:#2a78d6;
  --shadow:0 1px 2px rgba(15,23,42,.05),0 8px 24px rgba(15,23,42,.06);
  --hero:linear-gradient(120deg,#0e1a38 0%,#1b3a7a 55%,#2a78d6 100%);
}
[data-theme=dark]{
  --bg:#0a1120;--card:#121b2e;--ink:#e8edf7;--muted:#95a2ba;--line:#22304a;--soft:#0f1829;
  --brand:#5b9bf0;--brand-ink:#8ab8f6;--pos:#2ec28b;--neu:#7f8ba0;--neg:#f2625d;
  --c-topic:#9486f0;--c-cl:#5b9bf0;--c-auth:#8ea2d8;--c-kw:#f0a928;--c-ent:#2ec28b;--c-len:#5b9bf0;
  --shadow:0 1px 2px rgba(0,0,0,.3),0 8px 24px rgba(0,0,0,.35);
  --hero:linear-gradient(120deg,#060d1c 0%,#12285a 55%,#1f5aa8 100%);
}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:128px}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased}
button{font:inherit;color:inherit;cursor:pointer}
h1,h2,h3,p{margin:0}
.wrap{max-width:1320px;margin:0 auto;padding:0 24px}

/* top bar */
.nav{position:sticky;top:0;z-index:30;background:color-mix(in srgb,var(--card) 88%,transparent);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.nav .wrap{display:flex;align-items:center;gap:20px;height:58px}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:16px;letter-spacing:-.01em}
.logo{width:30px;height:30px;border-radius:9px;background:var(--brand);display:grid;place-items:center}
.logo svg{width:18px;height:18px}
.links{display:flex;gap:2px;margin-left:12px;overflow:auto}
.links a{padding:7px 12px;border-radius:8px;color:var(--muted);text-decoration:none;font-weight:600;font-size:13px;white-space:nowrap}
.links a:hover{background:var(--soft);color:var(--ink)}
.links a.act{background:color-mix(in srgb,var(--brand) 12%,transparent);color:var(--brand-ink)}
.spacer{flex:1}
.btn{border:1px solid var(--line);background:var(--card);border-radius:10px;padding:7px 12px;font-weight:600;font-size:13px;display:inline-flex;align-items:center;gap:7px}
.btn:hover{border-color:var(--brand);color:var(--brand-ink)}
.btn.primary{background:var(--brand);border-color:var(--brand);color:#fff}
.btn.primary:hover{filter:brightness(1.08);color:#fff}

/* hero */
.hero{background:var(--hero);color:#fff;position:relative;overflow:hidden}
.hero:before{content:"";position:absolute;inset:0;background:radial-gradient(600px 240px at 85% 0,rgba(255,255,255,.16),transparent 70%),radial-gradient(500px 300px at 0 100%,rgba(120,170,255,.2),transparent 70%)}
.hero .wrap{position:relative;padding-top:44px;padding-bottom:84px}
.eyebrow{font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;opacity:.75}
.hero h1{font-size:38px;line-height:1.12;letter-spacing:-.025em;margin:8px 0 10px;font-weight:800;max-width:760px}
.hero p{max-width:680px;opacity:.85;font-size:15px}
.hero-stats{display:flex;gap:28px;margin-top:22px;flex-wrap:wrap}
.hero-stats b{display:block;font-size:22px;letter-spacing:-.01em}
.hero-stats span{font-size:12px;opacity:.7}

/* filter bar */
.filters{position:sticky;top:58px;z-index:25;margin-top:-52px}
.fbar{background:var(--card);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);padding:14px 16px}
.frow{display:flex;gap:12px;align-items:flex-end;flex-wrap:wrap}
.fld{display:flex;flex-direction:column;gap:4px;min-width:140px;flex:1}
.fld.grow{flex:2;min-width:220px}
.fld label{font-size:10.5px;font-weight:700;letter-spacing:.08em;color:var(--muted);text-transform:uppercase}
.fld select,.fld input{width:100%;padding:9px 11px;border:1px solid var(--line);border-radius:10px;background:var(--soft);color:var(--ink);font:inherit;outline:none}
.fld select:focus,.fld input:focus{border-color:var(--brand);box-shadow:0 0 0 3px color-mix(in srgb,var(--brand) 18%,transparent)}
.fstat{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:12px;padding-top:12px;border-top:1px dashed var(--line);min-height:44px}
.fcount{font-weight:700}
.fcount span{color:var(--muted);font-weight:500}
.chips{display:flex;gap:6px;flex-wrap:wrap;flex:1}
.chip{display:inline-flex;align-items:center;gap:6px;background:color-mix(in srgb,var(--brand) 11%,transparent);color:var(--brand-ink);border:0;border-radius:999px;padding:4px 6px 4px 11px;font-weight:600;font-size:12px}
.chip b{width:18px;height:18px;border-radius:50%;display:grid;place-items:center;background:color-mix(in srgb,var(--brand) 20%,transparent);font-size:12px;line-height:1}
.chip:hover b{background:var(--brand);color:#fff}
.hint{color:var(--muted);font-size:12px}

/* layout */
main{padding:22px 0 60px}
section{margin-top:34px}
.sh{display:flex;align-items:baseline;gap:12px;margin-bottom:14px}
.sh h2{font-size:20px;letter-spacing:-.015em}
.sh p{color:var(--muted)}
.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:16px}
.c3{grid-column:span 3}.c4{grid-column:span 4}.c5{grid-column:span 5}.c6{grid-column:span 6}.c7{grid-column:span 7}.c8{grid-column:span 8}.c12{grid-column:span 12}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);padding:18px 18px 16px;min-width:0}
.ch{display:flex;justify-content:space-between;align-items:flex-start;gap:10px;margin-bottom:12px}
.ch h3{font-size:14.5px;letter-spacing:-.005em}
.ch small{display:block;color:var(--muted);font-size:12px;margin-top:2px}
.legend{display:flex;gap:12px;flex-wrap:wrap;font-size:12px;color:var(--muted)}
.legend i{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.empty{color:var(--muted);padding:24px 0;text-align:center}

/* KPI cards */
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:6px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);padding:16px 18px;position:relative;overflow:hidden}
.kpi:before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--k,var(--brand))}
.kpi .l{font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.kpi .v{font-size:32px;font-weight:800;letter-spacing:-.03em;margin:4px 0 2px;color:var(--ink);font-variant-numeric:tabular-nums}
.kpi .s{font-size:12px;color:var(--muted);min-height:17px}
.up{color:var(--pos);font-weight:700}.down{color:var(--neg);font-weight:700}

/* insights */
.insights{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:16px}
.ins{background:linear-gradient(135deg,color-mix(in srgb,var(--brand) 9%,var(--card)),var(--card));border:1px solid var(--line);border-radius:14px;padding:13px 15px;font-size:13px}
.ins b{display:block;font-size:10.5px;letter-spacing:.09em;text-transform:uppercase;color:var(--brand-ink);margin-bottom:4px}

/* horizontal bars */
.bars{display:flex;flex-direction:column;gap:3px}
.bar{display:grid;grid-template-columns:minmax(90px,38%) 1fr 44px;gap:10px;align-items:center;border:0;background:transparent;text-align:left;padding:4px 6px;border-radius:8px;width:100%}
.bar:hover{background:var(--soft)}
.bar.on{background:color-mix(in srgb,var(--brand) 10%,transparent);box-shadow:inset 0 0 0 1.5px var(--brand)}
.bar.off{opacity:.42}
.bl{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:12.5px}
.bt{height:14px;background:var(--soft);border-radius:7px;overflow:hidden;display:block}
.bt i{display:block;height:100%;border-radius:7px;transform-origin:left;transition:width .45s cubic-bezier(.3,.8,.3,1)}
.bv{text-align:right;font-weight:700;font-variant-numeric:tabular-nums;font-size:12.5px}
.dv .dt{position:relative;height:14px;background:var(--soft);border-radius:7px;display:block}
.dv .dt .mid{position:absolute;left:50%;top:-2px;bottom:-2px;width:1px;background:var(--muted);opacity:.6}
.dv .dt .b{position:absolute;top:0;bottom:0;border-radius:4px;transition:width .45s}

/* donut */
.donut{display:flex;align-items:center;gap:18px;flex-wrap:wrap;justify-content:center}
.donut svg{width:168px;height:168px;flex:none}
.donut .seg{cursor:pointer;transition:opacity .2s,stroke-width .2s}
.donut .seg:hover{stroke-width:30}
.donut .seg.off{opacity:.35}
.dl{display:flex;flex-direction:column;gap:6px;min-width:190px;flex:1}
.dl span{white-space:nowrap}
.dl button{display:grid;grid-template-columns:12px 1fr auto;gap:8px;align-items:center;border:0;background:transparent;padding:6px 8px;border-radius:8px;text-align:left}
.dl button:hover{background:var(--soft)}
.dl button.on{box-shadow:inset 0 0 0 1.5px var(--brand);background:color-mix(in srgb,var(--brand) 10%,transparent)}
.dl button.off{opacity:.45}
.dl i{width:12px;height:12px;border-radius:4px}
.dl b{font-variant-numeric:tabular-nums}
.dl small{color:var(--muted);margin-left:6px;font-weight:500}

/* timeline */
.scroll{overflow-x:auto}
.tl{display:flex;gap:4px;align-items:flex-end;height:210px;min-width:560px;padding-top:14px}
.tcol{flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:stretch;border:0;background:transparent;padding:0 1px;border-radius:6px;position:relative;min-width:0}
.tcol:hover{background:var(--soft)}
.tcol.on{background:color-mix(in srgb,var(--brand) 12%,transparent);box-shadow:inset 0 0 0 1.5px var(--brand)}
.tcol.off{opacity:.45}
.tcol .n{font-size:10px;text-align:center;color:var(--muted);font-variant-numeric:tabular-nums;height:14px}
.stk{display:flex;flex-direction:column;border-radius:5px 5px 2px 2px;overflow:hidden;gap:1px;transition:height .45s cubic-bezier(.3,.8,.3,1);min-height:0}
.stk i{display:block;min-height:0}
.tll{display:flex;gap:4px;min-width:560px}
.tll span{flex:1;text-align:center;font-size:10px;color:var(--muted);line-height:1.2;min-width:0}
.tll em{display:block;font-style:normal;font-weight:700;color:var(--ink)}

/* heatmap */
.heat{display:grid;gap:3px;font-size:11px}
.heat .hh{color:var(--muted);font-size:10.5px;text-align:center;line-height:1.15;display:flex;align-items:flex-end;justify-content:center;padding:0 2px 4px}
.heat .rl{display:flex;align-items:center;color:var(--ink);font-size:11.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.heat button{border:0;border-radius:7px;height:30px;font-weight:700;font-size:11.5px;color:var(--ink);font-variant-numeric:tabular-nums}
.heat button:hover{outline:2px solid var(--brand)}
.heat button.on{outline:2px solid var(--brand);outline-offset:1px}
.heat button.z{background:var(--soft);color:transparent}

/* histogram */
.hist{display:flex;gap:4px;align-items:flex-end;height:170px;position:relative;padding-top:18px}
.hist .hc{flex:1;display:flex;flex-direction:column;justify-content:flex-end;height:100%;min-width:0}
.hist .hc i{display:block;border-radius:5px 5px 2px 2px;background:var(--c-len);transition:height .45s}
.hist .hc:hover i{filter:brightness(1.15)}
.hist .hc span{font-size:10px;color:var(--muted);text-align:center;height:14px}
.hist .med{position:absolute;top:0;bottom:16px;border-left:2px dashed var(--c-kw);pointer-events:none}
.hist .med b{position:absolute;top:-2px;left:5px;font-size:11px;color:var(--c-kw);white-space:nowrap}
.hlab{display:flex;gap:4px}
.hlab span{flex:1;text-align:center;font-size:10px;color:var(--muted)}

/* model quality */
.mg{display:grid;gap:12px}
.mrow .mt{font-size:12px;font-weight:700;margin-bottom:4px}
.mrow .mb{display:grid;grid-template-columns:120px 1fr 48px;gap:8px;align-items:center;font-size:12px;margin:3px 0}
.mrow .mb .bt{height:12px}
.note{background:var(--soft);border-radius:10px;padding:10px 12px;color:var(--muted);font-size:12.5px;margin-top:12px}
.meter{display:grid;grid-template-columns:1fr auto;gap:2px 10px;margin:10px 0}
.meter .bt{grid-column:1/3}
.meter span{font-size:12.5px}.meter b{font-variant-numeric:tabular-nums}

/* tables, pills, chips */
.tw{overflow:auto;border:1px solid var(--line);border-radius:12px}
table{width:100%;border-collapse:collapse;font-size:13px}
th{position:sticky;top:0;background:var(--soft);text-align:left;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);padding:0;white-space:nowrap}
th button{border:0;background:transparent;padding:10px 12px;font:inherit;text-transform:inherit;letter-spacing:inherit;color:inherit;font-weight:700;width:100%;text-align:left}
th button:hover{color:var(--ink)}
td{padding:9px 12px;border-top:1px solid var(--line);vertical-align:middle}
tbody tr{cursor:pointer}
tbody tr:hover{background:var(--soft)}
td.t{max-width:520px;font-weight:600}
td.num{font-variant-numeric:tabular-nums;text-align:right}
.pill{display:inline-flex;align-items:center;gap:5px;padding:2px 9px;border-radius:999px;font-size:11.5px;font-weight:700;white-space:nowrap}
.pill.p0{background:color-mix(in srgb,var(--pos) 15%,transparent);color:var(--pos)}
.pill.p1{background:color-mix(in srgb,var(--neu) 20%,transparent);color:var(--muted)}
.pill.p2{background:color-mix(in srgb,var(--neg) 15%,transparent);color:var(--neg)}
.pager{display:flex;align-items:center;gap:10px;justify-content:flex-end;margin-top:12px;color:var(--muted);font-size:12.5px}
.pager button{border:1px solid var(--line);background:var(--card);border-radius:8px;padding:5px 11px;font-weight:600}
.pager button:disabled{opacity:.4;cursor:default}
.tag{display:inline-block;border:0;background:var(--soft);border:1px solid var(--line);border-radius:999px;padding:3px 10px;margin:0 6px 6px 0;font-size:12px}
button.tag:hover{border-color:var(--brand);color:var(--brand-ink)}
.dq{display:grid;gap:3px}
.caveats{margin:12px 0 0;padding-left:18px;color:var(--muted);font-size:12.5px}
.caveats li{margin:4px 0}

/* modal + tooltip */
.ov{position:fixed;inset:0;background:rgba(6,12,26,.55);backdrop-filter:blur(3px);z-index:60;display:none;align-items:center;justify-content:center;padding:20px}
.ov.show{display:flex}
.modal{background:var(--card);border-radius:18px;max-width:720px;width:100%;max-height:88vh;overflow:auto;padding:24px;box-shadow:0 30px 80px rgba(0,0,0,.4)}
.modal h3{font-size:19px;line-height:1.3;margin:6px 0 12px;letter-spacing:-.01em}
.mgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:14px 0}
.mgrid div{background:var(--soft);border-radius:10px;padding:9px 11px}
.mgrid small{display:block;color:var(--muted);font-size:10.5px;letter-spacing:.07em;text-transform:uppercase}
.mgrid b{font-size:15px}
.x{float:right;border:0;background:var(--soft);width:32px;height:32px;border-radius:50%;font-size:18px}
#tip{position:fixed;z-index:80;pointer-events:none;background:#0f172a;color:#fff;padding:8px 11px;border-radius:9px;font-size:12px;line-height:1.4;max-width:300px;opacity:0;transform:translateY(4px);transition:opacity .12s,transform .12s;box-shadow:0 8px 24px rgba(0,0,0,.35)}
#tip.show{opacity:1;transform:none}
#tip b{display:block;font-size:12.5px}
footer{border-top:1px solid var(--line);padding:26px 0 40px;color:var(--muted);font-size:12.5px;background:var(--card)}
footer .wrap{display:grid;grid-template-columns:2fr 1fr;gap:30px}
footer h4{margin:0 0 6px;color:var(--ink);font-size:13px}
:focus-visible{outline:2px solid var(--brand);outline-offset:2px}

@media(max-width:1100px){.kpis,.insights{grid-template-columns:repeat(2,1fr)}.c3,.c4,.c5,.c6,.c7,.c8{grid-column:span 12}}
@media(max-width:640px){.hero h1{font-size:28px}.kpis,.insights,.mgrid{grid-template-columns:1fr 1fr}.links{display:none}footer .wrap{grid-template-columns:1fr}.wrap{padding:0 14px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
</style>
</head>
<body>

<header class="nav">
  <div class="wrap">
    <div class="brand"><span class="logo"><svg viewBox="0 0 24 24" fill="#fff"><rect x="3" y="12" width="5" height="9" rx="1.5"/><rect x="10" y="4" width="5" height="17" rx="1.5"/><rect x="17" y="9" width="4" height="12" rx="1.5"/></svg></span>ArticleInsights</div>
    <nav class="links" id="links">
      <a href="#overview" class="act">Overview</a><a href="#content">Content</a><a href="#people">Authors &amp; terms</a><a href="#quality">Quality</a><a href="#articles">Articles</a>
    </nav>
    <div class="spacer"></div>
    <button class="btn" id="theme" aria-label="Switch light and dark theme">◐ Theme</button>
    <button class="btn primary" id="export">↓ Export CSV</button>
  </div>
</header>

<div class="hero" id="overview">
  <div class="wrap">
    <div class="eyebrow">News analytics</div>
    <h1>What is being published, by whom, and how does it read?</h1>
    <p>An interactive view of <span id="hN"></span> cleaned Times Network articles. Click any bar, slice, month or cell to filter everything else on the page.</p>
    <div class="hero-stats" id="heroStats"></div>
  </div>
</div>

<div class="filters"><div class="wrap">
  <div class="fbar">
    <div class="frow">
      <div class="fld grow"><label for="fq">Search</label><input id="fq" type="search" placeholder="Title, author, keyword or place…" autocomplete="off"></div>
      <div class="fld"><label for="ft">Topic</label><select id="ft"></select></div>
      <div class="fld"><label for="fs">Sentiment</label><select id="fs"></select></div>
      <div class="fld"><label for="fy">Author type</label><select id="fy"></select></div>
      <button class="btn" id="reset">Reset all</button>
    </div>
    <div class="fstat">
      <div class="fcount" id="fcount"></div>
      <div class="chips" id="chips"></div>
    </div>
  </div>
</div></div>

<main class="wrap">
  <div class="kpis" id="kpis"></div>
  <div class="insights" id="insights"></div>

  <section>
    <div class="grid">
      <div class="card c4">
        <div class="ch"><div><h3>Sentiment</h3><small>Tone of wording (VADER). Click a slice to filter.</small></div></div>
        <div class="donut" id="donut"></div>
      </div>
      <div class="card c8">
        <div class="ch"><div><h3>Articles by month</h3><small>Coverage is uneven: the sample peaks in early 2024, so this is not publishing volume.</small></div>
          <div class="legend"><span><i style="background:var(--pos)"></i>Positive</span><span><i style="background:var(--neu)"></i>Neutral</span><span><i style="background:var(--neg)"></i>Negative</span></div></div>
        <div class="scroll"><div class="tl" id="tl"></div><div class="tll" id="tll"></div></div>
        <div class="hint" style="margin-top:8px">Click a month to filter. Shift-click to select a range.</div>
      </div>
    </div>
  </section>

  <section id="content">
    <div class="sh"><h2>Content</h2><p>What the articles are about</p></div>
    <div class="grid">
      <div class="card c6"><div class="ch"><div><h3>Articles by topic</h3><small>Topics found by LDA; names are descriptive labels.</small></div></div><div class="bars" id="topics"></div></div>
      <div class="card c6"><div class="ch"><div><h3>Average sentiment by topic</h3><small>-1 is very negative, +1 very positive.</small></div></div><div class="bars" id="topicSent"></div></div>
      <div class="card c6"><div class="ch"><div><h3>Articles by cluster</h3><small>Groups found from sentence embeddings (KMeans).</small></div></div><div class="bars" id="clusters"></div></div>
      <div class="card c6"><div class="ch"><div><h3>Topic × cluster overlap</h3><small>Darker means more articles. Click a cell to filter both.</small></div></div><div class="heat" id="heat"></div></div>
    </div>
  </section>

  <section id="people">
    <div class="sh"><h2>Authors &amp; terms</h2><p>Who writes, and what they mention</p></div>
    <div class="grid">
      <div class="card c4"><div class="ch"><div><h3>Top authors</h3><small>First byline only.</small></div></div><div class="bars" id="authors"></div></div>
      <div class="card c4"><div class="ch"><div><h3>Top keywords</h3><small>Human-assigned tags.</small></div></div><div class="bars" id="keywords"></div></div>
      <div class="card c4"><div class="ch"><div><h3>Top people, places, organisations</h3><small>Approximate labels (spaCy small model).</small></div></div><div class="bars" id="entities"></div></div>
      <div class="card c6"><div class="ch"><div><h3>Article length</h3><small>Words per article</small></div></div><div class="hist" id="hist"></div><div class="hlab" id="hlab"></div></div>
      <div class="card c6"><div class="ch"><div><h3>Author type</h3><small>Desk or brand bylines vs named individuals.</small></div></div><div class="bars" id="types"></div></div>
    </div>
  </section>

  <section id="quality">
    <div class="sh"><h2>Quality</h2><p>How far to trust the methods and the data</p></div>
    <div class="grid">
      <div class="card c6">
        <div class="ch"><div><h3>NLP methods vs human labels</h3><small>For the articles currently shown.</small></div>
          <div class="legend"><span><i style="background:var(--c-topic)"></i>TextRank</span><span><i style="background:var(--c-kw)"></i>First 2 sentences</span></div></div>
        <div class="mg" id="rouge"></div>
        <div id="meters"></div>
        <div class="note" id="modelNote"></div>
      </div>
      <div class="card c6">
        <div class="ch"><div><h3>Data cleaning</h3><small>Rows removed from the full scrape (not affected by filters).</small></div></div>
        <div class="bars" id="status"></div>
        <ul class="caveats">
          <li>Most articles fall between Dec 2023 and Mar 2024, so volume over time reflects the sample.</li>
          <li>Only the first byline is stored, so co-authors are not counted.</li>
          <li>Sentiment measures the tone of the wording, not editorial stance.</li>
          <li>Topic and cluster names are hand-written labels for the model output; two topics are marked "mixed".</li>
          <li>The sample is the first 2,000 of about 20,000 source URLs.</li>
        </ul>
      </div>
    </div>
  </section>

  <section id="articles">
    <div class="sh"><h2>Articles</h2><p>Click a row for details</p></div>
    <div class="card">
      <div class="tw"><table><thead><tr id="thead"></tr></thead><tbody id="tbody"></tbody></table></div>
      <div class="pager"><span id="pinfo"></span><button id="prev">← Prev</button><button id="next">Next →</button></div>
    </div>
  </section>
</main>

<footer><div class="wrap">
  <div><h4>About this dashboard</h4>Built from the cleaned article export of the analysis. Cleaning removes empty, duplicate and stub articles, strips embedded HTML, and normalises keywords. Sentiment uses VADER averaged over sentences; topics use LDA; clusters use MiniLM embeddings with KMeans; summaries use TextRank compared with a first-two-sentences baseline.</div>
  <div><h4>Tips</h4>Clicking selects; click again to clear. Selections in different charts combine. Use <b>Export CSV</b> to download exactly what is shown.</div>
</div></footer>

<div class="ov" id="ov"><div class="modal" id="modal" role="dialog" aria-modal="true"></div></div>
<div id="tip"></div>

<script>
const D=/*__DATA__*/null;
(()=>{
'use strict';
const $=(s,r=document)=>r.querySelector(s);
const R=D.rows, NM=D.months.length;
const nf=new Intl.NumberFormat('en-US');
const f0=n=>nf.format(Math.round(n));
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const SENT=['Positive','Neutral','Negative'], SCOL=['var(--pos)','var(--neu)','var(--neg)'], SICON=['▲','●','▼'];
const MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const monthLabel=i=>{const[y,m]=D.months[i].split('-');return MON[+m-1]+' '+y.slice(2)};
const signed=v=>(v>=0?'+':'')+v.toFixed(2);
const mean=a=>{const x=a.filter(v=>v!=null);return x.length?x.reduce((s,v)=>s+v,0)/x.length:null};
const median=a=>{if(!a.length)return null;const s=[...a].sort((x,y)=>x-y),m=s.length>>1;return s.length%2?s[m]:(s[m-1]+s[m])/2};
const fdate=d=>{const[y,m,dd]=d.split('-');return +dd+' '+MON[+m-1]+' '+y};

R.forEach((r,i)=>{r.i=i;r._s=(r.t+' '+D.authors[r.a]+' '+r.k.map(k=>D.kw[k]).join(' ')+' '+r.e.map(e=>D.ent[e]).join(' ')).toLowerCase()});

/* ---------- state ---------- */
const S={months:new Set(),topics:new Set(),cl:new Set(),sent:new Set(),types:new Set(),auth:new Set(),kw:new Set(),ent:new Set(),q:''};
const NONE=new Set();
function pass(r,skip){
  skip=skip||NONE;
  if(!skip.has('months')&&S.months.size&&!S.months.has(r.m))return false;
  if(!skip.has('topics')&&S.topics.size&&!S.topics.has(r.tp))return false;
  if(!skip.has('cl')&&S.cl.size&&!S.cl.has(r.cl))return false;
  if(!skip.has('sent')&&S.sent.size&&!S.sent.has(r.sl))return false;
  if(!skip.has('types')&&S.types.size&&!S.types.has(r.ty))return false;
  if(!skip.has('auth')&&S.auth.size&&!S.auth.has(r.a))return false;
  if(!skip.has('kw')&&S.kw.size)for(const k of S.kw)if(!r.k.includes(k))return false;
  if(!skip.has('ent')&&S.ent.size)for(const e of S.ent)if(!r.e.includes(e))return false;
  if(!skip.has('q')&&S.q&&!r._s.includes(S.q))return false;
  return true;
}
const rowsFor=(...skip)=>{const k=new Set(skip);return R.filter(r=>pass(r,k))};
let lastMonth=null;
function toggle(set,id,shift){
  const s=S[set];
  if(set==='months'&&shift&&lastMonth!=null){const a=Math.min(lastMonth,id),b=Math.max(lastMonth,id);for(let i=a;i<=b;i++)s.add(i)}
  else if(s.has(id))s.delete(id);else s.add(id);
  if(set==='months')lastMonth=id;
  update();
}
const activeCount=()=>Object.entries(S).reduce((n,[k,v])=>n+(k==='q'?(v?1:0):v.size),0);

/* ---------- tooltip ---------- */
const tip=$('#tip');
document.addEventListener('mousemove',e=>{
  const t=e.target.closest('[data-tip]');
  if(!t){tip.classList.remove('show');return}
  tip.innerHTML=t.dataset.tip;tip.classList.add('show');
  const w=tip.offsetWidth,h=tip.offsetHeight;
  let x=e.clientX+14,y=e.clientY+16;
  if(x+w>innerWidth-8)x=e.clientX-w-14;
  if(y+h>innerHeight-8)y=e.clientY-h-14;
  tip.style.left=x+'px';tip.style.top=y+'px';
});
document.addEventListener('mouseleave',()=>tip.classList.remove('show'));
document.addEventListener('click',e=>{
  const b=e.target.closest('[data-set]');
  if(b&&!b.closest('#modal'))toggle(b.dataset.set,Number(b.dataset.id),e.shiftKey);
});

/* ---------- builders ---------- */
function bars(id,items,o){
  const el=$('#'+id),sel=S[o.set],any=sel.size>0;
  if(!items.length||items.every(i=>!i.v&&!o.signed)){el.innerHTML='<p class="empty">No articles match the current filters.</p>';return}
  const mx=Math.max(1e-9,...items.map(i=>Math.abs(i.v)));
  el.innerHTML=items.map(i=>{
    const cls=(sel.has(i.id)?' on':'')+(any&&!sel.has(i.id)?' off':'');
    const head=`<button class="bar${o.signed?' dv':''}${cls}" aria-pressed="${sel.has(i.id)}" data-set="${o.set}" data-id="${i.id}" data-tip="${esc(i.tip)}"><span class="bl">${esc(i.l)}</span>`;
    if(o.signed){
      const w=Math.abs(i.v)/Math.max(mx,.05)*50;
      return head+`<span class="dt"><i class="mid"></i><i class="b" style="${i.v>=0?'left:50%':'right:50%'};width:${w}%;background:${i.v>=0?'var(--pos)':'var(--neg)'}"></i></span><span class="bv">${signed(i.v)}</span></button>`;
    }
    return head+`<span class="bt"><i style="width:${i.v/mx*100}%;background:${i.color||o.color}"></i></span><span class="bv">${f0(i.v)}</span></button>`;
  }).join('');
}
function topN(rows,ids,n,sel){
  const c=new Map();
  rows.forEach(r=>ids(r).forEach(i=>c.set(i,(c.get(i)||0)+1)));
  const top=[...c.entries()].sort((a,b)=>b[1]-a[1]||a[0]-b[0]).slice(0,n);
  sel.forEach(id=>{if(!top.some(t=>t[0]===id))top.push([id,c.get(id)||0])});
  return top;
}
function countBy(rows,key,n){const c=new Array(n).fill(0);rows.forEach(r=>c[r[key]]++);return c}

/* ---------- renderers ---------- */
const prev={};
function setKpi(id,val,fmt){
  const el=document.getElementById(id);
  if(val==null||isNaN(val)){el.textContent='–';prev[id]=null;return}
  const from=prev[id]==null?0:prev[id];prev[id]=val;
  const token=el._anim=(el._anim||0)+1;   // a newer update cancels an older count-up
  if(from===val||matchMedia('(prefers-reduced-motion:reduce)').matches){el.textContent=fmt(val);return}
  setTimeout(()=>{if(el._anim===token)el.textContent=fmt(val)},520);   // final value even if frames are throttled
  const t0=performance.now();
  (function step(t){if(el._anim!==token)return;const p=Math.min(1,(t-t0)/450),e=1-Math.pow(1-p,3);el.textContent=fmt(p>=1?val:from+(val-from)*e);if(p<1)requestAnimationFrame(step)})(t0);
}
const sentShare=(rows,k)=>rows.length?rows.filter(r=>r.sl===k).length/rows.length:null;
const ALL={n:R.length,pos:sentShare(R,0),neg:sentShare(R,2),ke:mean(R.map(r=>r.ke)),tr:mean(R.map(r=>r.r[0])),ld:mean(R.map(r=>r.r[3])),
  med:median(R.map(r=>r.w)),auth:new Set(R.map(r=>r.a)).size,kw:new Set(R.flatMap(r=>r.k)).size};
function delta(v,base,unit,good){
  if(v==null||base==null||!activeCount())return '<span>vs all: no filter</span>';
  const d=(v-base)*(unit==='pts'?100:1);
  if(Math.abs(d)<(unit==='pts'?.05:.0005))return '<span>same as all articles</span>';
  const cls=good===0?'':((d>0)===(good>0)?'up':'down');
  return `<span class="${cls}">${d>0?'▲':'▼'} ${Math.abs(d).toFixed(unit==='pts'?1:2)}${unit==='pts'?' pts':''}</span> vs all`;
}
function renderKPIs(rows){
  const cards=[
    ['k1','Articles','var(--brand)'],['k2','Bylines','var(--c-topic)'],['k3','Unique keywords','var(--c-kw)'],['k4','Median length','var(--c-len)'],
    ['k5','Positive','var(--pos)'],['k6','Negative','var(--neg)'],['k7','Keyword match','var(--c-topic)'],['k8','Summary score','var(--c-kw)']];
  if(!$('#k1'))$('#kpis').innerHTML=cards.map(c=>`<div class="kpi" style="--k:${c[2]}"><div class="l">${c[1]}</div><div class="v" id="${c[0]}">–</div><div class="s" id="${c[0]}s"></div></div>`).join('');
  const n=rows.length, pos=sentShare(rows,0), neg=sentShare(rows,2), ke=mean(rows.map(r=>r.ke)), tr=mean(rows.map(r=>r.r[0])), ld=mean(rows.map(r=>r.r[3]));
  const set=(i,h)=>$('#k'+i+'s').innerHTML=h;
  setKpi('k1',n,f0);set(1,`${(n/ALL.n*100).toFixed(n===ALL.n?0:1)}% of all articles`);
  setKpi('k2',n?new Set(rows.map(r=>r.a)).size:null,f0);set(2,'first byline only');
  setKpi('k3',n?new Set(rows.flatMap(r=>r.k)).size:null,f0);set(3,'unique, human-assigned');
  setKpi('k4',median(rows.map(r=>r.w)),f0);set(4,'words per article, '+(n?'mean '+f0(mean(rows.map(r=>r.w))):'–'));
  setKpi('k5',pos==null?null:pos*100,v=>v.toFixed(0)+'%');set(5,delta(pos,ALL.pos,'pts',1));
  setKpi('k6',neg==null?null:neg*100,v=>v.toFixed(0)+'%');set(6,delta(neg,ALL.neg,'pts',-1));
  setKpi('k7',ke==null?null:ke*100,v=>v.toFixed(1)+'%');set(7,'KeyBERT exact vs human tags');
  setKpi('k8',tr,v=>v.toFixed(2));set(8,ld==null?'':'ROUGE-1; first-2 baseline '+ld.toFixed(2));
}
function renderInsights(rows){
  const el=$('#insights');
  if(!rows.length){el.innerHTML='<div class="ins" style="grid-column:1/-1"><b>No match</b>No articles match these filters. Remove a filter chip or reset all.</div>';return}
  const tc=countBy(rows,'tp',D.topics.length), top=tc.indexOf(Math.max(...tc));
  const ta=D.topics.map((_,i)=>{const x=rows.filter(r=>r.tp===i);return x.length>=5?[i,mean(x.map(r=>r.s))]:null}).filter(Boolean);
  const up=ta.sort((a,b)=>b[1]-a[1]);
  const ac=topN(rows,r=>[r.a],1,NONE)[0], span=[...new Set(rows.map(r=>r.m))].sort((a,b)=>a-b);
  const pos=sentShare(rows,0), tot=rows.length;
  const cards=[
    ['Leading topic',`<b style="all:unset;font-weight:700">${esc(D.topics[top])}</b> with ${f0(tc[top])} articles (${(tc[top]/tot*100).toFixed(0)}%).`],
    ['Tone',up.length>1?`Most positive: <b style="all:unset;font-weight:700">${esc(D.topics[up[0][0]])}</b> (${signed(up[0][1])}). Most negative: <b style="all:unset;font-weight:700">${esc(D.topics[up.at(-1)[0]])}</b> (${signed(up.at(-1)[1])}).`:`${(pos*100).toFixed(0)}% of these articles read positive.`],
    ['Top author',`<b style="all:unset;font-weight:700">${esc(D.authors[ac[0]])}</b> wrote ${f0(ac[1])} of these (${(ac[1]/tot*100).toFixed(0)}%).`],
    ['Time span',span.length?`${monthLabel(span[0])} to ${monthLabel(span.at(-1))} across ${span.length} month${span.length>1?'s':''}.`:'–']];
  el.innerHTML=cards.map(c=>`<div class="ins"><b>${c[0]}</b>${c[1]}</div>`).join('');
}
function renderDonut(){
  const rows=rowsFor('sent'),c=countBy(rows,'sl',3),tot=rows.length||1,C=2*Math.PI*70,any=S.sent.size>0;
  let acc=0;
  const segs=c.map((n,i)=>{const len=n/tot*C,s=`<circle class="seg${any&&!S.sent.has(i)?' off':''}" data-set="sent" data-id="${i}" data-tip="<b>${SENT[i]}</b>${f0(n)} articles (${(n/tot*100).toFixed(1)}%)" cx="100" cy="100" r="70" fill="none" stroke="${SCOL[i]}" stroke-width="26" stroke-dasharray="${Math.max(0,len-1.5)} ${C-Math.max(0,len-1.5)}" stroke-dashoffset="${-acc}" transform="rotate(-90 100 100)"/>`;acc+=len;return s}).join('');
  $('#donut').innerHTML=`<svg viewBox="0 0 200 200" role="img" aria-label="Sentiment split"><circle cx="100" cy="100" r="70" fill="none" stroke="var(--soft)" stroke-width="26"/>${segs}<text x="100" y="98" text-anchor="middle" style="font-size:28px;font-weight:800;fill:var(--ink)">${f0(rows.length)}</text><text x="100" y="118" text-anchor="middle" style="font-size:11px;fill:var(--muted)">articles</text></svg>
  <div class="dl">${c.map((n,i)=>`<button class="${S.sent.has(i)?'on':''}${any&&!S.sent.has(i)?' off':''}" aria-pressed="${S.sent.has(i)}" data-set="sent" data-id="${i}"><i style="background:${SCOL[i]}"></i><span>${SICON[i]} ${SENT[i]}</span><b>${f0(n)}<small>${(n/tot*100).toFixed(0)}%</small></b></button>`).join('')}</div>`;
}
function renderTimeline(){
  const rows=rowsFor('months'),by=Array.from({length:NM},()=>[0,0,0]);
  rows.forEach(r=>by[r.m][r.sl]++);
  const tot=by.map(a=>a[0]+a[1]+a[2]),mx=Math.max(1,...tot),any=S.months.size>0;
  $('#tl').innerHTML=by.map((a,i)=>{
    const h=tot[i]/mx*100,cls=(S.months.has(i)?' on':'')+(any&&!S.months.has(i)?' off':'');
    const tipHtml=`<b>${monthLabel(i)}</b>${f0(tot[i])} articles<br>▲ ${a[0]} positive · ● ${a[1]} neutral · ▼ ${a[2]} negative`;
    return `<button class="tcol${cls}" aria-pressed="${S.months.has(i)}" data-set="months" data-id="${i}" data-tip="${esc(tipHtml)}"><span class="n">${tot[i]||''}</span><span class="stk" style="height:calc(${h}% - 14px)">${a.map((n,k)=>`<i style="flex:${n};background:${SCOL[k]}"></i>`).join('')}</span></button>`}).join('');
  $('#tll').innerHTML=D.months.map((m,i)=>{const[y,mo]=m.split('-');return `<span>${MON[+mo-1]}${(+mo===1||i===0)?`<em>${y}</em>`:'<em>&nbsp;</em>'}</span>`}).join('');
}
function renderContent(){
  let rows=rowsFor('topics'),c=countBy(rows,'tp',D.topics.length),all=R.length;
  bars('topics',D.topics.map((n,i)=>({id:i,l:n,v:c[i],tip:`<b>${esc(n)}</b>${f0(c[i])} articles<br><span style="opacity:.7">${esc(D.topicTerms[i])}</span>`})),{set:'topics',color:'var(--c-topic)'});
  const sum=new Array(D.topics.length).fill(0);rows.forEach(r=>sum[r.tp]+=r.s);
  bars('topicSent',D.topics.map((n,i)=>({id:i,l:n,v:c[i]?sum[i]/c[i]:0,tip:`<b>${esc(n)}</b>${c[i]?'Average '+signed(sum[i]/c[i])+' over '+f0(c[i])+' articles':'No articles'}`})),{set:'topics',signed:true});
  rows=rowsFor('cl');c=countBy(rows,'cl',D.clusters.length);
  bars('clusters',D.clusters.map((n,i)=>({id:i,l:n,v:c[i],tip:`<b>${esc(n)}</b>${f0(c[i])} articles<br><span style="opacity:.7">${esc(D.clusterTerms[i])}</span>`})),{set:'cl',color:'var(--c-cl)'});
  // heatmap
  rows=rowsFor('topics','cl');
  const m=D.topics.map(()=>new Array(D.clusters.length).fill(0));rows.forEach(r=>m[r.tp][r.cl]++);
  const mx=Math.max(1,...m.flat());
  const el=$('#heat');el.style.gridTemplateColumns=`minmax(170px,1.8fr) repeat(${D.clusters.length},1fr)`;
  let h='<div></div>'+D.clusters.map(n=>`<div class="hh" title="${esc(n)}">${esc(n.split(/[ &,]+/)[0])}</div>`).join('');
  D.topics.forEach((t,i)=>{
    h+=`<div class="rl" title="${esc(t)}">${esc(t)}</div>`;
    D.clusters.forEach((cn,j)=>{const v=m[i][j],on=S.topics.has(i)&&S.cl.has(j);
      h+=`<button class="${v?'':'z'}${on?' on':''}" data-heat="${i},${j}" style="background:${v?`color-mix(in srgb,var(--c-topic) ${Math.round(12+v/mx*78)}%,var(--card))`:''}" data-tip="<b>${esc(t)}</b>× ${esc(cn)}<br>${f0(v)} articles">${v||''}</button>`});
  });
  el.innerHTML=h;
}
document.addEventListener('click',e=>{
  const b=e.target.closest('[data-heat]');if(!b)return;
  const[i,j]=b.dataset.heat.split(',').map(Number);
  if(S.topics.size===1&&S.topics.has(i)&&S.cl.size===1&&S.cl.has(j)){S.topics.clear();S.cl.clear()}else{S.topics=new Set([i]);S.cl=new Set([j])}
  update();
});
function renderPeople(){
  bars('authors',topN(rowsFor('auth'),r=>[r.a],10,S.auth).map(([id,n])=>({id,l:D.authors[id],v:n,tip:`<b>${esc(D.authors[id])}</b>${n} articles · ${D.authorType[id]}`})),{set:'auth',color:'var(--c-auth)'});
  bars('keywords',topN(rowsFor('kw'),r=>r.k,10,S.kw).map(([id,n])=>({id,l:D.kw[id],v:n,tip:`<b>${esc(D.kw[id])}</b>${n} articles`})),{set:'kw',color:'var(--c-kw)'});
  bars('entities',topN(rowsFor('ent'),r=>r.e,10,S.ent).map(([id,n])=>({id,l:D.ent[id],v:n,tip:`<b>${esc(D.ent[id])}</b>mentioned in ${n} articles`})),{set:'ent',color:'var(--c-ent)'});
  const c=countBy(rowsFor('types'),'ty',2);
  bars('types',[{id:0,l:'Desk / brand',v:c[0],tip:`<b>Desk / brand</b>${f0(c[0])} articles`},{id:1,l:'Individual',v:c[1],tip:`<b>Individual</b>${f0(c[1])} articles`}],{set:'types',color:'var(--c-auth)'});
}
function renderHist(rows){
  const B=11,c=new Array(B).fill(0);rows.forEach(r=>c[Math.min(B-1,Math.floor(r.w/100))]++);
  const mx=Math.max(1,...c);
  $('#hist').innerHTML=c.map((n,i)=>`<div class="hc" data-tip="<b>${i*100}${i===B-1?'+':' to '+(i*100+99)} words</b>${f0(n)} articles"><span>${n||''}</span><i style="height:calc(${n/mx*100}% - 14px)"></i></div>`).join('');
  const med=median(rows.map(r=>r.w));
  if(med!=null){const idx=Math.min(B-1,Math.floor(med/100)),pos=(idx+(idx===B-1?.5:(med%100)/100))/B*100;
    $('#hist').insertAdjacentHTML('beforeend',`<div class="med" style="left:${pos}%"><b>median ${f0(med)}</b></div>`)}
  $('#hlab').innerHTML=c.map((_,i)=>`<span>${i*100}${i===B-1?'+':''}</span>`).join('');
}
function renderModel(rows){
  const names=['ROUGE-1','ROUGE-2','ROUGE-L'];
  const tr=[0,1,2].map(k=>mean(rows.map(r=>r.r[k]))),ld=[0,1,2].map(k=>mean(rows.map(r=>r.r[3+k])));
  const mx=Math.max(.01,...tr.filter(v=>v!=null),...ld.filter(v=>v!=null));
  $('#rouge').innerHTML=names.map((n,k)=>tr[k]==null?'':`<div class="mrow"><div class="mt">${n}</div>
    <div class="mb"><span>TextRank</span><span class="bt"><i style="width:${tr[k]/mx*100}%;background:var(--c-topic)"></i></span><b>${tr[k].toFixed(3)}</b></div>
    <div class="mb"><span>First 2 sentences</span><span class="bt"><i style="width:${ld[k]/mx*100}%;background:var(--c-kw)"></i></span><b>${ld[k].toFixed(3)}</b></div></div>`).join('')||'<p class="empty">No articles shown.</p>';
  const ke=mean(rows.map(r=>r.ke)),kp=mean(rows.map(r=>r.kp)),sc=rows.filter(r=>r.ke!=null),any=sc.length?sc.filter(r=>r.ke>0).length/sc.length:null;
  const meter=(l,v)=>v==null?'':`<div class="meter"><span>${l}</span><b>${(v*100).toFixed(1)}%</b><span class="bt"><i style="width:${v*100}%;background:var(--c-cl)"></i></span></div>`;
  $('#meters').innerHTML='<div class="mt" style="font-size:12px;font-weight:700;margin-top:16px">KeyBERT keywords vs human tags</div>'+meter('Exact phrase match (average share)',ke)+meter('Shares at least one word (lenient)',kp)+meter('Articles with at least one exact match',any);
  $('#modelNote').textContent=tr[0]!=null&&tr[0]<ld[0]?'TextRank scores below simply taking the first two sentences, so it adds no value on this data. The one-word overlap measure is lenient: common words such as "India" count as a match.':'Higher is better. The one-word overlap measure is lenient: common words such as "India" count as a match.';
}
function renderStatic(){
  const st=D.status,tot=Object.values(st).reduce((a,b)=>a+b,0),cols={'Usable':'var(--pos)','No text':'var(--neg)','Duplicate':'var(--c-kw)','Stub or test (<30 words)':'var(--neu)'};
  const mx=Math.max(...Object.values(st));
  $('#status').innerHTML=Object.entries(st).map(([k,v])=>`<div class="bar" style="cursor:default" data-tip="<b>${esc(k)}</b>${f0(v)} of ${f0(tot)} scraped rows (${(v/tot*100).toFixed(1)}%)"><span class="bl">${esc(k)}</span><span class="bt"><i style="width:${v/mx*100}%;background:${cols[k]||'var(--neu)'}"></i></span><span class="bv">${f0(v)}</span></div>`).join('');
  $('#hN').textContent=f0(R.length);
  const dates=R.map(r=>r.d).sort();
  $('#heroStats').innerHTML=[[f0(tot),'rows scraped'],[f0(R.length),'usable articles'],[f0(new Set(R.map(r=>r.a)).size),'bylines'],[fdate(dates[0])+' – '+fdate(dates.at(-1)),'period covered']].map(x=>`<div><b>${x[0]}</b><span>${x[1]}</span></div>`).join('');
}

/* ---------- table ---------- */
const T={sort:'d',dir:-1,page:0,per:12};
const COLS=[['t','Title'],['a','Author'],['d','Date'],['w','Words'],['sl','Sentiment'],['tp','Topic']];
const sortVal={t:r=>r.t.toLowerCase(),a:r=>D.authors[r.a].toLowerCase(),d:r=>r.d,w:r=>r.w,sl:r=>r.s,tp:r=>D.topics[r.tp]};
let shownRows=[];
function renderTable(rows){
  shownRows=rows;
  const f=sortVal[T.sort],sorted=[...rows].sort((x,y)=>{const a=f(x),b=f(y);return(a<b?-1:a>b?1:0)*T.dir});
  const pages=Math.max(1,Math.ceil(sorted.length/T.per));T.page=Math.min(T.page,pages-1);
  const slice=sorted.slice(T.page*T.per,T.page*T.per+T.per);
  $('#thead').innerHTML=COLS.map(([k,l])=>`<th><button data-sort="${k}" aria-label="Sort by ${l}">${l}${T.sort===k?(T.dir>0?' ▲':' ▼'):''}</button></th>`).join('');
  $('#tbody').innerHTML=slice.map(r=>`<tr data-row="${r.i}" tabindex="0"><td class="t">${esc(r.t)}</td><td>${esc(D.authors[r.a])}</td><td style="white-space:nowrap">${fdate(r.d)}</td><td class="num">${f0(r.w)}</td><td><span class="pill p${r.sl}">${SICON[r.sl]} ${SENT[r.sl]}<span style="opacity:.7;font-weight:500">${signed(r.s)}</span></span></td><td>${esc(D.topics[r.tp])}</td></tr>`).join('')||'<tr><td colspan="6" class="empty">No articles match the current filters.</td></tr>';
  $('#pinfo').textContent=sorted.length?`${T.page*T.per+1}–${Math.min(sorted.length,T.page*T.per+T.per)} of ${f0(sorted.length)}`:'0 articles';
  $('#prev').disabled=T.page===0;$('#next').disabled=T.page>=pages-1;
}
$('#thead').addEventListener('click',e=>{const b=e.target.closest('[data-sort]');if(!b)return;const k=b.dataset.sort;T.dir=T.sort===k?-T.dir:(k==='t'||k==='a'||k==='tp'?1:-1);T.sort=k;T.page=0;renderTable(shownRows)});
$('#prev').onclick=()=>{T.page--;renderTable(shownRows)};
$('#next').onclick=()=>{T.page++;renderTable(shownRows)};
const openRow=e=>{const tr=e.target.closest('tr[data-row]');if(tr)openModal(R[+tr.dataset.row])};
$('#tbody').addEventListener('click',openRow);
$('#tbody').addEventListener('keydown',e=>{if(e.key==='Enter')openRow(e)});

/* ---------- modal ---------- */
function openModal(r){
  const chips=(ids,names,set)=>ids.length?ids.map(i=>`<button class="tag" data-pick="${set}:${i}">${esc(names[i])}</button>`).join(''):'<span class="hint">None</span>';
  $('#modal').innerHTML=`<button class="x" id="mx" aria-label="Close">×</button>
  <span class="pill p${r.sl}">${SICON[r.sl]} ${SENT[r.sl]} ${signed(r.s)}</span>
  <h3>${esc(r.t)}</h3>
  <div class="mgrid"><div><small>Author</small><b>${esc(D.authors[r.a])}</b></div><div><small>Published</small><b>${fdate(r.d)}</b></div><div><small>Length</small><b>${f0(r.w)} words</b></div><div><small>Author type</small><b>${r.ty?'Individual':'Desk / brand'}</b></div>
  <div><small>Topic</small><b>${esc(D.topics[r.tp])}</b></div><div><small>Cluster</small><b>${esc(D.clusters[r.cl])}</b></div><div><small>Summary ROUGE-1</small><b>${r.r[0]==null?'–':r.r[0].toFixed(2)} <span class="hint">vs ${r.r[3]==null?'–':r.r[3].toFixed(2)}</span></b></div><div><small>Keyword match</small><b>${r.ke==null?'–':(r.ke*100).toFixed(0)+'%'}</b></div></div>
  <h4 style="margin:14px 0 8px">Keywords <span class="hint">(click to filter)</span></h4>${chips(r.k,D.kw,'kw')}
  <h4 style="margin:10px 0 8px">People, places, organisations</h4>${chips(r.e,D.ent,'ent')}`;
  $('#ov').classList.add('show');$('#mx').focus();
}
const closeModal=()=>$('#ov').classList.remove('show');
$('#ov').addEventListener('click',e=>{
  if(e.target.id==='ov'||e.target.id==='mx'){closeModal();return}
  const p=e.target.closest('[data-pick]');if(p){const[s,i]=p.dataset.pick.split(':');S[s].add(+i);closeModal();update();scrollTo({top:0})}
});
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeModal()});

/* ---------- controls ---------- */
const sel=(id,opts)=>{$(id).innerHTML='<option value="">All</option><option value="m" hidden>Several</option>'+opts.map((o,i)=>`<option value="${i}">${esc(o)}</option>`).join('')};
sel('#ft',D.topics);sel('#fs',SENT);sel('#fy',['Desk / brand','Individual']);
const bindSel=(id,set)=>$(id).addEventListener('change',e=>{const v=e.target.value;S[set]=v===''||v==='m'?new Set():new Set([+v]);update()});
bindSel('#ft','topics');bindSel('#fs','sent');bindSel('#fy','types');
const syncSel=(id,set)=>{const s=S[set];$(id).value=s.size===0?'':s.size===1?String([...s][0]):'m'};
let qt;$('#fq').addEventListener('input',e=>{clearTimeout(qt);qt=setTimeout(()=>{S.q=e.target.value.trim().toLowerCase();update()},160)});
$('#reset').onclick=()=>{Object.keys(S).forEach(k=>{if(k==='q')S.q='';else S[k].clear()});$('#fq').value='';lastMonth=null;update()};
function renderChips(shownN){
  const chips=[];
  const add=(set,label,name)=>S[set].forEach(id=>chips.push([`${label}: ${name(id)}`,()=>{S[set].delete(id);update()}]));
  add('months','Month',monthLabel);add('topics','Topic',i=>D.topics[i]);add('cl','Cluster',i=>D.clusters[i]);
  add('sent','Sentiment',i=>SENT[i]);add('types','Type',i=>i?'Individual':'Desk / brand');add('auth','Author',i=>D.authors[i]);
  add('kw','Keyword',i=>D.kw[i]);add('ent','Mentions',i=>D.ent[i]);
  if(S.q)chips.push([`Search: "${S.q}"`,()=>{S.q='';$('#fq').value='';update()}]);
  const box=$('#chips');
  box.innerHTML=chips.length?'':'<span class="hint">No filters. Click anything in the charts to start exploring.</span>';
  chips.forEach(([t,fn])=>{const b=document.createElement('button');b.className='chip';b.innerHTML=`${esc(t)}<b>×</b>`;b.onclick=fn;box.appendChild(b)});
  $('#fcount').innerHTML=`${f0(shownN)} <span>of ${f0(R.length)} articles</span>`;
  $('#reset').style.visibility=chips.length?'visible':'hidden';
}
$('#export').onclick=()=>{
  const q=v=>'"'+String(v??'').replace(/"/g,'""')+'"';
  const csv=['Title,Author,Published,Words,Sentiment,Sentiment score,Topic,Cluster,Keywords'].concat(shownRows.map(r=>[r.t,D.authors[r.a],r.d,r.w,SENT[r.sl],r.s,D.topics[r.tp],D.clusters[r.cl],r.k.map(k=>D.kw[k]).join('; ')].map(q).join(','))).join('\n');
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv'}));a.download='articles_filtered.csv';a.click();URL.revokeObjectURL(a.href);
};
$('#theme').onclick=()=>{const d=document.documentElement,n=d.dataset.theme==='dark'?'light':'dark';d.dataset.theme=n;try{localStorage.setItem('ai-theme',n)}catch(e){}};
try{const t=localStorage.getItem('ai-theme')||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light');document.documentElement.dataset.theme=t}catch(e){}
// scroll spy
const secs=['overview','content','people','quality','articles'].map(id=>document.getElementById(id));
addEventListener('scroll',()=>{let cur='overview';secs.forEach(s=>{if(s&&s.getBoundingClientRect().top<180)cur=s.id});document.querySelectorAll('#links a').forEach(a=>a.classList.toggle('act',a.getAttribute('href')==='#'+cur))},{passive:true});

/* ---------- main ---------- */
function update(){
  const shown=R.filter(r=>pass(r));
  ['#ft|topics','#fs|sent','#fy|types'].forEach(x=>{const[i,s]=x.split('|');syncSel(i,s)});
  renderChips(shown.length);renderKPIs(shown);renderInsights(shown);
  renderDonut();renderTimeline();renderContent();renderPeople();renderHist(shown);renderModel(shown);renderTable(shown);
}
renderStatic();update();
window.__dash={S,update,toggle,R};
})();
</script>
</body>
</html>
'''

a = pd.read_csv('outputs/articles_clean.csv', parse_dates=['Published'])
s = json.load(open('outputs/summary.json'))

kw_lists = [json.loads(x) for x in a.Keywords]
ent_lists = [json.loads(x) for x in a.Entities]
def index(lists):
    counts = pd.Series([t for l in lists for t in l]).value_counts()
    names = counts.index.tolist()          # most frequent first
    return names, {n: i for i, n in enumerate(names)}
kw_names, kw_id = index(kw_lists)
ent_names, ent_id = index(ent_lists)
authors = a.Author.value_counts().index.tolist()
author_id = {n: i for i, n in enumerate(authors)}
months = pd.period_range(a.Published.min(), a.Published.max(), freq='M')
month_id = {str(m): i for i, m in enumerate(months)}
sent_id = {'Positive': 0, 'Neutral': 1, 'Negative': 2}
num = lambda x, d=3: None if pd.isna(x) else round(float(x), d)

rows = []
for i, r in enumerate(a.itertuples()):
    rows.append({
        't': r.Title, 'a': author_id[r.Author], 'ty': int(r.Author_Type == 'Individual'),
        'd': r.Published.strftime('%Y-%m-%d'), 'm': month_id[str(r.Published.to_period('M'))],
        'w': int(r.Words), 's': num(r.Sentiment_Score), 'sl': sent_id[r.Sentiment],
        'tp': int(r.Topic), 'cl': int(r.Cluster), 'ke': num(r.Keyword_Exact), 'kp': num(r.Keyword_Partial),
        'r': [num(x) for x in (r.TextRank_rouge1, r.TextRank_rouge2, r.TextRank_rougeL,
                               r.Lead2_rouge1, r.Lead2_rouge2, r.Lead2_rougeL)],
        'k': [kw_id[k] for k in kw_lists[i]], 'e': [ent_id[e] for e in ent_lists[i]]})

data = {'rows': rows, 'authors': authors, 'kw': kw_names, 'ent': ent_names, 'topics': TOPICS, 'clusters': CLUSTERS,
        'topicTerms': [s['topics'][str(i)] for i in range(len(TOPICS))],
        'clusterTerms': [s['clusters'][str(i)] for i in range(len(CLUSTERS))],
        'months': [str(m) for m in months], 'status': s['status'], 'findings': s['findings'],
        'authorType': a.drop_duplicates('Author').set_index('Author').Author_Type.reindex(authors).tolist(),
        'langs': a.Language.value_counts().to_dict(), 'uniqueKeywords': s['unique_keywords']}
payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
html = TEMPLATE.replace('/*__DATA__*/null', payload)
open('outputs/dashboard.html', 'w', encoding='utf8').write(html)
print(f'wrote outputs/dashboard.html ({len(html) / 1e6:.2f} MB, {len(rows)} articles)')

