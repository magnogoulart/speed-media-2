import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
import sys, time, tempfile, os, hashlib, shutil, base64, io, wave, json
from playwright.sync_api import sync_playwright
_SRC = os.path.abspath(sys.argv[1]); EXT = tempfile.mkdtemp() + "/speed-media-2"; shutil.copytree(_SRC, EXT)
_m = json.load(open(EXT + "/manifest.json")); _m["permissions"].append("tabs"); json.dump(_m, open(EXT + "/manifest.json", "w"))
buf = io.BytesIO(); w = wave.open(buf, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b"\0\0" * 8000 * 20); w.close()
WAV = "data:audio/wav;base64," + base64.b64encode(buf.getvalue()).decode()
def watch(live):
    cls = "html5-video-player ytp-live" if live else "html5-video-player"
    return f"""<!doctype html><html><body><ytd-app><ytd-watch-flexy><div id="movie_player" class="{cls}" style="width:640px;height:360px"><video id="v" src="{WAV}"></video></div>
<ytd-watch-metadata><div id="owner"><ytd-channel-name><a href="/@canalLive">Canal Live</a></ytd-channel-name></div></ytd-watch-metadata></ytd-watch-flexy></ytd-app></body></html>"""
res = []
def check(n, c, x=""): res.append((n, c)); print(("PASS " if c else "FAIL ") + n, x)
def serve(r):
    u = r.request.url
    if u.startswith("chrome-extension://"): return r.continue_()
    return r.fulfill(status=200, content_type="text/html", body=watch("live=1" in u))
with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path=os.environ.get("CHROME_PATH") or None, headless=True,
        viewport={"width": 1100, "height": 700}, args=[f"--disable-extensions-except={EXT}", f"--load-extension={EXT}", "--headless=new"])
    ctx.route("**/*", serve)
    eid = "".join(chr(ord("a") + int(c, 16)) for c in hashlib.sha256(EXT.encode()).hexdigest()[:32])
    st = ctx.new_page(); st.goto(f"chrome-extension://{eid}/popup.html"); time.sleep(0.5)
    setst = lambda d: (st.evaluate("d => chrome.storage.local.set(d)", d), time.sleep(0.35))
    getst = lambda: st.evaluate("() => chrome.storage.local.get(null)")
    setst({"rate": 2, "channelRates": {"/@canalLive": {"rate": 2.5, "name": "Canal Live"}}})
    rate = lambda pg: pg.evaluate("document.getElementById('v').playbackRate")
    a = ctx.new_page(); a.goto("https://www.youtube.com/watch?v=1&live=1"); time.sleep(0.9)
    check("live abre em 1x (ignora canal 2.5x e padrao 2x)", rate(a) == 1, rate(a))
    a.evaluate("document.getElementById('v').playbackRate = 2"); time.sleep(0.3)
    check("troca automatica (sem clique) volta para 1x", rate(a) == 1, rate(a))
    a.bring_to_front(); a.keyboard.press("Alt+Period"); time.sleep(0.4)
    check("Alt+. na live vai a 1.25x", rate(a) == 1.25, rate(a))
    s = getst()
    check("e nao muda nada salvo", s["rate"] == 2 and s["channelRates"]["/@canalLive"]["rate"] == 2.5, s)
    a.mouse.click(300, 600); a.evaluate("document.getElementById('v').playbackRate = 1.5"); time.sleep(0.3)
    check("troca pelo menu do YouTube (logo apos clique) e respeitada", rate(a) == 1.5, rate(a))
    # popup na aba da live
    pop = ctx.new_page(); pop.set_viewport_size({"width": 300, "height": 560})
    pop.add_init_script("""(() => { const q = chrome.tabs.query.bind(chrome.tabs);
      chrome.tabs.query = (o, cb) => q({url: 'https://www.youtube.com/watch?v=1*'}, cb); })()""")
    pop.goto(f"chrome-extension://{eid}/popup.html"); time.sleep(0.8)
    check("popup avisa que e ao vivo", "Ao vivo" in pop.inner_text("#ctx"), pop.inner_text("#ctx"))
    check("popup mostra a velocidade da live (1,5x)", pop.inner_text("#cur") == "1,5x", pop.inner_text("#cur"))
    check("cartao do canal some na live", not pop.is_visible("#chan"))
    pop.click("#grid button[data-v='1.75']"); time.sleep(0.4)
    check("botao do popup muda so a live", rate(a) == 1.75 and getst()["rate"] == 2, (rate(a), getst()["rate"]))
    pop.close()
    # live termina: classe sai -> volta a regra do canal
    a.evaluate("document.getElementById('movie_player').classList.remove('ytp-live')"); time.sleep(0.4)
    check("ao sair do ao vivo volta a regra do canal (2.5x)", rate(a) == 2.5, rate(a))
    a.evaluate("document.getElementById('movie_player').classList.add('ytp-live')"); time.sleep(0.4)
    check("entrar ao vivo de novo zera para 1x", rate(a) == 1, rate(a))
    # desligando a opcao
    setst({"liveNormal": False}); time.sleep(0.3)
    check("opcao desligada: live usa a velocidade salva", rate(a) == 2.5, rate(a))
    setst({"liveNormal": True})
    check("opcao religada: volta a 1x", rate(a) == 1, rate(a))
    # video normal nao e afetado
    b = ctx.new_page(); b.goto("https://www.youtube.com/watch?v=2"); time.sleep(0.9)
    check("video gravado do canal segue 2.5x", rate(b) == 2.5, rate(b))
    ctx.close()
ok = sum(1 for _, c in res if c); print(f"{ok}/{len(res)} ok", [n for n, c in res if not c])
