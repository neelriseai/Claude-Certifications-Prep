"""Sweep of every module: each question answered wrong and right, each screen, link, button and copy text.

Run: python tests/test_content.py     (same setup as test_app.py; BASE=https://... tests a hosted copy)
"""
import functools, http.server, os, pathlib, re, sys, threading
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []


def check(name, ok, extra=""):
    if not ok:
        fails.append(name)
    print(("ok   " if ok else "FAIL ") + name, extra)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = os.environ.get("BASE") or f"http://127.0.0.1:{server.server_port}/index.html"
KEYS = {"ccao": "ccaof-v1", "ccar": "ccarf-v1", "ccdv": "ccdvf-v1"}

HELP = r"""
window.T = {
  wait: ms => new Promise(r => setTimeout(r, ms)),
  async go(h) { location.hash = h; await T.wait(12) },
  q: s => document.querySelector(s), all: s => [...document.querySelectorAll(s)],
  run: key => JSON.parse(localStorage[key]).run,
  data(ex, k) { const C = CERTS[ex]; return ({L: C.LESSONS.map(l => [l.m, ...l.q]), Q: C.QUIZ, A: C.MOCK1, B: C.MOCK2, H: C.HARD})[k[0]][+k.slice(1)] },
  pick(d, good) { const n = d[3], t = d[2].length; for (let j = 0; j < n; j++) T.q(`[data-a=pick][data-v="${good ? j : t - 1 - j}"]`).click() },
  // a whole practice set, all wrong or all right
  async practice(ex, key, kind, good) {
    const bad = [], seen = [];
    await T.go('all'); await T.go(`${ex}-start-${kind}`);
    const drop = T.q('[data-a=drop]'); if (drop) drop.click();
    while (T.q('[data-a=sub]')) {
      const r = T.run(key), k = r.list[r.i].k, d = T.data(ex, k); seen.push(k);
      if (T.all('.op').length !== d[2].length) bad.push([k, 'options']);
      T.pick(d, good); T.q('[data-a=sub][data-v="1"]').click();
      const fb = T.q('#fb').textContent;
      if (!fb.startsWith(good ? 'Right, and' : 'Not this time')) bad.push([k, 'verdict', fb.slice(0, 40)]);
      if (T.all('.op.r').length !== d[3]) bad.push([k, 'green']);
      if (T.all('.op.x').length < (good ? 0 : 1) || (good && T.q('.op.x'))) bad.push([k, 'red']);
      const tmp = document.createElement('i'); tmp.innerHTML = d[4]; if (!fb.includes(tmp.textContent)) bad.push([k, 'explanation']);
      T.q('[data-a=nx]').click();
    }
    await T.wait(12);
    return {bad, seen, score: T.q('.big')?.textContent};
  },
  async mock(ex, key, kind, good) {
    await T.go('all'); await T.go(`${ex}-start-${kind}`); T.q('[data-a=drop]').click();
    const n = T.run(key).list.length, seen = [], bad = [];
    for (let i = 0; i < n; i++) { const r = T.run(key), k = r.list[r.i].k, d = T.data(ex, k); seen.push(k); T.pick(d, good);
      if (T.q('#fb')) bad.push([k, 'answer shown during mock']); T.q('[data-a=nx]').click() }
    T.q('[data-a=fin]').click(); T.q('[data-a=fin]').click(); await T.wait(12);
    const bars = T.all('.bar b').map(b => b.textContent.split(' of ').map(Number));
    return {seen, bad, score: T.q('.big').textContent, explained: T.all('#m details').length, total: bars.reduce((a, b) => a + b[1], 0), got: bars.reduce((a, b) => a + b[0], 0)};
  }
};
"""

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("CHROME") or None)

    def page():
        ctx = browser.new_context(viewport={"width": 1100, "height": 850})
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(URL.rsplit("/", 1)[0]) else r.abort())
        ctx.grant_permissions(["clipboard-read", "clipboard-write"])
        g = ctx.new_page()
        g.errors = []
        g.on("pageerror", lambda e: g.errors.append(str(e)))
        g.add_init_script(HELP)
        g.goto(URL); g.wait_for_timeout(200)
        return g

    src = (ROOT / "app.js").read_text()
    used = set(re.findall(r'data-a="(\w+)"', src))
    table = src[src.index("const A={"):]
    check("every button has an action", all(re.search(rf"[{{,\n]{a}\(", table) for a in used), len(used))

    for ex, key in KEYS.items():
        g = page()
        info = g.evaluate("""ex => { const C = CERTS[ex], bad = [], seen = {};
          const sets = {L: C.LESSONS.map(l => [l.m, ...l.q]), Q: C.QUIZ, A: C.MOCK1, B: C.MOCK2, H: C.HARD};
          for (const [p, a] of Object.entries(sets)) a.forEach((q, i) => {
            const k = p + i;
            if (!C.MODS[q[0]]) bad.push([k, 'module']);
            if (!(q[3] >= 1 && q[3] < q[2].length)) bad.push([k, 'answer count']);
            if (new Set(q[2].map(x => x.trim().toLowerCase())).size !== q[2].length) bad.push([k, 'same option twice']);
            if (!q[1] || !q[4] || q[2].some(o => !o)) bad.push([k, 'empty text']);
            const w = q[1].match(/(TWO|THREE)/), n = w ? {TWO: 2, THREE: 3}[w[1].toUpperCase()] : 1;
            if (n !== q[3]) bad.push([k, 'stem asks for ' + n + ', key has ' + q[3]]);
            if (seen[q[1]]) bad.push([k, 'same question as ' + seen[q[1]]]); seen[q[1]] = k });
          const share = a => C.MODS.map((m, i) => [m.w, Math.round(100 * a.filter(q => q[0] === i).length / a.length)]);
          return {bad, n: Object.values(sets).reduce((a, b) => a + b.length, 0), mods: C.MODS.length, lessons: C.LESSONS.length, m1: share(C.MOCK1), m2: share(C.MOCK2)} }""", ex)
        check(f"{ex}: {info['n']} questions are well formed", not info["bad"], info["bad"] or "")
        off = max(abs(a - b) for m in ("m1", "m2") for a, b in info[m])
        check(f"{ex}: mocks follow the exam weights", off <= 3, f"largest gap {off} points")

        # each lesson, all four stages and the question, wrong then right
        res = g.evaluate("""async ([ex, key]) => { const bad = [], C = CERTS[ex];
          for (let i = 0; i < C.LESSONS.length; i++) for (const good of [false, true]) {
            const look = s => { const t = T.q('#m').textContent; if (/undefined|NaN|\\[object/.test(t) || t.length < 120) bad.push([i, s, t.slice(0, 60)]) };
            await T.go('all'); await T.go(`${ex}-lesson-${i}`); look('guess');
            T.q('[data-a=open]').click(); look('reveal'); T.q('[data-a=stage][data-v="1"]').click(); look('learn');
            T.q('[data-a=stage][data-v="0"]').click(); look('back'); T.q('[data-a=stage][data-v="1"]').click();
            T.q('[data-a=stage][data-v="2"]').click(); look('deeper'); T.q('[data-a=close]').click(); look('close call');
            T.q('[data-a=prove]').click(); look('prove'); const d = T.data(ex, 'L' + i); T.pick(d, good); T.q('[data-a=sub][data-v="1"]').click();
            if (!T.q('#fb').textContent.startsWith(good ? 'Right, and' : 'Not this time')) bad.push([i, 'verdict']);
            T.q('[data-a=ldone]').click(); await T.wait(12) }
          return bad }""", [ex, key])
        check(f"{ex}: {info['lessons']} lessons, every stage, wrong and right", not res, res or "")

        # every module quiz and the hard set, question by question
        for kind in [f"q{m}" for m in range(info["mods"])] + ["x", "mix"]:
            lo = g.evaluate("a => T.practice(...a)", [ex, key, kind, False])
            hi = g.evaluate("a => T.practice(...a)", [ex, key, kind, True])
            ok = not lo["bad"] + hi["bad"] and lo["score"] == "0%" and hi["score"] == "100%" and len(set(hi["seen"])) == len(hi["seen"]) > 0
            check(f"{ex}: {kind}, {len(hi['seen'])} questions, all wrong 0%, all right 100%", ok, lo["bad"] + hi["bad"] or "")
        for kind in ("m1", "m2", "h1"):
            lo = g.evaluate("a => T.mock(...a)", [ex, key, kind, False])
            hi = g.evaluate("a => T.mock(...a)", [ex, key, kind, True])
            n = len(hi["seen"])
            check(f"{ex}: {kind}, {n} questions, all wrong 0%, all right 100%", lo["score"] == "0%" and hi["score"] == "100%" and lo["explained"] == n and hi["explained"] == 0
                  and not lo["bad"] + hi["bad"] and len(set(hi["seen"])) == n and (lo["total"], lo["got"], hi["got"]) == (n, 0, n))

        # builds: the copy buttons give the text that is shown
        bad, copies = [], 0
        for i in range(g.evaluate(f"CERTS.{ex}.BUILDS.length")):
            g.evaluate(f"T.go('{ex}-build-{i}')")
            for j, b in enumerate(g.locator("[data-a=copy]").all()):
                b.click(); g.wait_for_timeout(15); copies += 1
                if g.evaluate("navigator.clipboard.readText()") != g.evaluate(f"CERTS.{ex}.BUILDS[{i}].copy[{j}][1]"): bad.append((i, j))
        check(f"{ex}: {copies} copy buttons in the builds", not bad, bad or "")

        # links: follow every one, and it must open its own screen
        res = g.evaluate("""async ex => { const C = CERTS[ex], todo = [ex + '-home'], seen = new Set(todo), bad = [], out = new Set(); let n = 0;
          while (todo.length) { const h = todo.pop(); if (/start-/.test(h)) { await T.go(h); if (!T.q('h1')) bad.push(h); continue }
            await T.go(h); n++; const t = T.q('#m').textContent;
            if (!h.endsWith('-home') && T.q('.tif')) bad.push([h, 'falls back to the plan']);
            if (/undefined|NaN|\\[object/.test(t)) bad.push([h, 'text']);
            for (const a of T.all('#m a, #sub a')) { const x = a.getAttribute('href'); if (x[0] !== '#') { out.add(x); continue } const y = x.slice(1); if (!seen.has(y)) { seen.add(y); todo.push(y) } } }
          return {bad, n: seen.size, out: [...out]} }""", ex)
        check(f"{ex}: {res['n']} links open the right screen", not res["bad"], res["bad"] or "")
        print("     outside links:", *res["out"])

        # a running mock must survive a lesson question, also when the lesson is left half way
        g.evaluate(f"T.go('{ex}-start-m1')"); g.click("[data-a=drop]"); g.click(".op >> nth=0"); g.click("[data-a=nx]")
        for leave in (False, True):
            g.evaluate(f"T.go('{ex}-lesson-2')")
            for s in ("[data-a=open]", "[data-a=stage][data-v='1']", "[data-a=stage][data-v='2']", "[data-a=close]", "[data-a=prove]", ".op >> nth=0"): g.click(s)
            if not leave:
                g.evaluate(f"T.pick(T.data('{ex}', 'L2'), true)") if g.evaluate(f"CERTS.{ex}.LESSONS[2].q[2]") == 1 else None
                if g.evaluate(f"CERTS.{ex}.LESSONS[2].q[2]") == 1: g.click("[data-a=sub][data-v='1']"); g.click("[data-a=ldone]")
            else: g.reload(); g.wait_for_timeout(150)
            g.evaluate(f"T.go('{ex}-tests')")
            check(f"{ex}: running mock survives a lesson question{' and a reload' if leave else ''}", "Mock 1 is in progress, at question 2" in g.inner_text("main"))
        check(f"{ex}: no script errors", not g.errors, g.errors or "")
        g.context.close()

        # the clock runs out
        g = page(); g.clock.install()
        g.goto(URL + f"#{ex}-start-m1"); g.reload(); g.wait_for_selector("[data-a=drop]"); g.click("[data-a=drop]"); g.click(".op >> nth=0")
        g.clock.fast_forward("02:00:01"); g.clock.run_for(1500)
        check(f"{ex}: the mock ends by itself after 120 minutes", "result" in g.inner_text("h1"), g.inner_text("h1"))
        g.context.close()
    browser.close()

print(f"\n{len(fails)} failed" if fails else "\nAll checks passed")
sys.exit(bool(fails))
