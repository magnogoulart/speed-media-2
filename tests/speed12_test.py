import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
import sys, time, tempfile, os, hashlib, shutil, base64, io, wave
from playwright.sync_api import sync_playwright
import json
_SRC = os.path.abspath(sys.argv[1]); EXT = tempfile.mkdtemp() + "/speed-media-2"; shutil.copytree(_SRC, EXT)
_m = json.load(open(EXT + "/manifest.json")); _m["permissions"].append("tabs"); json.dump(_m, open(EXT + "/manifest.json", "w"))  # so para o teste achar a aba
buf = io.BytesIO(); w = wave.open(buf, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b"\0\0" * 8000 * 20); w.close()
WAV = "data:audio/wav;base64," + base64.b64encode(buf.getvalue()).decode()
def watch(ch):
    return f"""<!doctype html><html><body><ytd-app><ytd-watch-flexy><div id="movie_player" style="width:640px;height:360px"><video id="v" src="{WAV}"></video></div>
<div id="secondary"><div id="related">relacionados</div><div id="playlist">playlist</div></div>
<ytd-watch-metadata><div id="owner"><ytd-channel-name><a href="/{ch}">Canal {ch}</a></ytd-channel-name></div></ytd-watch-metadata>
<ytd-comments id="comments">comentarios</ytd-comments></ytd-watch-flexy></ytd-app></body></html>"""
HOME = """<!doctype html><html><body><ytd-browse page-subtype="home"><div id="chips-wrapper">chips</div><ytd-rich-grid-renderer id="feed">feed</ytd-rich-grid-renderer></ytd-browse></body></html>"""
res = []
def check(n, c, x=""): res.append((n, c)); print(("PASS " if c else "FAIL ") + n, x)
def serve(r):
    u = r.request.url
    if u.startswith("chrome-extension://"): return r.continue_()
    if "@canalA" in u: return r.fulfill(status=200, content_type="text/html", body=watch("@canalA"))
    if "@canalB" in u: return r.fulfill(status=200, content_type="text/html", body=watch("@canalB"))
    return r.fulfill(status=200, content_type="text/html", body=HOME)
with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path=os.environ.get("CHROME_PATH") or None, headless=True,
        viewport={"width": 1100, "height": 700}, args=[f"--disable-extensions-except={EXT}", f"--load-extension={EXT}", "--headless=new"])
    ctx.route("**/*", serve)
    eid = "".join(chr(ord("a") + int(c, 16)) for c in hashlib.sha256(EXT.encode()).hexdigest()[:32])
    st = ctx.new_page(); st.goto(f"chrome-extension://{eid}/popup.html"); time.sleep(0.5)
    setst = lambda d: (st.evaluate("d => chrome.storage.local.set(d)", d), time.sleep(0.35))
    getst = lambda: st.evaluate("() => chrome.storage.local.get(null)")
    setst({"rate": 1.5})
    a = ctx.new_page(); a.goto("https://www.youtube.com/watch?v=1&c=@canalA"); time.sleep(0.8)
    rate = lambda pg: pg.evaluate("document.getElementById('v').playbackRate")
    check("sem regra: usa o padrao 1.5x", rate(a) == 1.5)
    setst({"channelRates": {"/@canalA": {"rate": 2.5, "name": "Canal A"}}})
    check("regra do canal A aplica 2.5x", rate(a) == 2.5, rate(a))
    b = ctx.new_page(); b.goto("https://www.youtube.com/watch?v=2&c=@canalB"); time.sleep(0.8)
    check("canal B continua no padrao", rate(b) == 1.5)
    a.bring_to_front(); a.keyboard.press("Alt+Period"); time.sleep(0.4)
    s = getst()
    check("atalho no canal A atualiza a regra do canal", s["channelRates"]["/@canalA"]["rate"] == 3 and s["rate"] == 1.5, s["channelRates"])
    a.keyboard.press("Alt+Shift+Comma"); time.sleep(0.3)
    check("Alt+Shift+, tira 0,1x", rate(a) == 2.9, rate(a))
    b.bring_to_front(); b.keyboard.press("Alt+0"); time.sleep(0.3)
    check("Alt+0 vai para 1x", rate(b) == 1)
    b.keyboard.press("Alt+0"); time.sleep(0.3)
    check("Alt+0 de novo volta para a ultima (1.5x)", rate(b) == 1.5, rate(b))
    b.keyboard.down("Alt"); b.keyboard.down("KeyB"); time.sleep(0.3)
    check("segurar Alt+B dobra (3x)", rate(b) == 3, rate(b))
    b.keyboard.up("KeyB"); b.keyboard.up("Alt"); time.sleep(0.3)
    check("soltar volta para 1.5x", rate(b) == 1.5)
    check("boost nao altera o salvo", getst()["rate"] == 1.5)
    b.keyboard.press("Alt+KeyL"); time.sleep(0.2)
    check("Alt+L liga repetir", b.evaluate("document.getElementById('v').loop") is True)
    disp = lambda pg, sel: pg.evaluate("s => getComputedStyle(document.querySelector(s)).display", sel)
    setst({"noRelated": True, "noComments": True, "noFeed": True})
    check("sem distracoes: relacionados e comentarios ocultos", disp(b, "#related") == "none" and disp(b, "ytd-comments") == "none")
    check("sem distracoes: playlist continua", disp(b, "#playlist") != "none")
    h = ctx.new_page(); h.goto("https://www.youtube.com/"); time.sleep(0.6)
    check("sem distracoes: feed inicial oculto", disp(h, "#feed") == "none" and disp(h, "#chips-wrapper") == "none")
    h.close()

    # popup com o contexto da aba do canal A
    pop = ctx.new_page(); pop.set_viewport_size({"width": 300, "height": 560})
    pop.add_init_script("""(() => { const q = chrome.tabs.query.bind(chrome.tabs);
      chrome.tabs.query = (o, cb) => q({url: 'https://www.youtube.com/watch?v=1*'}, cb); })()""")
    pop.goto(f"chrome-extension://{eid}/popup.html"); time.sleep(0.8)
    check("popup mostra o canal e a regra", pop.is_visible("#chan") and "Canal" in pop.inner_text("#chanName") and pop.is_visible("#chanForget"), pop.inner_text("#ctx"))
    # segurar para confirmar: clique rapido nao apaga
    pop.click("#chanForget"); time.sleep(0.3)
    check("clique rapido NAO esquece o canal", "/@canalA" in getst()["channelRates"])
    bx = pop.locator("#chanForget").bounding_box(); pop.mouse.move(bx["x"] + 20, bx["y"] + 10)
    pop.mouse.down(); time.sleep(0.85); pop.mouse.up(); time.sleep(0.4)
    check("segurar 0,65 s esquece o canal", "/@canalA" not in getst()["channelRates"])
    check("botao Lembrar aparece de novo", pop.is_visible("#chanSave"))
    # ima
    bx = pop.locator("#chanSave").bounding_box()
    pop.mouse.move(bx["x"] + bx["width"] + 20, bx["y"] + bx["height"] / 2); time.sleep(0.3)
    tr = pop.evaluate("document.getElementById('chanSave').style.translate")
    check("ima puxa sutilmente (ate 4px)", tr != "" and all(abs(float(v.replace('px',''))) <= 4 for v in tr.split()), tr)
    pop.click("#chanSave"); time.sleep(0.3)
    check("Lembrar salva o canal com a velocidade atual", getst()["channelRates"]["/@canalA"]["rate"] == 1.5, getst()["channelRates"])
    # balao com peso
    fine = pop.locator("#fine").bounding_box()
    pop.mouse.move(fine["x"] + 30, fine["y"] + fine["height"]/2); pop.mouse.down()
    angs = []
    for i in range(8):
        pop.mouse.move(fine["x"] + 30 + i*20, fine["y"] + fine["height"]/2); time.sleep(0.016)
        angs.append(pop.evaluate("document.querySelector('.fx-balloon').style.transform"))
    shown = pop.evaluate("document.querySelector('.fx-balloon').classList.contains('fx-show')")
    pop.mouse.up(); time.sleep(0.9)
    import re
    vals = [float(re.findall(r'-?[\d.]+', a)[0]) for a in angs if a]
    final = pop.evaluate("document.querySelector('.fx-balloon').style.transform")
    check("balao aparece ao arrastar", shown)
    check("balao inclina ao arrastar e volta ao prumo", min(vals) < -2 and abs(float(re.findall(r'-?[\d.]+', final)[0])) < 0.5, (vals[-3:], final))
    check("ajuste fino muda a velocidade", getst()["channelRates"]["/@canalA"]["rate"] != 1.5)
    # abas
    pop.click("#tabs button[data-v='opts']"); time.sleep(0.35)
    ind = pop.evaluate("(() => { const i = document.querySelector('#tabs .fx-ind'); const b = document.querySelector('#tabs button.on'); return [i.offsetLeft, b.offsetLeft, b.dataset.v]; })()")
    check("aba deslizante vai para YouTube", ind[2] == "opts" and abs(ind[0] - ind[1]) <= 1 and pop.is_visible("#p-opts"), ind)
    pop.select_option("#musicRate", "0.75"); time.sleep(0.3)
    check("padrao do Music configuravel", getst()["musicRate"] == 0.75)
    pop.click("#tabs button[data-v='channels']"); time.sleep(0.3)
    check("aba Canais lista o canal salvo", "Canal" in pop.inner_text("#chanList"))
    pop.screenshot(path=os.path.join(OUT, "speed21_popup.png"))
    ctx.close()
f = [n for n, c in res if not c]; print(f"\n{len(res)-len(f)}/{len(res)} ok", f)
