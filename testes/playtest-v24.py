import os, json
from playwright.sync_api import sync_playwright

SRC = "file:///home/hatch/workspace/estilo-rush/estilo-rush-simulador.html?debug=1"
OUT = "/home/hatch/workspace/estilo-rush/testes"
R = {}

def solve(page):
    page.evaluate("""() => { const m = window.__ER__.matchRef;
      m.player = {...m.target}; }""")
    page.wait_for_timeout(60)
    page.click("#btn-bell", force=True)

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.path.expanduser(
        "~/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"))
    ctx = browser.new_context(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(SRC); page.wait_for_timeout(900)
    page.screenshot(path=f"{OUT}/30-lobby-limpo-390.png")
    R["lobby_first"] = page.evaluate("""() => {
      const b = document.getElementById('btn-start').getBoundingClientRect();
      return {startBottom: Math.round(b.bottom), vh: innerHeight,
        modes: [...document.querySelectorAll('.mode-card')].map(x=>x.dataset.mode),
        hasLevelCard: !!document.querySelector('.level-card'),
        hasShopBtn: !!document.getElementById('btn-shop'),
        summary: document.getElementById('mode-summary-text').textContent,
        version: document.querySelector('.version-line').textContent.trim()};
    }""")
    # mode summary opens settings at difficulty
    page.click("#mode-summary"); page.wait_for_timeout(500)
    page.screenshot(path=f"{OUT}/31-ajustes-partida.png")
    R["settings_sections"] = page.evaluate(
        "() => [...document.querySelectorAll('.set-section')].map(x=>x.textContent)")
    R["difficulty_open"] = page.evaluate("""() => {
      const b = document.querySelector('[data-row-name="Dificuldade do bot"]');
      return b && b.getAttribute('aria-expanded'); }""")
    page.locator("#settings-rows button", has_text="Fácil 🐢").first.click(); page.wait_for_timeout(300)
    R["difficulty_applied"] = page.evaluate("() => window.__ER__.state().S.config.difficulty")
    # meta + theme + font + sound rows
    page.click('[data-row-name="Meta de pontos (bot e P2P)"]'); page.wait_for_timeout(200)
    page.locator("#settings-rows button", has_text="3 pts").first.click(); page.wait_for_timeout(200)
    page.click('[data-row-name="Tema do aplicativo"]'); page.wait_for_timeout(200)
    page.locator("#settings-rows button", has_text="☀️ Claro").first.click(); page.wait_for_timeout(200)
    R["light_theme"] = page.evaluate("() => document.documentElement.dataset.appTheme")
    page.locator("#settings-rows button", has_text="🌙 Escuro").first.click(); page.wait_for_timeout(200)
    page.click('[data-row-name="Tamanho da fonte"]'); page.wait_for_timeout(200)
    page.locator("#settings-rows button", has_text="Grande").first.click(); page.wait_for_timeout(200)
    R["font"] = page.evaluate("() => document.documentElement.dataset.font")
    page.locator("#settings-rows button", has_text="Média").first.click(); page.wait_for_timeout(200)
    # stats plural: seed 1 acerto
    page.evaluate("() => window.__ER__.setCorrect(1)")
    page.evaluate("() => document.querySelector('#modal-settings [data-close]').click()")
    page.wait_for_timeout(300)
    page.click("#btn-open-settings"); page.wait_for_timeout(400)
    page.screenshot(path=f"{OUT}/32-ajustes-estatisticas.png")
    R["stats_rows"] = page.evaluate("""() => [...document.querySelectorAll('#settings-rows .set-row')]
      .map(b=>b.innerText.replace(/\\n/g,' · '))""")
    # shop via settings
    page.click('[data-row-name="Loja do ateliê"]'); page.wait_for_timeout(400)
    R["shop_open"] = page.evaluate("() => !document.getElementById('modal-shop').classList.contains('hidden')")
    page.evaluate("() => document.querySelector('#modal-shop [data-close]').click()")
    page.wait_for_timeout(300)
    R["summary_after_diff"] = page.evaluate("() => document.getElementById('mode-summary-text').textContent")

    # ---- Agilidade livre ----
    page.click('[data-mode="livre"]'); page.wait_for_timeout(300)
    R["livre_summary"] = page.evaluate("() => document.getElementById('mode-summary-text').textContent")
    R["livre_start_text"] = page.evaluate("() => document.getElementById('btn-start').textContent")
    page.click("#btn-start"); page.wait_for_timeout(600)
    page.screenshot(path=f"{OUT}/33-agilidade-livre.png")
    R["livre_hud"] = page.evaluate("""() => ({
      cap: document.getElementById('game-target-cap').textContent,
      opp: document.getElementById('opp-bar-name').textContent,
      pill: !document.getElementById('free-stats-pill').classList.contains('hidden'),
      endBtn: !document.getElementById('btn-end-free').classList.contains('hidden')})""")
    # wrong bell: no freeze
    page.evaluate("""() => { const m = window.__ER__.matchRef;
      m.player = {...m.player, stencil: m.garments.find(g=>g!==m.target.stencil)}; }""")
    page.click("#btn-bell", force=True); page.wait_for_timeout(250)
    R["livre_wrong"] = page.evaluate("""() => { const m = window.__ER__.matchRef;
      return {errors: m.free.errors, frozen: performance.now() < m.frozenUntil,
        acc: document.getElementById('free-acc').textContent,
        scoreOpp: document.getElementById('game-score-opp').textContent}; }""")
    for i in range(6):
        solve(page); page.wait_for_timeout(1150)
    R["livre_after6"] = page.evaluate("""() => { const m = window.__ER__.matchRef;
      return {times: m.free.times.length, avg: document.getElementById('free-avg').textContent,
        acc: document.getElementById('free-acc').textContent, round: m.round}; }""")
    page.click("#btn-end-free"); page.wait_for_timeout(400)
    R["livre_confirm"] = page.evaluate("() => document.getElementById('confirm-text').textContent")
    page.click("#btn-confirm-yes"); page.wait_for_timeout(600)
    page.screenshot(path=f"{OUT}/34-resumo-livre.png")
    R["livre_summary_screen"] = page.evaluate("""() => ({
      title: document.getElementById('summary-title').textContent,
      sub: document.getElementById('summary-subtitle').textContent,
      grid: document.getElementById('summary-grid').innerText.replace(/\\n/g,' · '),
      rematch: document.getElementById('btn-rematch').textContent,
      saved: window.__ER__.state().S.stats.livre})""")
    page.click("#btn-summary-lobby"); page.wait_for_timeout(400)
    R["livre_lobby_summary"] = page.evaluate("() => document.getElementById('mode-summary-text').textContent")

    # ---- regressão bot (meta 3) ----
    page.click('[data-mode="bot"]'); page.wait_for_timeout(200)
    page.click("#btn-start"); page.wait_for_timeout(600)
    for i in range(3):
        solve(page); page.wait_for_timeout(1150)
    R["bot_summary"] = page.evaluate("() => document.getElementById('summary-title').textContent")
    page.click("#btn-summary-lobby"); page.wait_for_timeout(400)

    # ---- contrarrelógio ----
    page.click('[data-mode="solo"]'); page.wait_for_timeout(200)
    page.click("#btn-start"); page.wait_for_timeout(600)
    for i in range(10):
        solve(page); page.wait_for_timeout(1150)
    R["solo_summary"] = page.evaluate("() => document.getElementById('summary-title').textContent")
    page.click("#btn-summary-lobby"); page.wait_for_timeout(400)

    # ---- desafio do dia ----
    page.click('[data-mode="daily"]'); page.wait_for_timeout(200)
    page.click("#btn-start"); page.wait_for_timeout(600)
    for i in range(5):
        solve(page); page.wait_for_timeout(1150)
    R["daily_summary"] = page.evaluate("() => document.getElementById('summary-title').textContent")
    page.click("#btn-summary-lobby"); page.wait_for_timeout(400)

    # ---- tutorial ----
    page.click("#btn-howto"); page.wait_for_timeout(300)
    page.click("#btn-start-tutorial"); page.wait_for_timeout(600)
    page.click('.garment-btn[data-stencil="sweater"]', force=True); page.wait_for_timeout(300)
    page.evaluate("() => { const m=window.__ER__.matchRef; m.player.row=m.target.row; m.player.col=m.target.col; }")
    page.click('.garment-btn[data-stencil="sweater"]', force=True); page.wait_for_timeout(250)
    page.click("#btn-rotate", force=True); page.wait_for_timeout(250)
    R["tutorial_step"] = page.evaluate("() => document.getElementById('tutorial-step').textContent")
    page.click("#btn-bell", force=True); page.wait_for_timeout(2600)
    R["tutorial_done_back_lobby"] = page.evaluate(
        "() => !document.getElementById('screen-lobby').classList.contains('hidden')")

    # ---- P2P painel ----
    page.click('[data-mode="p2p"]'); page.wait_for_timeout(2500)
    page.screenshot(path=f"{OUT}/35-lobby-p2p.png")
    R["p2p"] = page.evaluate("""() => ({
      panel: !document.getElementById('mode-extra-p2p').classList.contains('hidden'),
      startDisabled: document.getElementById('btn-start').disabled,
      status: document.getElementById('p2p-status').textContent,
      turn: window.__ER__.turnState()})""")
    R["page_errors"] = errs
    ctx.close()

    # ---- 320px retorno ----
    ctx = browser.new_context(viewport={"width":320,"height":568}, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    page.goto(SRC); page.wait_for_timeout(900)
    page.screenshot(path=f"{OUT}/36-lobby-320.png")
    R["lobby_320"] = page.evaluate("""() => {
      const b = document.getElementById('btn-start').getBoundingClientRect();
      return {startBottom: Math.round(b.bottom), vh: innerHeight,
        overflowX: document.documentElement.scrollWidth > innerWidth,
        descs: [...document.querySelectorAll('.mode-desc')].map(d=>d.textContent)}; }""")
    ctx.close()
    browser.close()

print(json.dumps(R, ensure_ascii=False, indent=2))
