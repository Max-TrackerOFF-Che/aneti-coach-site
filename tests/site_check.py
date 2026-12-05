#!/usr/bin/env python3
"""Responsive / behaviour checks for the ANETI COACH site.

Runs the site from a local static server in headless Chromium (Playwright for
Python) across the viewport matrix from the optimisation brief, saves a
screenshot set per viewport and writes results.json + matrix.md.

This is browser EMULATION (viewport, touch, mobile UA flags), not real-device
testing.

Usage:
  python3 tests/site_check.py --root . --out qa/after --label after
  python3 tests/site_check.py --root /tmp/before --out qa/before --label before --quick
Options:
  --browser chromium|firefox|webkit  (default chromium; firefox/webkit need
                                       `playwright install firefox webkit`)
  --exe PATH                          Chromium executable (default: Playwright's)
  --only 390x844,1440x900             run a subset
"""
import argparse, functools, http.server, json, os, socketserver, sys, threading, time

PORTRAIT = ["320x568", "360x640", "360x800", "375x667", "375x812", "390x844", "393x852",
            "402x874", "412x915", "414x896", "428x926", "430x932", "440x956", "480x960"]
TABLET_DESKTOP = ["600x960", "768x1024", "820x1180", "1024x1366", "1280x720", "1366x768",
                  "1440x900", "1536x864", "1920x1080", "2560x1440", "3440x1440"]
LANDSCAPE = ["667x375", "844x390", "932x430"]
ALL = PORTRAIT + TABLET_DESKTOP + LANDSCAPE
QUICK = ["320x568", "390x844", "844x390", "768x1024", "1280x720", "1440x900", "1920x1080"]
TOUCH = set(PORTRAIT + LANDSCAPE + ["600x960", "768x1024", "820x1180", "1024x1366"])


def serve(root):
    handler = functools.partial(QuietHandler, directory=root)
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


RAF_COUNTER = """
window.__raf = 0;
const _raf = window.requestAnimationFrame.bind(window);
window.requestAnimationFrame = cb => _raf(t => { window.__raf++; cb(t); });
"""

JS_STATE = r"""
() => {
  const vis = el => { if (!el) return false; const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    const sc = el.closest('.scene'); if (sc && document.documentElement.classList.contains('depth') && +getComputedStyle(sc).opacity < 0.8) return false;
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05; };
  const W = innerWidth, H = innerHeight;
  const hero = document.getElementById('top');
  const cta = hero ? ([...hero.querySelectorAll('a.btn')].find(a => /Записатися/.test(a.textContent) && vis(a)) || [...hero.querySelectorAll('a')].find(a => /Записатися/.test(a.textContent) && vis(a))) : null;
  let ctaRes = {exists: !!cta};
  if (cta) { const r = cta.getBoundingClientRect();
    const hit = document.elementFromPoint(Math.min(W - 1, r.left + r.width / 2), Math.min(H - 1, r.top + r.height / 2));
    ctaRes = {exists: true, inView: r.top >= 0 && r.bottom <= H + 0.5 && r.left >= 0 && r.right <= W + 0.5,
              unobstructed: !!hit && (cta === hit || cta.contains(hit)), w: Math.round(r.width), h: Math.round(r.height)}; }
  const p = document.querySelector('.portrait');
  let face = null;
  if (p) { const r = p.getBoundingClientRect();
    // face sits roughly in the top 4-20% of the cut-out, horizontally ~45-65%
    const fy0 = r.top + r.height * 0.03, fy1 = r.top + r.height * 0.20, fx = r.left + r.width * 0.55;
    const fx0 = r.left + r.width * 0.35, fx1 = r.left + r.width * 0.75;
    // anything readable or clickable drawn over the face box (header links, menu button, CTA)
    const over = [...document.querySelectorAll('.hdr a, .hdr span, .hdr button, .fnav, .ftr a, .ftr button, .ftr h1')].filter(vis).some(el => {
      const b = el.getBoundingClientRect(); return b.left < fx1 && b.right > fx0 && b.top < fy1 && b.bottom > fy0; });
    face = {inView: fy0 >= 0 && fy1 <= H && fx > 0 && fx < W, notCovered: !over, top: Math.round(r.top), h: Math.round(r.height)}; }
  const targets = [...document.querySelectorAll('a[href], button, summary, [role=tab]')].filter(vis)
    .filter(el => !el.closest('p, li p, .lead'))
    .map(el => { const r = el.getBoundingClientRect(); return {t: (el.getAttribute('aria-label') || el.textContent).trim().slice(0, 30), w: Math.round(r.width), h: Math.round(r.height)}; })
    .filter(o => o.w > 0);
  const placeholders = [...document.querySelectorAll('.ph, .note')].filter(vis).length
    + (/(Чорновий|Тут буде відео|Фото рецепта)/.test(document.body.innerText) ? 1 : 0);
  return {
    depth: document.documentElement.classList.contains('depth'),
    overflowX: document.documentElement.scrollWidth - W,
    h1: document.querySelectorAll('h1').length,
    cta: ctaRes, face, placeholders,
    small24: targets.filter(o => o.w < 24 || o.h < 24),
    small44: targets.filter(o => o.w < 44 || o.h < 44).length,
    playing: [...document.querySelectorAll('video')].filter(v => !v.paused && !v.ended && v.readyState > 2).length,
    videos: document.querySelectorAll('video').length,
    menus: [...document.querySelectorAll('nav')].filter(vis).filter(n => n.querySelectorAll('a').length >= 4).length,
  };
}
"""


def in_view_js(sel):
    return """() => { const el = document.querySelector('%s'); if (!el) return null;
      if (document.documentElement.classList.contains('depth')) return +getComputedStyle(el).opacity > 0.8;
      const r = el.getBoundingClientRect(); return r.top > -8 && r.top < innerHeight * 0.45; }""" % sel


def goto_section(page, sel):
    page.evaluate("""s => { const el = document.querySelector(s); if (!el) return;
      if (document.documentElement.classList.contains('depth')) {
        const sc = [...document.querySelectorAll('.scene')]; const i = sc.indexOf(el.closest('.scene'));
        scrollTo(0, i * innerHeight * 1.1); } else el.scrollIntoView(); }""", sel)
    page.wait_for_timeout(1600)


def menu_test(page, res):
    """Opens the visible menu toggle, checks expanded state, focus containment, Escape and focus restore."""
    t = page.evaluate("""() => { const b = [...document.querySelectorAll('button[aria-expanded]')]
        .find(b => { const r = b.getBoundingClientRect(); const cs = getComputedStyle(b.closest('nav,header,div') || b);
          return r.width > 0 && r.height > 0 && r.top >= 0 && r.top < innerHeight && +cs.opacity > 0.5 && cs.visibility !== 'hidden'; });
      if (!b) return null; b.setAttribute('data-qa', 'toggle'); return {controls: b.getAttribute('aria-controls')}; }""")
    if not t:
        res["menu"] = {"toggle": False}
        return
    m = {"toggle": True, "controls": bool(t["controls"])}
    page.click("[data-qa=toggle]")
    page.wait_for_timeout(700)
    m["expanded"] = page.get_attribute("[data-qa=toggle]", "aria-expanded") == "true"
    # keyboard focus containment: Tab 14 times, focus must stay in the menu container
    inside = []
    for _ in range(14):
        page.keyboard.press("Tab")
        inside.append(page.evaluate("""() => { const b = document.querySelector('[data-qa=toggle]');
          const box = b.closest('nav') || document.getElementById(b.getAttribute('aria-controls'));
          const c = document.getElementById(b.getAttribute('aria-controls'));
          const a = document.activeElement; return !!a && ((box && box.contains(a)) || (c && c.contains(a))); }"""))
    m["focusTrapped"] = all(inside)
    m["bgInert"] = page.evaluate("() => { const m = document.querySelector('main'); return !!m && m.inert === true; }")
    page.keyboard.press("Escape")
    page.wait_for_timeout(600)
    m["escCloses"] = page.get_attribute("[data-qa=toggle]", "aria-expanded") == "false"
    m["focusRestored"] = page.evaluate("() => document.activeElement && document.activeElement.dataset.qa === 'toggle'")
    # outside click closes
    page.click("[data-qa=toggle]")
    page.wait_for_timeout(500)
    page.mouse.click(5, page.viewport_size["height"] - 5)
    page.wait_for_timeout(500)
    m["outsideCloses"] = page.get_attribute("[data-qa=toggle]", "aria-expanded") == "false"
    # link click closes + hash navigation + back
    page.click("[data-qa=toggle]")
    page.wait_for_timeout(700)
    link = page.evaluate("""() => { const b = document.querySelector('[data-qa=toggle]');
      const c = document.getElementById(b.getAttribute('aria-controls')) || b.closest('nav');
      const a = c && [...c.querySelectorAll('a[href="#stage"]')][0]; if (!a) return false; a.setAttribute('data-qa', 'stage'); return true; }""")
    if link:
        page.click("[data-qa=stage]")
        page.wait_for_timeout(1800)
        m["linkCloses"] = page.get_attribute("[data-qa=toggle]", "aria-expanded") == "false"
        m["hashNav"] = page.evaluate(in_view_js("#stage"))
        page.go_back()
        page.wait_for_timeout(1800)
        m["backNav"] = page.evaluate("() => location.hash !== '#stage'") and not page.evaluate(in_view_js("#stage"))
    else:
        m["hashNav"] = None
    res["menu"] = m


def run_viewport(browser, base, vp, out, label, reduced=False, nojs=False):
    w, h = map(int, vp.split("x"))
    touch = vp in TOUCH
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1,
                              is_mobile=touch and w < 1024 and browser.browser_type.name == "chromium",
                              has_touch=touch, reduced_motion="reduce" if reduced else "no-preference",
                              java_script_enabled=not nojs)
    ctx.add_init_script(RAF_COUNTER)
    page = ctx.new_page()
    errors, failed = [], []
    page.on("pageerror", lambda e: errors.append(str(e)[:200]))
    page.on("console", lambda m: m.type == "error" and errors.append(m.text[:200]))
    page.on("requestfailed", lambda r: failed.append(r.url.split("/")[-1] + " " + (r.failure or "")) if not r.url.endswith(".mp4") else None)
    page.on("response", lambda r: r.status >= 400 and failed.append(f"{r.status} {r.url.split('/')[-1]}"))
    tag = vp + ("-reduced" if reduced else "") + ("-nojs" if nojs else "")
    res = {"viewport": vp, "touch": touch, "label": label, "reduced": reduced, "nojs": nojs}
    t0 = time.time()
    page.goto(base + "index.html", wait_until="load")
    page.wait_for_timeout(2600)
    res["load_s"] = round(time.time() - t0, 2)
    res.update(page.evaluate(JS_STATE))
    page.screenshot(path=f"{out}/{tag}-1-hero.jpg", type="jpeg", quality=68)
    if not nojs:
        r0 = page.evaluate("() => window.__raf")
        page.wait_for_timeout(1000)
        res["rafPerSec"] = page.evaluate("() => window.__raf") - r0
    goto_section(page, "#stage")
    page.screenshot(path=f"{out}/{tag}-2-stage.jpg", type="jpeg", quality=68)
    if not nojs and not reduced:
        # stage tabs
        tabs = page.query_selector_all("[role=tab]")
        if len(tabs) > 1:
            tabs[1].click()
            page.wait_for_timeout(1500)
            res["tabSelected"] = tabs[1].get_attribute("aria-selected") == "true"
            res["playingAfterTab"] = page.evaluate("() => [...document.querySelectorAll('video')].filter(v => !v.paused).length")
            # keys inside a tab must not move the depth scene / page
            y0 = page.evaluate("() => scrollY")
            tabs[1].focus()
            page.keyboard.press("Space")
            page.wait_for_timeout(600)
            res["spaceOnTabKeepsPage"] = abs(page.evaluate("() => scrollY") - y0) < 4
    goto_section(page, "#food")
    page.screenshot(path=f"{out}/{tag}-3-food.jpg", type="jpeg", quality=68)
    summ = page.query_selector("#food summary")
    if summ and summ.is_visible() and not nojs:
        summ.click()
        page.wait_for_timeout(300)
        res["detailsOpen"] = page.evaluate("() => document.querySelector('#food details').open")
    if not nojs and not reduced:
        page.evaluate("() => scrollTo(0, 0)")
        page.wait_for_timeout(1200)
        if not res.get("depth"):
            goto_section(page, "#about")
        else:
            page.evaluate("() => scrollTo(0, innerHeight * 1.1)")
            page.wait_for_timeout(1400)
        menu_test(page, res)
    res["jsErrors"] = errors
    res["failedRequests"] = sorted(set(failed))
    ctx.close()
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="run")
    ap.add_argument("--browser", default="chromium")
    ap.add_argument("--exe", default=None)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    os.makedirs(a.out, exist_ok=True)
    httpd, port = serve(os.path.abspath(a.root))
    base = f"http://127.0.0.1:{port}/"
    vps = a.only.split(",") if a.only else (QUICK if a.quick else ALL)
    results = []
    with sync_playwright() as p:
        bt = getattr(p, a.browser)
        kw = {"executable_path": a.exe, "args": ["--no-sandbox", "--autoplay-policy=no-user-gesture-required"]} if a.browser == "chromium" and a.exe else {}
        browser = bt.launch(**kw)
        for vp in vps:
            try:
                r = run_viewport(browser, base, vp, a.out, a.label)
            except Exception as e:  # keep going, record the failure
                r = {"viewport": vp, "error": str(e)[:300]}
            results.append(r)
            print(vp, json.dumps({k: r.get(k) for k in ("depth", "overflowX", "cta", "face", "menu", "jsErrors")}, ensure_ascii=False)[:400], flush=True)
        for vp, kw2 in (("1440x900", {"reduced": True}), ("390x844", {"reduced": True}), ("390x844", {"nojs": True}), ("1440x900", {"nojs": True})):
            if a.only and vp not in vps:
                continue
            try:
                r = run_viewport(browser, base, vp, a.out, a.label, **kw2)
            except Exception as e:
                r = {"viewport": vp, **kw2, "error": str(e)[:300]}
            results.append(r)
            print(vp, kw2, json.dumps({k: r.get(k) for k in ("depth", "rafPerSec", "overflowX", "cta")}, ensure_ascii=False), flush=True)
        browser.close()
    httpd.shutdown()
    json.dump(results, open(f"{a.out}/results.json", "w"), ensure_ascii=False, indent=1)
    print("saved", len(results), "runs to", a.out)


if __name__ == "__main__":
    sys.exit(main())
