"""End-to-end test of the prep app in a real browser.

Setup:  pip install playwright && playwright install chromium
Run:    python tests/test_app.py
Optional: CHROME=/path/to/chrome, SHOTS=/folder/for/screenshots
"""
import functools, http.server, os, pathlib, sys, threading
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = os.environ.get("SHOTS")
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
URL = f"http://127.0.0.1:{server.server_port}/index.html"
EXAMS = {"ccao": ("ccaof-v1", 21, 6, 70), "ccar": ("ccarf-v1", 30, 5, 60), "ccdv": ("ccdvf-v1", 30, 8, 70)}

# Reads the plan that is on the screen: [[date text, [links]], ...]
PLAN = """() => [...document.querySelectorAll('.days li')].slice(0, -1).map(l =>
  [l.querySelector('b').textContent, [...l.querySelectorAll('.chip')].map(c => c.getAttribute('href').replace(/^#cc..-/, ''))])"""
NEED = "() => { const r = JSON.parse(localStorage[KEY]).run; const k = r.list[r.i].k, C = CERTS[ID]; return ({L: C.LESSONS.map(l => [l.m, ...l.q]), Q: C.QUIZ, A: C.MOCK1, B: C.MOCK2, H: C.HARD})[k[0]][+k.slice(1)][3] }"

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("CHROME") or None)

    def page(**kw):
        ctx = browser.new_context(viewport=kw.pop("viewport", {"width": 1100, "height": 850}), **kw)
        ctx.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
        g = ctx.new_page()
        g.errors = []
        g.on("pageerror", lambda e: g.errors.append(str(e)))
        return g

    def go(g, h):
        g.evaluate(f"location.hash = '{h}'")
        g.wait_for_timeout(40)

    # 1 Planner: any period must contain every step once, in order
    for ex, (key, lessons, mods, n) in EXAMS.items():
        g = page()
        g.goto(URL + f"#{ex}-home")
        total = lessons + 2 * mods + 8
        bad, loads = [], {}
        for days in [1, 2, 3, 4, 5, 6, 7, 9, 10, 14, 15, 21, 30, 45, 60, 61, 90, 180, 365]:
            g.fill("#p0", "2027-01-04")
            g.fill("#p1", g.evaluate(f"(() => {{ const d = new Date(2027, 0, 4 + {days}); return [d.getFullYear(), String(d.getMonth() + 1).padStart(2, '0'), String(d.getDate()).padStart(2, '0')].join('-') }})()"))
            g.click("[data-a=period]")
            rows = g.evaluate(PLAN)
            real = [x for _, l in rows for x in l if l != ["revise", "start-fix"]]
            learn = [x for x in real if x.startswith("lesson-")]
            mocks = [i for i, (_, l) in enumerate(rows) if "start-m1" in l or "start-m2" in l]
            text = g.inner_text("#pm")
            loads[days] = text.split("up to")[-1].split(" a day")[0].split(" on ")[0].strip() if "up to" in text else text
            if len(rows) != days: bad.append((days, "rows", len(rows)))
            if len(real) != total or len(set(real)) != total: bad.append((days, "steps", len(real), total))
            if learn != [f"lesson-{i}" for i in range(lessons)]: bad.append((days, "order"))
            if days >= 3 and len(set(mocks)) != 2: bad.append((days, "both mocks in one day"))
            if real[-3:] != ["revise", "sheet", "logistics"]: bad.append((days, "end", real[-3:]))
        check(f"{ex}: 19 periods from 1 to 365 days", not bad, bad or f"1 day {loads[1]} | 5 days {loads[5]} | 14 days {loads[14]} | 60 days {loads[60]}")

        # 2 Wrong input is refused, and the old plan stays
        before = g.evaluate(f"localStorage['{key}']")
        g.fill("#p1", "2027-01-01"); g.click("[data-a=period]")
        check(f"{ex}: end before start is refused", "must be after" in g.inner_text("#pm") and before == g.evaluate(f"localStorage['{key}']"))
        g.fill("#p1", ""); g.click("[data-a=period]")
        check(f"{ex}: empty date is refused", "both dates" in g.inner_text("#pm"))
        go(g, f"{ex}-learn"); go(g, f"{ex}-home")
        g.click("[data-a=span][data-v='14']")
        check(f"{ex}: 2-week button", "14 study days" in g.inner_text("#pm") and len(g.evaluate(PLAN)) == 14)
        g.reload(); g.wait_for_timeout(150)
        check(f"{ex}: period survives a reload", len(g.evaluate(PLAN)) == 14)
        check(f"{ex}: no script errors in planner", not g.errors, g.errors)
        g.context.close()

    # 3 Complete run through each exam, all in one browser, to prove that they do not mix
    g = page()
    g.goto(URL)
    g.wait_for_timeout(150)
    check("start page lists three exams", g.locator(".hub section").count() == 3)
    check("overlap warning is shown only for overlapping periods", ("overlap" in g.inner_text("main")) == g.evaluate(
        "(() => { const a = Object.values(CERTS).map(c => [c.start, c.exam]); const t = new Date().toISOString().slice(0, 10); return a.some((x, i) => a.some((y, j) => j > i && x[0] < y[1] && y[0] < x[1] && x[1] >= t && y[1] >= t)) })()"))

    def need(ex):
        return g.evaluate(NEED.replace("KEY", f"'{EXAMS[ex][0]}'").replace("ID", f"'{ex}'"))

    def answer(ex, count=None):
        for j in range(count or need(ex)):
            g.click(f"[data-a=pick][data-v='{j}']")

    def practice(ex, h):
        go(g, f"{ex}-{h}")
        while g.query_selector("[data-a=sub]"):
            answer(ex)
            g.click("[data-a=sub][data-v='1']")
            g.click("[data-a=nx]")
            g.wait_for_timeout(8)
        return g.inner_text(".big")

    for ex, (key, lessons, mods, n) in EXAMS.items():
        state = lambda: g.evaluate(f"JSON.parse(localStorage['{key}'])")
        others = {k: g.evaluate(f"localStorage['{k}'] || null") for k, *_ in EXAMS.values() if k != key}
        for i in range(lessons):
            go(g, f"{ex}-lesson-{i}")
            g.click("[data-a=open]"); g.click("[data-a=stage][data-v='1']")
            if i == 0: g.fill("#own", f"own words {ex} <b>")
            g.click("[data-a=stage][data-v='2']"); g.click("[data-a=close]"); g.click("[data-a=prove]")
            count = g.evaluate(f"CERTS.{ex}.LESSONS[{i}].q[2]")
            if i == 1:
                for j in range(1, 1 + count): g.click(f"[data-a=pick][data-v='{j}']")
                g.click("[data-a=sub][data-v='1']"); g.click("[data-a=why]")
            else:
                answer(ex, count); g.click("[data-a=sub][data-v='1']")
            g.click("[data-a=ldone]"); g.wait_for_timeout(8)
        check(f"{ex}: {lessons} lessons", sum(k[0] == "l" for k in state()["done"]) == lessons)
        check(f"{ex}: a confident mistake is remembered", "L1" in state()["miss"])
        check(f"{ex}: module quizzes", all(practice(ex, f"start-q{m}") == "100%" for m in range(mods)))
        check(f"{ex}: mixed review and hard set", practice(ex, "start-mix") == "100%" and practice(ex, "start-x") == "100%")
        for m in ("m1", "m2"):
            go(g, f"{ex}-start-{m}"); g.click("[data-a=drop]")
            if ex == "ccar": assert "Scenario:" in g.inner_text("main")
            for i in range(n):
                if i % 4: answer(ex)
                if i < n - 1: g.click("[data-a=nx]")
            if m == "m1":
                if SHOTS: g.screenshot(path=f"{SHOTS}/{ex}_mock.png")
                g.reload(); g.wait_for_timeout(200)
                go(g, "all")
                check(f"{ex}: start page offers the running mock", "Continue Mock 1" in g.inner_text("main"))
                go(g, f"{ex}-start-m1")
                check(f"{ex}: mock resumes after reload and leaving", f"question {n} of {n}" in g.inner_text("h1"))
            g.click("summary:has-text('All questions')"); g.click("[data-a=fin]"); g.click("[data-a=fin]"); g.wait_for_timeout(60)
            want = f"{round(100 * (n - -(-n // 4)) / n)}%"
            check(f"{ex}: {m} with {n} questions is marked correctly", g.inner_text(".big") == want, want)
            if m == "m1": check(f"{ex}: fix my misses", practice(ex, "start-fix") == "100%")
        go(g, f"{ex}-start-h1"); g.click("[data-a=drop]")
        check(f"{ex}: half mock", f"of {n // 2}" in g.inner_text("h1"))
        g.click("summary:has-text('All questions')"); g.click("[data-a=fin]"); g.click("[data-a=fin]")
        for m in range(mods):
            go(g, f"{ex}-build-{m}")
            for box in g.locator(".ck input").all(): box.check()
        check(f"{ex}: {mods} builds", all(f"b{m}" in state()["done"] for m in range(mods)))
        # cards: make all of them due, rate one "again", the rest "had it"
        go(g, f"{ex}-revise"); g.click("[data-a=all]")
        seen = 0
        while g.query_selector("[data-a=flip]") and seen < 99:
            g.click("[data-a=flip]"); g.click(f"[data-a=card][data-v='{0 if seen == 0 else 1}']"); seen += 1
        check(f"{ex}: flashcards", seen == lessons + 1 and state()["done"].get("cards") == 1, seen)
        go(g, f"{ex}-sheet"); g.click("[data-a=tick]"); g.wait_for_timeout(40)
        go(g, f"{ex}-logistics")
        for box in g.locator(".ck input").all(): box.check()
        go(g, f"{ex}-home")
        check(f"{ex}: plan complete", "Everything on the plan is done" in g.inner_text("main"))
        check(f"{ex}: other exams untouched", all(g.evaluate(f"localStorage['{k}'] || null") == v for k, v in others.items()))
    check("own words stay separate", all(f"own words {ex}" in g.evaluate(f"JSON.parse(localStorage['{k[0]}']).own[0]") for ex, k in EXAMS.items()))
    check("no script errors in the full run", not g.errors, g.errors)
    g.context.close()

    # 4 A new period halfway: finished steps leave the plan, the rest is spread again.
    # Unfinished builds and quizzes of earlier modules come before the next lesson.
    g = page()
    g.clock.install(time="2026-12-19T10:00:00")
    done = {f"l{i}": 1 for i in range(8)}
    g.goto(URL); g.evaluate("d => localStorage['ccaof-v1'] = JSON.stringify({done: d, start: '2026-12-17', exam: '2026-12-24', own: {0: 'mine'}})", done)
    g.goto(URL + "#ccao-home"); g.reload(); g.wait_for_timeout(200)
    check("today is marked", g.locator(".days .now").count() == 1 and "Sat" in g.inner_text(".days .now b"))
    g.click("[data-a=rest]")
    rows = g.evaluate(PLAN); left = [x for _, l in rows for x in l]
    check("spread what is left", len(rows) == 5 and "lesson-0" not in left and left[:5] == ["build-0", "start-q0", "build-1", "start-q1", "lesson-8"] and len(left) == 41 - 8, (len(rows), len(left)))
    check("progress and notes are kept", g.evaluate("JSON.parse(localStorage['ccaof-v1']).own[0]") == "mine" and "8 finished items" in g.inner_text("main"))
    # progress saved by the earlier single-exam developer app has an exam date but no first day
    g.evaluate("localStorage['ccdvf-v1'] = JSON.stringify({done: {l0: 1}, exam: '2027-01-06'})")
    g.goto(URL + "#ccdv-home"); g.reload(); g.wait_for_timeout(200)
    check("old saved progress still loads", g.input_value("#p0") == "2027-01-01" and g.input_value("#p1") == "2027-01-06" and "Done: Messages" in g.inner_text("main"))
    check("no script errors after changes", not g.errors, g.errors)
    g.context.close()

    g = page()
    g.clock.install(time="2027-03-01T10:00:00")
    g.goto(URL + "#ccar-home"); g.wait_for_timeout(200)
    check("a first visit after the default dates starts today", g.input_value("#p0") == "2027-03-01" and g.input_value("#p1") == "2027-03-06")
    g.context.close()

    # 5 Phone width, dark and light: nothing wider than the screen
    wide = []
    for scheme in ("dark", "light"):
        g = page(viewport={"width": 360, "height": 780}, color_scheme=scheme)
        g.goto(URL); g.wait_for_timeout(150)
        if SHOTS: g.screenshot(path=f"{SHOTS}/phone_hub_{scheme}.png")
        for h in ["all"] + [f"{ex}-{v}" for ex in EXAMS for v in ("home", "learn", "lesson-5", "build-1", "tests", "sheet", "logistics", "start-q0", "start-m1")]:
            go(g, h)
            w = g.evaluate("document.documentElement.scrollWidth")
            if w > 360: wide.append((h, w))
            if SHOTS and h == "ccdv-home": g.screenshot(path=f"{SHOTS}/phone_home_{scheme}.png")
        g.context.close()
    check("fits a phone", not wide, wide)

    if SHOTS:
        g = page()
        g.goto(URL); g.wait_for_timeout(150); g.screenshot(path=f"{SHOTS}/hub.png", full_page=True)
        go(g, "ccdv-home"); g.screenshot(path=f"{SHOTS}/plan5.png", full_page=True)
        g.click("[data-a=span][data-v='30']"); g.screenshot(path=f"{SHOTS}/plan30.png", full_page=True)
    browser.close()

print(f"\n{len(fails)} failed" if fails else "\nAll checks passed")
sys.exit(bool(fails))
