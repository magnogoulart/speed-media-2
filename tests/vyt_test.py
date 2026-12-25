import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
import sys, time, tempfile, base64, struct, io, wave
from playwright.sync_api import sync_playwright
EXT = sys.argv[1]
buf = io.BytesIO(); w = wave.open(buf, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
w.writeframes(b"\0\0" * 8000); w.close()
WAV = "data:audio/wav;base64," + base64.b64encode(buf.getvalue()).decode()
PAGE = f"""<!doctype html><html><body><video id="v" src="{WAV}"></video>
<script>window.addNew = () => {{ const a = document.createElement('audio'); a.id = 'a2'; a.src = '{WAV}'; document.body.appendChild(a); }}</script></body></html>"""
res = []
def check(n, c, x=""): res.append((n, c)); print(("PASS " if c else "FAIL ") + n, x)
with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path=os.environ.get("CHROME_PATH") or None, headless=True,
        args=[f"--disable-extensions-except={EXT}", f"--load-extension={EXT}", "--headless=new", "--autoplay-policy=no-user-gesture-required"])
    ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith("chrome-extension://")
              else r.fulfill(status=200, content_type="text/html", body=PAGE))
    pg = ctx.new_page(); pg.goto("https://www.youtube.com/watch?v=x"); time.sleep(0.8)
    # descobre o id da extensao pela pagina de extensoes nao e possivel em headless; usa o popup via lista de targets
    check("sem service worker (nada em segundo plano)", len(ctx.service_workers) == 0, len(ctx.service_workers))
    rate = lambda sel="#v": pg.evaluate(f"document.querySelector('{sel}').playbackRate")
    check("comeca em 1x", rate() == 1)
    pg.keyboard.press("Alt+Period"); time.sleep(0.3)
    check("Alt+. sobe para 1.25x", rate() == 1.25, rate())
    for _ in range(3): pg.keyboard.press("Alt+Period"); time.sleep(0.15)
    check("Alt+. tres vezes chega a 2x", rate() == 2, rate())
    pg.evaluate("document.getElementById('v').playbackRate = 1"); time.sleep(0.2)
    check("YouTube tentando voltar para 1x e corrigido", rate() == 2, rate())
    pg.evaluate("addNew()"); time.sleep(0.6)
    check("nova midia (troca de faixa) entra na velocidade", rate("#a2") == 2, rate("#a2"))
    for _ in range(5): pg.keyboard.press("Alt+Period"); time.sleep(0.15)
    check("teto em 4x", rate() == 4, rate())
    check("aviso na tela mostra 4x", pg.evaluate("[...document.documentElement.children].some(e => e.textContent === '4x')"))
    pg.keyboard.press("Alt+Comma"); time.sleep(0.2)
    check("Alt+, desce para 3.5x", rate() == 3.5, rate())
    pg.keyboard.press("Alt+0"); time.sleep(0.2)
    check("Alt+0 volta para 1x", rate() == 1 and rate("#a2") == 1)
    pg.keyboard.press("Alt+Period"); pg.keyboard.press("Alt+Period"); time.sleep(0.3)
    m = ctx.new_page(); m.goto("https://music.youtube.com/watch?v=y"); time.sleep(0.8)
    check("YouTube Music tem velocidade propria (fica 1x)", m.evaluate("document.getElementById('v').playbackRate") == 1)
    o = ctx.new_page(); o.goto("https://outro.site.test/"); time.sleep(0.6)
    check("outros sites intocados", o.evaluate("document.getElementById('v').playbackRate") == 1)
    # popup: pega o id pelo chrome-extension de qualquer recurso carregado
    ext_id = None
    for t in ctx.pages: pass
    import json, re, os
    prefs = os.path.join(ctx.pages[0].context._impl_obj._options.get("userDataDir", ""), "") if False else None
    o.close(); m.close(); ctx.close()
f = [n for n, c in res if not c]; print(f"\n{len(res)-len(f)}/{len(res)} ok", f)
