import os, json, urllib.request
from playwright.sync_api import sync_playwright

WORKER = "https://estilo-rush-turn.catequeseemcancao.workers.dev/ice-servers"
SRC = "file:///home/hatch/workspace/estilo-rush/estilo-rush-simulador.html?debug=1&relay=1"
R = {}

# credencial real do Worker (via rede do ambiente; origem ausente = curl)
import subprocess
cred = json.loads(subprocess.check_output(
    ["curl", "-s", "-m", "20", "-H", "Origin: https://ederdandan.github.io", WORKER]))
R["worker_ttl"] = cred.get("ttl")
R["worker_urls"] = [u for s in cred["iceServers"] for u in (s["urls"] if isinstance(s["urls"], list) else [s["urls"]])]

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.path.expanduser(
        "~/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"))
    ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    page = ctx.new_page(); errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    # origem file:// nao e a do jogo: entrega a resposta real do Worker via interceptacao
    page.route(WORKER, lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(cred)))
    page.goto(SRC); page.wait_for_timeout(800)
    page.click("[data-mode='p2p']"); page.wait_for_timeout(1500)
    R["turn_state"] = page.evaluate("() => window.__ER__.turnState()")
    R["ice_config"] = page.evaluate("""() => { const c = window.__ER__.iceConfig().config;
        return {policy: c.iceTransportPolicy || 'all',
                urls: c.iceServers.flatMap(s => Array.isArray(s.urls) ? s.urls : [s.urls])}; }""")
    # alocacao relay de verdade (UDP/TCP/TLS conforme a rede do ambiente deixar)
    R["ice_relay"] = page.evaluate("""async (servers) => {
        const pc = new RTCPeerConnection({iceServers: servers, iceTransportPolicy: 'relay'});
        const cands = [];
        pc.onicecandidate = e => { if (e.candidate) cands.push(e.candidate.candidate); };
        pc.createDataChannel('t');
        await pc.setLocalDescription(await pc.createOffer());
        await new Promise(res => { const t = setTimeout(res, 12000);
            pc.onicegatheringstatechange = () => { if (pc.iceGatheringState === 'complete') { clearTimeout(t); res(); } }; });
        pc.close();
        return {total: cands.length,
                relay: cands.filter(c => c.includes(' typ relay')).length,
                sample: cands.map(c => c.split(' ').slice(0,8).join(' ')).slice(0,4)};
    }""", cred["iceServers"])
    R["errors"] = errs
    b.close()
print(json.dumps(R, ensure_ascii=False, indent=2))
