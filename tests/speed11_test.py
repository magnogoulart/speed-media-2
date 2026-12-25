import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
import sys, time, tempfile, base64, io, wave, os, hashlib
from playwright.sync_api import sync_playwright
import shutil
_SRC = os.path.abspath(sys.argv[1]); EXT = tempfile.mkdtemp() + "/speed"; shutil.copytree(_SRC, EXT)
_c = open(EXT + "/content.js").read().replace("document.visibilityState", "(sessionStorage.getItem('vis') || document.visibilityState)")
open(EXT + "/content.js", "w").write(_c)
buf = io.BytesIO(); w = wave.open(buf, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
w.writeframes(b"\0\0" * 8000 * 20); w.close()
WAV = "data:audio/wav;base64," + base64.b64encode(buf.getvalue()).decode()

HOME = """<!doctype html><html><body><ytd-app>
<ytd-guide-entry-renderer id="gshorts"><a href="/shorts" title="Shorts">Shorts</a></ytd-guide-entry-renderer>
<ytd-guide-entry-renderer id="gsubs"><a href="/feed/subscriptions">Inscricoes</a></ytd-guide-entry-renderer>
<ytd-rich-section-renderer id="shelf"><ytd-rich-shelf-renderer is-shorts>shorts shelf</ytd-rich-shelf-renderer></ytd-rich-section-renderer>
<ytd-rich-item-renderer id="ishort"><a href="/shorts/abcdefgh">um short</a></ytd-rich-item-renderer>
<ytd-rich-item-renderer id="ivideo"><a href="/watch?v=normal1">um video</a></ytd-rich-item-renderer>
</ytd-app></body></html>"""

WATCH = f"""<!doctype html><html><body><ytd-app>
<div id="masthead-container" style="height:56px">topo</div>
<ytd-page-manager><ytd-watch-flexy>
 <div id="full-bleed-container" style="height:300px">
  <div id="movie_player" style="width:640px;height:300px"><video id="v" src="{WAV}" style="width:640px;height:280px"></video>
   <button class="ytp-size-button" onclick="window.sizeClicks=(window.sizeClicks||0)+1;var f=document.querySelector('ytd-watch-flexy');f.toggleAttribute('theater')">T</button>
   <div class="ytp-ce-element" id="ce">tela final</div></div></div>
 <ytd-live-chat-frame id="chat">chat</ytd-live-chat-frame>
</ytd-watch-flexy></ytd-page-manager>
<tp-yt-paper-dialog><yt-confirm-dialog-renderer id="dlg" style="display:none"><div id="confirm-button"><button onclick="window.confirmed=true;document.getElementById('dlg').style.display='none'">Sim</button></div></yt-confirm-dialog-renderer></tp-yt-paper-dialog>
</ytd-app>
<script>
 const v=document.getElementById('v');
 window.addEventListener('load',()=>{{ v.play().catch(()=>{{}}); }});
 window.nextTrack=()=>{{ v.currentTime=0; v.play().catch(()=>{{}}); }};
 window.stillWatching=()=>{{ v.pause(); document.getElementById('dlg').style.display='block'; }};
</script></body></html>"""

res = []
def check(n, c, x=""): res.append((n, c)); print(("PASS " if c else "FAIL ") + n, x)

def serve(route):
    u = route.request.url
    if u.startswith("chrome-extension://"): return route.continue_()
    if "/watch" in u: return route.fulfill(status=200, content_type="text/html", body=WATCH)
    return route.fulfill(status=200, content_type="text/html", body=HOME)

with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path=os.environ.get("CHROME_PATH") or None, headless=True,
        viewport={"width": 1280, "height": 800},
        args=[f"--disable-extensions-except={EXT}", f"--load-extension={EXT}", "--headless=new",
              "--autoplay-policy=no-user-gesture-required"])
    ctx.route("**/*", serve)
    ext_id = "".join(chr(ord("a") + int(c, 16)) for c in hashlib.sha256(EXT.encode()).hexdigest()[:32])
    pop = ctx.new_page(); pop.goto(f"chrome-extension://{ext_id}/popup.html"); time.sleep(0.5)
    def setst(d): pop.evaluate("d => chrome.storage.local.set(d)", d); time.sleep(0.3)
    disp = lambda pg, sel: pg.evaluate("s => getComputedStyle(document.querySelector(s)).display", sel)

    check("sem service worker", len(ctx.service_workers) == 0)

    # Shorts
    pg = ctx.new_page(); pg.goto("https://www.youtube.com/"); time.sleep(0.6)
    check("Shorts: prateleira oculta", disp(pg, "#shelf") == "none")
    check("Shorts: item de short oculto", disp(pg, "#ishort") == "none")
    check("Shorts: atalho do menu oculto", disp(pg, "#gshorts") == "none")
    check("Shorts: video normal e outro atalho visiveis", disp(pg, "#ivideo") != "none" and disp(pg, "#gsubs") != "none")
    pg.goto("https://www.youtube.com/shorts/abcdefgh")
    try: pg.wait_for_url("**/watch?v=abcdefgh**", timeout=5000)
    except Exception: pass
    check("Shorts: link abre no player normal", "/watch?v=abcdefgh" in pg.url, pg.url)
    setst({"shorts": False}); pg.goto("https://www.youtube.com/"); time.sleep(0.5)
    check("Shorts desligado mostra de novo", disp(pg, "#shelf") != "none")
    setst({"shorts": True})

    # Modo teatro
    setst({"openMode": "theater"})
    pg.goto("https://www.youtube.com/watch?v=x"); time.sleep(1.0)
    check("Teatro: cookie wide=1", "wide=1" in pg.evaluate("document.cookie"))
    check("Teatro: player em modo teatro", pg.evaluate("document.querySelector('ytd-watch-flexy').hasAttribute('theater')"))
    check("Teatro: topo continua visivel", disp(pg, "#masthead-container") != "none")

    # Janela inteira
    setst({"openMode": "fill"}); pg.reload(); time.sleep(1.0)
    check("Janela inteira: topo do YouTube continua visivel", disp(pg, "#masthead-container") != "none")
    h = pg.evaluate("document.getElementById('full-bleed-container').getBoundingClientRect().height")
    check("Janela inteira: player ocupa a aba menos o topo", abs(h - (800 - 56)) < 2, h)

    # Tela cheia no 1o clique
    setst({"openMode": "fullscreen"}); pg.reload(); time.sleep(1.0)
    pg.evaluate("document.getElementById('v').pause()")
    pg.click("#v"); time.sleep(0.6)
    check("Tela cheia: 1o clique abre em tela cheia", pg.evaluate("document.fullscreenElement && document.fullscreenElement.id") == "movie_player")
    pg.evaluate("document.exitFullscreen()"); time.sleep(0.4)
    pg.click("#v"); time.sleep(0.4)
    check("Tela cheia: 2o clique volta ao normal", pg.evaluate("!document.fullscreenElement"))
    pg.reload(); time.sleep(1.0); pg.evaluate("document.getElementById('v').pause()")
    pg.click("#v"); time.sleep(0.6)
    ok_fs = pg.evaluate("!!document.fullscreenElement")
    pg.evaluate("document.getElementById('v').dispatchEvent(new Event('ended'))"); time.sleep(0.6)
    check("Tela cheia: fecha sozinha quando o video acaba", ok_fs and pg.evaluate("!document.fullscreenElement"))
    setst({"openMode": "normal"})

    # Chat e telas finais
    pg.reload(); time.sleep(0.6)
    check("Chat visivel por padrao", disp(pg, "#chat") != "none")
    setst({"chat": True, "endcards": True})
    check("Chat oculto", disp(pg, "#chat") == "none")
    check("Telas finais ocultas", disp(pg, "#ce") == "none")

    # Ainda esta assistindo?
    pg.bring_to_front(); pg.evaluate("document.getElementById('v').play()"); time.sleep(0.3)
    pg.evaluate("stillWatching()"); time.sleep(1.0)
    check("'Ainda esta assistindo?' respondido", pg.evaluate("window.confirmed === true"))
    check("...e o video voltou a tocar", pg.evaluate("!document.getElementById('v').paused"))

    # Aba aberta em segundo plano (headless nao oculta abas: a copia de teste le a visibilidade de data-vis)
    bg = ctx.new_page()
    bg.add_init_script("if (!sessionStorage.getItem('vis')) sessionStorage.setItem('vis','hidden')")
    bg.goto("https://www.youtube.com/watch?v=bg"); time.sleep(1.2)
    check("Segundo plano: video nao tocou sozinho", bg.evaluate("document.getElementById('v').paused"))
    bg.evaluate("sessionStorage.setItem('vis','visible'); document.dispatchEvent(new Event('visibilitychange'))"); time.sleep(0.8)
    check("Segundo plano: ao abrir a aba, comeca a tocar", not bg.evaluate("document.getElementById('v').paused"))
    bg.evaluate("sessionStorage.setItem('vis','hidden'); document.dispatchEvent(new Event('visibilitychange'))")
    bg.evaluate("nextTrack()"); time.sleep(0.6)
    check("Playlist: proxima faixa toca mesmo com a aba atras", not bg.evaluate("document.getElementById('v').paused"))

    # Velocidade continua
    bg.keyboard.press("Alt+Period") if False else None
    setst({"rate": 2}); time.sleep(0.3)
    check("Velocidade aplicada nas duas abas", bg.evaluate("document.getElementById('v').playbackRate") == 2
          and pg.evaluate("document.getElementById('v').playbackRate") == 2)

    pop.set_viewport_size({"width": 290, "height": 600}); pop.reload(); time.sleep(0.4)
    pop.screenshot(path=os.path.join(OUT, "speed11_popup.png"), full_page=True)
    ctx.close()
f = [n for n, c in res if not c]; print(f"\n{len(res)-len(f)}/{len(res)} ok", f)
