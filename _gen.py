#!/usr/bin/env python3
"""Concept page generator. Usage: python3 gen.py spec.json [spec2.json ...]
Writes ./<slug>/index.html. Set OUTDIR to change the output root.
Baked in: noindex, concept banner, disabled buttons, generic-photo footer, no captions, no prices.
CSS lives in template.css next to this file (lifted from an approved page).
"""
import json, os, sys, html

HERE = os.path.dirname(os.path.abspath(__file__))
ICON = {
 "phone":'<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
 "pin":'<path d="M12 21s7-6 7-11a7 7 0 0 0-14 0c0 5 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
 "clock":'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
 "mail":'<path d="M3 6h18v12H3z"/><path d="m3 7 9 6 9-6"/>',
 "check":'<path d="m4 12 5 5L20 6"/>',
 "shield":'<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="m9 12 2 2 4-4"/>',
 "wrench":'<path d="M14 6a4 4 0 0 0 5.2 5.2L21 13l-8 8-2-2 8-8-1.8-1.8A4 4 0 0 0 14 6z"/><path d="m7 17 3 3"/>',
 "home":'<path d="m4 11 8-7 8 7"/><path d="M6 10v10h12V10"/>',
 "drop":'<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
 "leaf":'<path d="M4 20c0-9 7-16 16-16 0 9-7 16-16 16z"/><path d="M4 20 14 10"/>',
 "bolt":'<path d="M13 3 5 14h6l-1 7 8-11h-6z"/>',
 "truck":'<path d="M3 7h11v9H3z"/><path d="M14 11h4l3 3v2h-7z"/><circle cx="7" cy="18" r="1.6"/><circle cx="17" cy="18" r="1.6"/>',
 "hammer":'<path d="m14 5 5 5-3 3-5-5z"/><path d="m11 8-7 7 4 4 7-7"/>',
 "brush":'<path d="M15 4h5v5l-8 8-5-5z"/><path d="m7 17-3 3 1 1 3-3"/>',
 "users":'<circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 5.5a3.2 3.2 0 0 1 0 5"/><path d="M18 20a6 6 0 0 0-2-4.5"/>',
 "calendar":'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 "sun":'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M19 5l-1.5 1.5M6.5 17.5 5 19"/>',
 "star":'<path d="m12 3 2.8 5.9 6.2.8-4.6 4.3 1.2 6.3L12 17.4 6.4 20.3 7.6 14 3 9.7l6.2-.8z"/>',
}
def svg(n, size=20):
    d = ICON.get(n, ICON["check"])
    return '<svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % (size, size, d)
def esc(s): return html.escape(str(s), quote=True)
def rows(rs): return "".join('<div class="crow">%s<span>%s</span></div>' % (svg(r.get("icon","check")), esc(r["text"])) for r in rs)

CSS_DEFAULT = """
:root{--a:#0f1d3a;--b:#b8862b;--c:#e0b04f;--ink:#1d2433;--mut:#5b6679}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--ink);background:#fff;line-height:1.65;-webkit-font-smoothing:antialiased}
.wrap{max-width:1160px;margin:0 auto;padding:0 24px}
.demo{background:#111827;color:#fde68a;text-align:center;font-size:13px;padding:9px 16px;font-weight:600;letter-spacing:.01em}
header{position:sticky;top:0;z-index:9;background:rgba(255,255,255,.88);backdrop-filter:blur(12px);border-bottom:1px solid #e8ecf3}
.nav{display:flex;align-items:center;justify-content:space-between;gap:16px;height:72px}
.logo{font-weight:800;font-size:20px;color:var(--a);letter-spacing:-.02em;display:flex;align-items:center;gap:10px}
.logo i{width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,var(--a),var(--b));display:grid;place-items:center;color:#fff;font-style:normal;font-size:16px}
.nav .tel{color:var(--a);font-weight:700;display:flex;align-items:center;gap:8px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;background:linear-gradient(135deg,var(--b),var(--c));color:#fff;font-weight:700;padding:15px 26px;border-radius:12px;box-shadow:0 10px 24px -8px var(--b);cursor:not-allowed;font-size:16px}
.btn.ghost{background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.55);box-shadow:none}
.hero{position:relative;overflow:hidden;color:#fff;background:radial-gradient(1200px 500px at 80% -10%,var(--c) 0%,transparent 60%),linear-gradient(140deg,var(--a),#0b1220 120%)}
.hero:before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.09) 1.2px,transparent 1.2px);background-size:26px 26px;mask-image:linear-gradient(180deg,#000,transparent 85%)}
.hero .wrap{position:relative;display:grid;grid-template-columns:1.15fr .85fr;gap:48px;align-items:center;padding-top:84px;padding-bottom:84px}
.eyebrow{display:inline-block;padding:6px 14px;border-radius:99px;background:rgba(255,255,255,.14);font-size:13px;font-weight:600;margin-bottom:20px}
h1{font-size:clamp(34px,5.4vw,58px);line-height:1.06;letter-spacing:-.035em;margin:0 0 20px;font-weight:800}
.hero p.sub{font-size:19px;color:rgba(255,255,255,.86);max-width:560px;margin:0 0 30px}
.actions{display:flex;gap:14px;flex-wrap:wrap}
.panel{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);border-radius:22px;padding:28px;backdrop-filter:blur(8px)}
.panel h3{margin:0 0 14px;font-size:15px;text-transform:uppercase;letter-spacing:.08em;color:rgba(255,255,255,.75)}
.crow{display:flex;gap:12px;align-items:flex-start;padding:10px 0;border-top:1px solid rgba(255,255,255,.15);font-weight:600}
.crow:first-of-type{border-top:0}
.crow svg{flex:none;margin-top:3px;opacity:.85}
.facts{margin-top:-42px;position:relative;z-index:2}
.fgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.fact{display:flex;gap:14px;align-items:center;background:#fff;border-radius:16px;padding:18px 20px;box-shadow:0 18px 40px -18px rgba(15,23,42,.35);border:1px solid #edf0f6}
.fact b{display:block;font-size:17px;color:var(--a)}.fact span{font-size:13.5px;color:var(--mut)}
.fi{flex:none;width:44px;height:44px;border-radius:12px;background:color-mix(in srgb,var(--b) 14%,#fff);color:var(--b);display:grid;place-items:center}
section{padding:84px 0}
h2{font-size:clamp(28px,4vw,40px);letter-spacing:-.03em;line-height:1.15;margin:0 0 14px;color:var(--a)}
.lead{font-size:18px;color:var(--mut);max-width:680px;margin:0 0 36px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px}
.card{background:#fff;border:1px solid #e8ecf3;border-radius:20px;padding:26px;transition:.25s;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.card:hover{transform:translateY(-4px);box-shadow:0 22px 40px -20px rgba(15,23,42,.35);border-color:transparent}
.ico{width:52px;height:52px;border-radius:14px;background:linear-gradient(135deg,var(--b),var(--c));color:#fff;display:grid;place-items:center;margin-bottom:16px}
.card h3{margin:0 0 6px;font-size:19px;color:var(--a)}.card p{margin:0;color:var(--mut);font-size:15.5px}
.band{background:#f5f7fb}.gal{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}.gal figure{margin:0;border-radius:20px;overflow:hidden;background:#fff;box-shadow:0 18px 40px -22px rgba(15,23,42,.4)}.gal img{width:100%;height:260px;object-fit:cover;display:block}.gal figcaption{padding:10px 16px;font-size:12.5px;color:#7a8497}
.chips{display:flex;flex-wrap:wrap;gap:10px;padding:0;margin:0;list-style:none}
.chips li{background:#fff;border:1px solid #dfe5ef;border-radius:99px;padding:9px 18px;font-weight:600;color:var(--a);font-size:15px}
.split{display:grid;grid-template-columns:1fr 1fr;gap:56px;align-items:center}
.split p{color:var(--mut);font-size:17px;margin:0 0 14px}
.cta{background:linear-gradient(140deg,var(--a),#0b1220 130%);color:#fff;border-radius:28px;padding:56px;display:grid;grid-template-columns:1.2fr .8fr;gap:36px;align-items:center}
.cta h2{color:#fff}.cta p{color:rgba(255,255,255,.82);font-size:17px;margin:0 0 22px}
footer{padding:36px 0;border-top:1px solid #e8ecf3;color:#7a8497;font-size:13px;text-align:center}
@media(max-width:820px){.hero .wrap,.split,.cta{grid-template-columns:1fr}.hero .wrap{padding-top:52px;padding-bottom:70px;gap:32px}section{padding:56px 0}.cta{padding:32px 24px;border-radius:22px}.nav .tel span{display:none}.btn{width:100%}.logo{font-size:17px}}
.split .panel{background:#f5f7fb;border:1px solid #e6ebf3;backdrop-filter:none}.split .panel h3{color:#5b6679}.split .crow{border-top:1px solid #e6ebf3;color:var(--ink)}
"""

def render(s, css):
    biz, slug = s["business"], s["slug"]
    c = s.get("colors", {})
    css = css.replace(":root{--a:#0f1d3a;--b:#b8862b;--c:#e0b04f", ":root{--a:%s;--b:%s;--c:%s" % (c.get("a","#0f1d3a"), c.get("b","#b8862b"), c.get("c","#e0b04f")), 1)
    h = s["hero"]
    bg = ""
    if h.get("image"):
        bg = (' style="background-image:linear-gradient(140deg,color-mix(in srgb,var(--a) 86%%,transparent),color-mix(in srgb,var(--a) 38%%,transparent)),url(%s);background-size:cover;background-position:center;"' % esc(h["image"]))
    p = ['<!doctype html>', '<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>%s | Independent design concept</title><meta name="robots" content="noindex,nofollow">' % esc(biz),
         '<link rel="canonical" href="https://anaamhamidos-lab.github.io/local-site-concepts/%s/">' % esc(slug),
         '<meta name="description" content="Independent redesign concept for %s. Not the live website.">' % esc(biz),
         '<style>%s</style></head>' % css, '<body>',
         '<div class="demo">A free website redesign concept made for %s by Anaam Hamid. Not your live site.</div>' % esc(biz),
"""Concept page generator. Usage: python3 gen.py spec.json [spec2.json ...]
Writes ./<slug>/index.html. Set OUTDIR to change the output root.
Baked in: noindex, concept banner, disabled buttons, generic-photo footer, no captions, no prices.
CSS lives in template.css next to this file (lifted from an approved page).
"""
import json, os, sys, html

HERE = os.path.dirname(os.path.abspath(__file__))
ICON = {
 "phone":'<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
 "pin":'<path d="M12 21s7-6 7-11a7 7 0 0 0-14 0c0 5 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
 "clock":'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
 "mail":'<path d="M3 6h18v12H3z"/><path d="m3 7 9 6 9-6"/>',
 "check":'<path d="m4 12 5 5L20 6"/>',
 "shield":'<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="m9 12 2 2 4-4"/>',
 "wrench":'<path d="M14 6a4 4 0 0 0 5.2 5.2L21 13l-8 8-2-2 8-8-1.8-1.8A4 4 0 0 0 14 6z"/><path d="m7 17 3 3"/>',
 "home":'<path d="m4 11 8-7 8 7"/><path d="M6 10v10h12V10"/>',
 "drop":'<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
 "leaf":'<path d="M4 20c0-9 7-16 16-16 0 9-7 16-16 16z"/><path d="M4 20 14 10"/>',
 "bolt":'<path d="M13 3 5 14h6l-1 7 8-11h-6z"/>',
 "truck":'<path d="M3 7h11v9H3z"/><path d="M14 11h4l3 3v2h-7z"/><circle cx="7" cy="18" r="1.6"/><circle cx="17" cy="18" r="1.6"/>',
 "hammer":'<path d="m14 5 5 5-3 3-5-5z"/><path d="m11 8-7 7 4 4 7-7"/>',
 "brush":'<path d="M15 4h5v5l-8 8-5-5z"/><path d="m7 17-3 3 1 1 3-3"/>',
 "users":'<circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 5.5a3.2 3.2 0 0 1 0 5"/><path d="M18 20a6 6 0 0 0-2-4.5"/>',
 "calendar":'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 "sun":'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M19 5l-1.5 1.5M6.5 17.5 5 19"/>',
 "star":'<path d="m12 3 2.8 5.9 6.2.8-4.6 4.3 1.2 6.3L12 17.4 6.4 20.3 7.6 14 3 9.7l6.2-.8z"/>',
}
def svg(n, size=20):
    d = ICON.get(n, ICON["check"])
    return '<svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % (size, size, d)
def esc(s): return html.escape(str(s), quote=True)
def rows(rs): return "".join('<div class="crow">%s<span>%s</span></div>' % (svg(r.get("icon","check")), esc(r["text"])) for r in rs)

CSS_DEFAULT = """
:root{--a:#0f1d3a;--b:#b8862b;--c:#e0b04f;--ink:#1d2433;--mut:#5b6679}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--ink);background:#fff;line-height:1.65;-webkit-font-smoothing:antialiased}
.wrap{max-width:1160px;margin:0 auto;padding:0 24px}
.demo{background:#111827;color:#fde68a;text-align:center;font-size:13px;padding:9px 16px;font-weight:600;letter-spacing:.01em}
header{position:sticky;top:0;z-index:9;background:rgba(255,255,255,.88);backdrop-filter:blur(12px);border-bottom:1px solid #e8ecf3}
.nav{display:flex;align-items:center;justify-content:space-between;gap:16px;height:72px}
.logo{font-weight:800;font-size:20px;color:var(--a);letter-spacing:-.02em;display:flex;align-items:center;gap:10px}
.logo i{width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,var(--a),var(--b));display:grid;place-items:center;color:#fff;font-style:normal;font-size:16px}
.nav .tel{color:var(--a);font-weight:700;display:flex;align-items:center;gap:8px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;background:linear-gradient(135deg,var(--b),var(--c));color:#fff;font-weight:700;padding:15px 26px;border-radius:12px;box-shadow:0 10px 24px -8px var(--b);cursor:not-allowed;font-size:16px}
.btn.ghost{background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.55);box-shadow:none}
.hero{position:relative;overflow:hidden;color:#fff;background:radial-gradient(1200px 500px at 80% -10%,var(--c) 0%,transparent 60%),linear-gradient(140deg,var(--a),#0b1220 120%)}
.hero:before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.09) 1.2px,transparent 1.2px);background-size:26px 26px;mask-image:linear-gradient(180deg,#000,transparent 85%)}
.hero .wrap{position:relative;display:grid;grid-template-columns:1.15fr .85fr;gap:48px;align-items:center;padding-top:84px;padding-bottom:84px}
.eyebrow{display:inline-block;padding:6px 14px;border-radius:99px;background:rgba(255,255,255,.14);font-size:13px;font-weight:600;margin-bottom:20px}
h1{font-size:clamp(34px,5.4vw,58px);line-height:1.06;letter-spacing:-.035em;margin:0 0 20px;font-weight:800}
.hero p.sub{font-size:19px;color:rgba(255,255,255,.86);max-width:560px;margin:0 0 30px}
.actions{display:flex;gap:14px;flex-wrap:wrap}
.panel{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);border-radius:22px;padding:28px;backdrop-filter:blur(8px)}
.panel h3{margin:0 0 14px;font-size:15px;text-transform:uppercase;letter-spacing:.08em;color:rgba(255,255,255,.75)}
.crow{display:flex;gap:12px;align-items:flex-start;padding:10px 0;border-top:1px solid rgba(255,255,255,.15);font-weight:600}
.crow:first-of-type{border-top:0}
.crow svg{flex:none;margin-top:3px;opacity:.85}
.facts{margin-top:-42px;position:relative;z-index:2}
.fgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.fact{display:flex;gap:14px;align-items:center;background:#fff;border-radius:16px;padding:18px 20px;box-shadow:0 18px 40px -18px rgba(15,23,42,.35);border:1px solid #edf0f6}
.fact b{display:block;font-size:17px;color:var(--a)}.fact span{font-size:13.5px;color:var(--mut)}
.fi{flex:none;width:44px;height:44px;border-radius:12px;background:color-mix(in srgb,var(--b) 14%,#fff);color:var(--b);display:grid;place-items:center}
section{padding:84px 0}
h2{font-size:clamp(28px,4vw,40px);letter-spacing:-.03em;line-height:1.15;margin:0 0 14px;color:var(--a)}
.lead{font-size:18px;color:var(--mut);max-width:680px;margin:0 0 36px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px}
.card{background:#fff;border:1px solid #e8ecf3;border-radius:20px;padding:26px;transition:.25s;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.card:hover{transform:translateY(-4px);box-shadow:0 22px 40px -20px rgba(15,23,42,.35);border-color:transparent}
.ico{width:52px;height:52px;border-radius:14px;background:linear-gradient(135deg,var(--b),var(--c));color:#fff;display:grid;place-items:center;margin-bottom:16px}
.card h3{margin:0 0 6px;font-size:19px;color:var(--a)}.card p{margin:0;color:var(--mut);font-size:15.5px}
.band{background:#f5f7fb}.gal{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}.gal figure{margin:0;border-radius:20px;overflow:hidden;background:#fff;box-shadow:0 18px 40px -22px rgba(15,23,42,.4)}.gal img{width:100%;height:260px;object-fit:cover;display:block}.gal figcaption{padding:10px 16px;font-size:12.5px;color:#7a8497}
.chips{display:flex;flex-wrap:wrap;gap:10px;padding:0;margin:0;list-style:none}
.chips li{background:#fff;border:1px solid #dfe5ef;border-radius:99px;padding:9px 18px;font-weight:600;color:var(--a);font-size:15px}
.split{display:grid;grid-template-columns:1fr 1fr;gap:56px;align-items:center}
.split p{color:var(--mut);font-size:17px;margin:0 0 14px}
.cta{background:linear-gradient(140deg,var(--a),#0b1220 130%);color:#fff;border-radius:28px;padding:56px;display:grid;grid-template-columns:1.2fr .8fr;gap:36px;align-items:center}
.cta h2{color:#fff}.cta p{color:rgba(255,255,255,.82);font-size:17px;margin:0 0 22px}
footer{padding:36px 0;border-top:1px solid #e8ecf3;color:#7a8497;font-size:13px;text-align:center}
@media(max-width:820px){.hero .wrap,.split,.cta{grid-template-columns:1fr}.hero .wrap{padding-top:52px;padding-bottom:70px;gap:32px}section{padding:56px 0}.cta{padding:32px 24px;border-radius:22px}.nav .tel span{display:none}.btn{width:100%}.logo{font-size:17px}}
.split .panel{background:#f5f7fb;border:1px solid #e6ebf3;backdrop-filter:none}.split .panel h3{color:#5b6679}.split .crow{border-top:1px solid #e6ebf3;color:var(--ink)}
"""

def render(s, css):
    biz, slug = s["business"], s["slug"]
    c = s.get("colors", {})
    css = css.replace(":root{--a:#0f1d3a;--b:#b8862b;--c:#e0b04f", ":root{--a:%s;--b:%s;--c:%s" % (c.get("a","#0f1d3a"), c.get("b","#b8862b"), c.get("c","#e0b04f")), 1)
    h = s["hero"]
    bg = ""
    if h.get("image"):
        bg = (' style="background-image:linear-gradient(140deg,color-mix(in srgb,var(--a) 86%%,transparent),color-mix(in srgb,var(--a) 38%%,transparent)),url(%s);background-size:cover;background-position:center;"' % esc(h["image"]))
    p = ['<!doctype html>', '<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>%s | Independent design concept</title><meta name="robots" content="noindex,nofollow">' % esc(biz),
         '<link rel="canonical" href="https://anaamhamidos-lab.github.io/local-site-concepts/%s/">' % esc(slug),
         '<meta name="description" content="Independent redesign concept for %s. Not the live website.">' % esc(biz),
         '<style>%s</style></head>' % css, '<body>',
         '<div class="demo">A free website redesign concept made for %s by Anaam Hamid. Not your live site.</div>' % esc(biz),
"""Concept page generator. Usage: python3 gen.py spec.json [spec2.json ...]
Writes ./<slug>/index.html. Set OUTDIR to change the output root.
Baked in: noindex, concept banner, disabled buttons, generic-photo footer, no captions, no prices.
CSS lives in template.css next to this file (lifted from an approved page).
"""
import json, os, sys, html

HERE = os.path.dirname(os.path.abspath(__file__))
ICON = {
 "phone":'<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
 "pin":'<path d="M12 21s7-6 7-11a7 7 0 0 0-14 0c0 5 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
 "clock":'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
 "mail":'<path d="M3 6h18v12H3z"/><path d="m3 7 9 6 9-6"/>',
 "check":'<path d="m4 12 5 5L20 6"/>',
 "shield":'<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="m9 12 2 2 4-4"/>',
 "wrench":'<path d="M14 6a4 4 0 0 0 5.2 5.2L21 13l-8 8-2-2 8-8-1.8-1.8A4 4 0 0 0 14 6z"/><path d="m7 17 3 3"/>',
 "home":'<path d="m4 11 8-7 8 7"/><path d="M6 10v10h12V10"/>',
 "drop":'<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
 "leaf":'<path d="M4 20c0-9 7-16 16-16 0 9-7 16-16 16z"/><path d="M4 20 14 10"/>',
 "bolt":'<path d="M13 3 5 14h6l-1 7 8-11h-6z"/>',
 "truck":'<path d="M3 7h11v9H3z"/><path d="M14 11h4l3 3v2h-7z"/><circle cx="7" cy="18" r="1.6"/><circle cx="17" cy="18" r="1.6"/>',
 "hammer":'<path d="m14 5 5 5-3 3-5-5z"/><path d="m11 8-7 7 4 4 7-7"/>',
 "brush":'<path d="M15 4h5v5l-8 8-5-5z"/><path d="m7 17-3 3 1 1 3-3"/>',
 "users":'<circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 5.5a3.2 3.2 0 0 1 0 5"/><path d="M18 20a6 6 0 0 0-2-4.5"/>',
 "calendar":'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 "sun":'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M19 5l-1.5 1.5M6.5 17.5 5 19"/>',
 "star":'<path d="m12 3 2.8 5.9 6.2.8-4.6 4.3 1.2 6.3L12 17.4 6.4 20.3 7.6 14 3 9.7l6.2-.8z"/>',
}
def svg(n, size=20):
    d = ICON.get(n, ICON["check"])
    return '<svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % (size, size, d)
def esc(s): return html.escape(str(s), quote=True)
def rows(rs): return "".join('<div class="crow">%s<span>%s</span></div>' % (svg(r.get("icon","check")), esc(r["text"])) for r in rs)

CSS_DEFAULT = """:root{--a:#0f1d3a;--b:#b8862b;--c:#e0b04f;--ink:#1d2433;--mut:#5b6679}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--ink);background:#fff;line-height:1.65;-webkit-font-smoothing:antialiased}
.wrap{max-width:1160px;margin:0 auto;padding:0 24px}
.demo{background:#111827;color:#fde68a;text-align:center;font-size:13px;padding:9px 16px;font-weight:600;letter-spacing:.01em}
header{position:sticky;top:0;z-index:9;background:rgba(255,255,255,.88);backdrop-filter:blur(12px);border-bottom:1px solid #e8ecf3}
.nav{display:flex;align-items:center;justify-content:space-between;gap:16px;height:72px}
.logo{font-weight:800;font-size:20px;color:var(--a);letter-spacing:-.02em;display:flex;align-items:center;gap:10px}
.logo i{width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,var(--a),var(--b));display:grid;place-items:center;color:#fff;font-style:normal;font-size:16px}
.nav .tel{color:var(--a);font-weight:700;display:flex;align-items:center;gap:8px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;background:linear-gradient(135deg,var(--b),var(--c));color:#fff;font-weight:700;padding:15px 26px;border-radius:12px;box-shadow:0 10px 24px -8px var(--b);cursor:not-allowed;font-size:16px}
.btn.ghost{background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.55);box-shadow:none}
.hero{position:relative;overflow:hidden;color:#fff;background:radial-gradient(1200px 500px at 80% -10%,var(--c) 0%,transparent 60%),linear-gradient(140deg,var(--a),#0b1220 120%)}
.hero:before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.09) 1.2px,transparent 1.2px);background-size:26px 26px;mask-image:linear-gradient(180deg,#000,transparent 85%)}
.hero .wrap{position:relative;display:grid;grid-template-columns:1.15fr .85fr;gap:48px;align-items:center;padding-top:84px;padding-bottom:84px}
.eyebrow{display:inline-block;padding:6px 14px;border-radius:99px;background:rgba(255,255,255,.14);font-size:13px;font-weight:600;margin-bottom:20px}
h1{font-size:clamp(34px,5.4vw,58px);line-height:1.06;letter-spacing:-.035em;margin:0 0 20px;font-weight:800}
.hero p.sub{font-size:19px;color:rgba(255,255,255,.86);max-width:560px;margin:0 0 30px}
.actions{display:flex;gap:14px;flex-wrap:wrap}
.panel{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);border-radius:22px;padding:28px;backdrop-filter:blur(8px)}
.panel h3{margin:0 0 14px;font-size:15px;text-transform:uppercase;letter-spacing:.08em;color:rgba(255,255,255,.75)}
.crow{display:flex;gap:12px;align-items:flex-start;padding:10px 0;border-top:1px solid rgba(255,255,255,.15);font-weight:600}
.crow:first-of-type{border-top:0}
.crow svg{flex:none;margin-top:3px;opacity:.85}
.facts{margin-top:-42px;position:relative;z-index:2}
.fgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.fact{display:flex;gap:14px;align-items:center;background:#fff;border-radius:16px;padding:18px 20px;box-shadow:0 18px 40px -18px rgba(15,23,42,.35);border:1px solid #edf0f6}
.fact b{display:block;font-size:17px;color:var(--a)}
.fact span{font-size:13.5px;color:var(--mut)}
.fi{flex:none;width:44px;height:44px;border-radius:12px;background:color-mix(in srgb,var(--b) 14%,#fff);color:var(--b);display:grid;place-items:center}
section{padding:84px 0}
h2{font-size:clamp(28px,4vw,40px);letter-spacing:-.03em;line-height:1.15;margin:0 0 14px;color:var(--a)}
.lead{font-size:18px;color:var(--mut);max-width:680px;margin:0 0 36px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px}
.card{background:#fff;border:1px solid #e8ecf3;border-radius:20px;padding:26px;transition:.25s;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.card:hover{transform:translateY(-4px);box-shadow:0 22px 40px -20px rgba(15,23,42,.35);border-color:transparent}
.ico{width:52px;height:52px;border-radius:14px;background:linear-gradient(135deg,var(--b),var(--c));color:#fff;display:grid;place-items:center;margin-bottom:16px}
.card h3{margin:0 0 6px;font-size:19px;color:var(--a)}
.card p{margin:0;color:var(--mut);font-size:15.5px}
.band{background:#f5f7fb}
.gal{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}
.gal figure{margin:0;border-radius:20px;overflow:hidden;background:#fff;box-shadow:0 18px 40px -22px rgba(15,23,42,.4)}
.gal img{width:100%;height:260px;object-fit:cover;display:block}
.gal figcaption{padding:10px 16px;font-size:12.5px;color:#7a8497}
.chips{display:flex;flex-wrap:wrap;gap:10px;padding:0;margin:0;list-style:none}
.chips li{background:#fff;border:1px solid #dfe5ef;border-radius:99px;padding:9px 18px;font-weight:600;color:var(--a);font-size:15px}
.split{display:grid;grid-template-columns:1fr 1fr;gap:56px;align-items:center}
.split p{color:var(--mut);font-size:17px;margin:0 0 14px}
.cta{background:linear-gradient(140deg,var(--a),#0b1220 130%);color:#fff;border-radius:28px;padding:56px;display:grid;grid-template-columns:1.2fr .8fr;gap:36px;align-items:center}
.cta h2{color:#fff}
.cta p{color:rgba(255,255,255,.82);font-size:17px;margin:0 0 22px}
footer{padding:36px 0;border-top:1px solid #e8ecf3;color:#7a8497;font-size:13px;text-align:center}
@media(max-width:820px){.hero .wrap,.split,.cta{grid-template-columns:1fr}.hero .wrap{padding-top:52px;padding-bottom:70px;gap:32px}section{padding:56px 0}.cta{padding:32px 24px;border-radius:22px}.nav .tel span{display:none}.btn{width:100%}.logo{font-size:17px}}
.split .panel{background:#f5f7fb;border:1px solid #e6ebf3;backdrop-filter:none}
.split .panel h3{color:#5b6679}
.split .crow{border-top:1px solid #e6ebf3;color:var(--ink)}"""


def render(s, css):
    biz, slug = s["business"], s["slug"]
    c = s.get("colors", {})
    css = css.replace(":root{--a:#0f1d3a;--b:#b8862b;--c:#e0b04f", ":root{--a:%s;--b:%s;--c:%s" % (c.get("a","#0f1d3a"), c.get("b","#b8862b"), c.get("c","#e0b04f")), 1)
    h = s["hero"]
    bg = ""
    if h.get("image"):
        bg = (' style="background-image:linear-gradient(140deg,color-mix(in srgb,var(--a) 86%%,transparent),color-mix(in srgb,var(--a) 38%%,transparent)),url(%s);background-size:cover;background-position:center;"' % esc(h["image"]))
    p = ['<!doctype html>', '<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>%s | Independent design concept</title><meta name="robots" content="noindex,nofollow">' % esc(biz),
         '<link rel="canonical" href="https://anaamhamidos-lab.github.io/local-site-concepts/%s/">' % esc(slug),
         '<meta name="description" content="Independent redesign concept for %s. Not the live website.">' % esc(biz),
         '<style>%s</style></head>' % css, '<body>',
         '<div class="demo">A free website redesign concept made for %s by Anaam Hamid. Not your live site.</div>' % esc(biz),
         '<header><div class="wrap nav"><div class="logo"><i>%s</i>%s</div>' % (esc(biz[:1].upper()), esc(biz))]
    if s.get("phone"):
        p.append('<div class="tel">%s<span>%s</span></div>' % (svg("phone"), esc(s["phone"])))
    p.append('</div></header>')
    p.append('<div class="hero"%s><div class="wrap"><div>' % bg)
    if h.get("eyebrow"): p.append('<span class="eyebrow">%s</span>' % esc(h["eyebrow"]))
    p.append('<h1>%s</h1>' % esc(h["h1"]))
    p.append('<p class="sub">%s</p>' % esc(h["sub"]))
    a = []
    if h.get("cta1"): a.append('<span class="btn" aria-disabled="true">%s %s</span>' % (svg("phone"), esc(h["cta1"])))
    if h.get("cta2"): a.append('<span class="btn ghost" aria-disabled="true">%s</span>' % esc(h["cta2"]))
    p.append('<div class="actions">%s</div></div>' % "".join(a))
    if s.get("panel"):
        pn = s["panel"]
        p.append('<div class="panel"><h3>%s</h3>%s</div>' % (esc(pn.get("title","Contact")), rows(pn["rows"])))
    p.append('</div></div>')
    if s.get("facts"):
        p.append('<div class="facts"><div class="wrap"><div class="fgrid">')
        for f in s["facts"]:
            p.append('<div class="fact"><div class="fi">%s</div><div><b>%s</b><span>%s</span></div></div>' % (svg(f.get("icon","check"),22), esc(f["title"]), esc(f["sub"])))
        p.append('</div></div></div>')
    sv = s.get("services")
    if sv:
        p.append('<section><div class="wrap"><h2>%s</h2>' % esc(sv["title"]))
        if sv.get("lead"): p.append('<p class="lead">%s</p>' % esc(sv["lead"]))
        p.append('<div class="grid">')
        for it in sv["items"]:
            p.append('<div class="card"><div class="ico">%s</div><h3>%s</h3><p>%s</p></div>' % (svg(it.get("icon","check"),24), esc(it["title"]), esc(it["text"])))
        p.append('</div></div></section>')
    ga = s.get("gallery")
    if ga and ga.get("images"):
        p.append('<section class="band"><div class="wrap"><h2>%s</h2>' % esc(ga["title"]))
        if ga.get("lead"): p.append('<p class="lead">%s</p>' % esc(ga["lead"]))
        p.append('<div class="gal">%s</div></div></section>' % "".join('<figure><img src="%s" alt="" loading="lazy"></figure>' % esc(i) for i in ga["images"]))
    ar = s.get("area")
    if ar:
        p.append('<section><div class="wrap"><h2>%s</h2>' % esc(ar["title"]))
        if ar.get("lead"): p.append('<p class="lead">%s</p>' % esc(ar["lead"]))
        p.append('<ul class="chips">%s</ul></div></section>' % "".join('<li>%s</li>' % esc(x) for x in ar["chips"]))
    ab = s.get("about")
    if ab:
        p.append('<section class="band"><div class="wrap split"><div><h2>%s</h2>' % esc(ab["title"]))
        for x in ab["paras"]: p.append('<p>%s</p>' % esc(x))
        p.append('</div>')
        if ab.get("panel"):
            p.append('<div class="panel"><h3>%s</h3>%s</div>' % (esc(ab["panel"].get("title","Details")), rows(ab["panel"]["rows"])))
        p.append('</div></section>')
    ct = s.get("cta")
    if ct:
        p.append('<section><div class="wrap"><div class="cta"><div><h2>%s</h2><p>%s</p></div><div class="actions"><span class="btn" aria-disabled="true">%s %s</span></div></div></div></section>' % (esc(ct["title"]), esc(ct["text"]), svg("phone"), esc(ct.get("btn","Call us"))))
    p.append('<footer><div class="wrap">%s &middot; Concept only. Photos are generic stock; content comes from your public website.</div></footer>' % esc(biz))
    p.append('</body></html>')
    return "\n".join(p)

def main(argv):
    css = CSS_DEFAULT
    out = os.environ.get("OUTDIR", os.getcwd())
    for path in argv[1:]:
        s = json.load(open(path))
        d = os.path.join(out, s["slug"]); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(render(s, css))
        print("wrote", os.path.join(d, "index.html"))

if __name__ == "__main__":
    main(sys.argv)
