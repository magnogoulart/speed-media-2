// Speed Media 2: velocidade + ajustes do YouTube. Sem background, sem rede, sem timers
// permanentes e sem observar a pagina inteira: so reage a eventos que o navegador
// e o YouTube ja disparam (midia, navegacao interna, visibilidade da aba, teclado).
(() => {
  const STEPS = [0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2, 2.5, 3, 3.5, 4];
  const MIN = 0.25, MAX = 4;
  const DEFAULTS = {
    rate: 1,             // padrao do YouTube
    musicRate: 1,        // padrao do YouTube Music
    channelRates: {},    // { "/@canal": { rate, name } } so os que voce salvou
    lastRate: 1.5,       // para o Alt+0 alternar
    shorts: true, openMode: "normal", chat: false, endcards: false,
    bgHold: true, stillThere: true,
    noFeed: false, noRelated: false, noComments: false,
    liveNormal: true     // transmissao ao vivo comeca em 1x, sem a velocidade salva
  };
  const root = document.documentElement;
  const isMusic = location.hostname === "music.youtube.com";
  let s = { ...DEFAULTS };
  let boost = 0; // velocidade temporaria enquanto segura Alt+B (0 = desligado)
  let liveRate = 0; // velocidade escolhida durante a live atual (0 = 1x); nao e salva

  // ---------- Contexto: qual velocidade vale agora ----------
  function channel() {
    if (isMusic || location.pathname !== "/watch") return null;
    const a = document.querySelector("ytd-watch-metadata #owner ytd-channel-name a, #owner #channel-name a, ytd-video-owner-renderer ytd-channel-name a");
    if (!a) return null;
    const key = (a.getAttribute("href") || "").replace(/^https?:\/\/[^/]+/, "").split(/[?#]/)[0];
    if (!/^\/(@[^/]+|channel\/[\w-]+|c\/[^/]+|user\/[^/]+)$/.test(key)) return null;
    return { key, name: (a.textContent || "").trim().slice(0, 80) };
  }
  // Ao vivo: o player do YouTube ganha a classe ytp-live (some quando vira gravacao).
  // Fallback: duracao infinita, que so existe em transmissao.
  function isLive() {
    if (isMusic) return false;
    const p = document.querySelector("#movie_player");
    if (p && p.classList.contains("ytp-live")) return true;
    const v = mainVideo();
    return !!v && v.duration === Infinity;
  }
  function context() {
    if (s.liveNormal && isLive()) return { kind: "live", ch: channel(), rate: liveRate || 1 };
    const ch = channel();
    if (ch && s.channelRates[ch.key]) return { kind: "channel", ch, rate: s.channelRates[ch.key].rate };
    return { kind: isMusic ? "music" : "youtube", ch, rate: isMusic ? s.musicRate : s.rate };
  }
  const effective = () => boost || context().rate;
  const round = (v) => Math.min(MAX, Math.max(MIN, Math.round(v * 100) / 100));
  function setRate(v) {
    v = round(v);
    const c = context(), patch = {};
    const prev = c.rate;
    if (c.kind === "live") { liveRate = v; applyAll(); toast("Ao vivo: " + v + "x (não salvo)"); return; }
    if (c.kind === "channel") patch.channelRates = { ...s.channelRates, [c.ch.key]: { rate: v, name: c.ch.name } };
    else patch[c.kind === "music" ? "musicRate" : "rate"] = v;
    if (prev !== 1 && v === 1) patch.lastRate = prev;
    chrome.storage.local.set(patch);
  }

  // ---------- Classes de CSS ----------
  function applyClasses() {
    root.classList.toggle("spd-shorts", !!s.shorts && !isMusic);
    root.classList.toggle("spd-chat", !!s.chat);
    root.classList.toggle("spd-endcards", !!s.endcards);
    root.classList.toggle("spd-fill", s.openMode === "fill");
    root.classList.toggle("spd-watch", location.pathname === "/watch");
    root.classList.toggle("spd-nofeed", !!s.noFeed && !isMusic);
    root.classList.toggle("spd-norelated", !!s.noRelated && !isMusic);
    root.classList.toggle("spd-nocomments", !!s.noComments && !isMusic);
  }
  new MutationObserver(() => {
    if (root.classList.contains("spd-shorts") !== (!!s.shorts && !isMusic)) applyClasses();
  }).observe(root, { attributes: true, attributeFilter: ["class"] });

  // ---------- Velocidade ----------
  const medias = () => document.querySelectorAll("video, audio");
  const mainVideo = () => document.querySelector("#movie_player video") || document.querySelector("video");
  const applyRate = (m) => { const r = effective(); if (Math.abs(m.playbackRate - r) > 0.001) m.playbackRate = r; };
  const applyAll = () => medias().forEach(applyRate);

  // ---------- Aba aberta em segundo plano ----------
  let seen = document.visibilityState === "visible";
  let held = null;
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState !== "visible" || seen) return;
    seen = true;
    if (held) { const m = held; held = null; m.play().catch(() => {}); }
  });

  let lastInput = 0;
  ["pointerdown", "keydown"].forEach((ev) => window.addEventListener(ev, () => { lastInput = Date.now(); }, { capture: true, passive: true }));

  // ---------- Eventos de midia (fase de captura pega todos os <video>/<audio>) ----------
  ["loadedmetadata", "play", "playing", "ratechange", "pause", "ended"].forEach((ev) =>
    document.addEventListener(ev, (e) => {
      const m = e.target;
      if (!(m instanceof HTMLMediaElement)) return;
      if (ev === "ended") { if (document.fullscreenElement && s.openMode === "fullscreen") document.exitFullscreen().catch(() => {}); return; }
      if (ev === "pause") { if (s.stillThere) setTimeout(() => stillThere(m), 400); return; }
      // na live, aceita a troca feita pelo menu do proprio YouTube (logo apos um clique ou tecla);
      // qualquer outra troca automatica volta para 1x
      if (ev === "ratechange" && !boost && Date.now() - lastInput < 1500 && context().kind === "live" && m === mainVideo()) { liveRate = m.playbackRate; return; }
      if (ev === "loadedmetadata") watchLive();
      applyRate(m);
      if (ev === "play" && s.bgHold && !seen) { held = m; m.pause(); }
    }, true));

  // ---------- "Voce ainda esta assistindo?" ----------
  function stillThere(m) {
    const d = document.querySelector("ytmusic-you-there-renderer, yt-confirm-dialog-renderer");
    if (!d || !d.offsetParent) return;
    const b = d.querySelector("#confirm-button button") || d.querySelector("#confirm-button") || d.querySelector("button");
    if (!b) return;
    b.click();
    if (m.paused) m.play().catch(() => {});
  }

  // ---------- Modo de abertura dos videos ----------
  function setTheaterCookie() {
    if (s.openMode === "theater" || s.openMode === "fill") {
      document.cookie = "wide=1; domain=.youtube.com; path=/; max-age=31536000; secure; samesite=lax";
    }
  }
  function ensureTheater(tries = 0) {
    if (location.pathname !== "/watch" || (s.openMode !== "theater" && s.openMode !== "fill")) return;
    const flexy = document.querySelector("ytd-watch-flexy");
    const btn = document.querySelector(".ytp-size-button");
    if (flexy && btn) {
      if (!flexy.hasAttribute("theater")) btn.click();
      if (s.openMode === "fill") setTimeout(() => window.dispatchEvent(new Event("resize")), 150);
    } else if (tries < 20) {
      setTimeout(() => ensureTheater(tries + 1), 250);
    }
  }
  let fsArmed = false;
  document.addEventListener("click", (e) => {
    if (!fsArmed || s.openMode !== "fullscreen" || document.fullscreenElement) return;
    const player = e.target.closest && e.target.closest("#movie_player");
    if (!player || e.target.closest(".ytp-chrome-bottom, .ytp-chrome-top")) return;
    e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
    fsArmed = false;
    player.requestFullscreen().catch(() => {});
  }, true);

  // ---------- Links de Shorts abrem no player normal ----------
  function shortsRedirect() {
    if (!s.shorts || isMusic) return false;
    const m = location.pathname.match(/^\/shorts\/([\w-]{6,})/);
    if (!m) return false;
    location.replace("/watch?v=" + m[1] + location.search.replace(/^\?/, "&"));
    return true;
  }

  // ---------- Entrada e saida de transmissao ao vivo ----------
  // Observa so o atributo class do player (um elemento), nada da pagina.
  let livePlayer = null, wasLive = false;
  function liveCheck() {
    const now = s.liveNormal && isLive();
    if (now === wasLive) return;
    wasLive = now; liveRate = 0;
    applyAll();
    if (now) toast("Ao vivo: 1x");
  }
  const liveObs = new MutationObserver(liveCheck);
  function watchLive() {
    const p = document.querySelector("#movie_player");
    if (p && p !== livePlayer) { liveObs.disconnect(); liveObs.observe(p, { attributes: true, attributeFilter: ["class"] }); livePlayer = p; }
    liveCheck();
  }

  // ---------- Navegacao interna do YouTube ----------
  function onPage() {
    liveRate = 0;
    if (shortsRedirect()) return;
    applyClasses();
    fsArmed = location.pathname === "/watch";
    ensureTheater();
    watchLive();
    applyAll();
    // o nome do canal aparece um pouco depois do video: reaplica para pegar a velocidade do canal
    [600, 1800].forEach((t) => setTimeout(() => { watchLive(); applyAll(); }, t));
  }
  document.addEventListener("yt-navigate-finish", onPage);
  window.addEventListener("popstate", () => setTimeout(onPage, 0));

  // ---------- Atalhos ----------
  // Alt+. / Alt+,          proxima / anterior velocidade da lista
  // Alt+Shift+. / Alt+Shift+,  +0.1x / -0.1x
  // Alt+0                  alterna entre 1x e a ultima velocidade usada
  // segurar Alt+B          velocidade dobrada enquanto segura (max 4x)
  // Alt+P                  janela flutuante (picture-in-picture)
  // Alt+L                  repetir o video
  window.addEventListener("keydown", (e) => {
    if (!e.altKey || e.ctrlKey || e.metaKey) return;
    const cur = context().rate;
    let next = null;
    if (e.code === "Period" && e.shiftKey) next = cur + 0.1;
    else if (e.code === "Comma" && e.shiftKey) next = cur - 0.1;
    else if (e.code === "Period") next = STEPS.find((v) => v > cur + 0.001) ?? MAX;
    else if (e.code === "Comma") next = [...STEPS].reverse().find((v) => v < cur - 0.001) ?? MIN;
    else if (e.code === "Digit0" || e.code === "Numpad0") next = cur === 1 ? (s.lastRate || 1.5) : 1;
    else if (e.code === "KeyB" && !e.shiftKey) {
      e.preventDefault(); e.stopPropagation();
      if (!boost) { boost = Math.min(MAX, Math.max(2, cur * 2)); applyAll(); toast(boost + "x enquanto segura"); }
      return;
    } else if (e.code === "KeyP" && !e.shiftKey) {
      e.preventDefault(); e.stopPropagation();
      const v = mainVideo();
      if (document.pictureInPictureElement) document.exitPictureInPicture().catch(() => {});
      else if (v && document.pictureInPictureEnabled) v.requestPictureInPicture().catch(() => {});
      return;
    } else if (e.code === "KeyL" && !e.shiftKey) {
      e.preventDefault(); e.stopPropagation();
      const v = mainVideo();
      if (v) { v.loop = !v.loop; toast(v.loop ? "Repetir: ligado" : "Repetir: desligado"); }
      return;
    }
    if (next === null) return;
    e.preventDefault(); e.stopPropagation();
    setRate(next);
  }, true);
  const endBoost = () => { if (boost) { boost = 0; applyAll(); toast(effective() + "x"); } };
  window.addEventListener("keyup", (e) => { if (e.code === "KeyB" || e.key === "Alt") endBoost(); }, true);
  window.addEventListener("blur", endBoost);

  // ---------- Aviso de velocidade sobre o player ----------
  let box = null, timer = 0;
  function toast(text) {
    if (!box) {
      box = document.createElement("div");
      box.style.cssText = "position:fixed;z-index:2147483647;transform:translate(-50%,-6px);opacity:0;pointer-events:none;" +
        "background:rgba(15,15,15,.72);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);color:#fff;" +
        "font:600 18px system-ui,sans-serif;letter-spacing:.2px;padding:7px 16px;border-radius:999px;" +
        "box-shadow:0 4px 18px rgba(0,0,0,.35);transition:opacity .16s ease,transform .16s ease";
      root.appendChild(box);
    }
    const p = document.querySelector("#movie_player") || document.querySelector("ytmusic-player");
    const r = p && p.getBoundingClientRect();
    const onScreen = r && r.width > 100 && r.bottom > 60 && r.top < innerHeight - 60;
    box.style.left = (onScreen ? r.left + r.width / 2 : innerWidth / 2) + "px";
    box.style.top = (onScreen ? Math.max(r.top, 0) + 18 : 72) + "px";
    box.textContent = text;
    requestAnimationFrame(() => { box.style.opacity = "1"; box.style.transform = "translate(-50%,0)"; });
    clearTimeout(timer);
    timer = setTimeout(() => { box.style.opacity = "0"; box.style.transform = "translate(-50%,-6px)"; }, 900);
  }

  // ---------- Popup pergunta o contexto da aba ----------
  chrome.runtime.onMessage.addListener((msg, _sender, reply) => {
    if (msg && msg.type === "spd-context") {
      const c = context();
      reply({ site: isMusic ? "music" : "youtube", kind: c.kind, rate: c.rate, channel: c.ch, live: c.kind === "live" });
    } else if (msg && msg.type === "spd-live-rate") {
      setRate(msg.rate);
      reply({ rate: context().rate });
    }
  });

  // ---------- Inicializacao ----------
  applyClasses();
  chrome.storage.local.get(DEFAULTS, (v) => {
    s = v;
    setTheaterCookie();
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", onPage, { once: true });
    else onPage();
  });
  chrome.storage.onChanged.addListener((ch, area) => {
    if (area !== "local") return;
    const before = effective();
    for (const [k, v] of Object.entries(ch)) s[k] = v.newValue;
    if (ch.liveNormal) { liveCheck(); applyAll(); }
    if (ch.rate || ch.musicRate || ch.channelRates) { applyAll(); if (effective() !== before) toast(effective() + "x"); }
    if (ch.openMode) { setTheaterCookie(); ensureTheater(); }
    applyClasses();
  });
})();
