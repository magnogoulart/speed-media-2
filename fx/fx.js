// fx.js: efeitos de interface dos popups. Nada roda em segundo plano: cada efeito so
// trabalha enquanto o mouse ou o dedo esta interagindo, e desliga com "reduzir movimento".
(() => {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.body.classList.add("fx");

  // ---------- Segurar para confirmar ----------
  // <button class="fx-hold" data-hold-ms="600"> ; dispara o evento "fx-confirm" no botao
  function bindHold(el) {
    if (el.fxHold) return; el.fxHold = true;
    const ms = Number(el.dataset.holdMs) || 600;
    el.style.setProperty("--fx-hold-ms", ms + "ms");
    if (!el.title) el.title = "Segure para confirmar";
    let t = 0;
    const start = (e) => {
      if (e.type === "keydown" && e.key !== "Enter" && e.key !== " ") return;
      if (e.type === "keydown" && e.repeat) return;
      e.preventDefault();
      el.classList.add("fx-holding");
      clearTimeout(t);
      t = setTimeout(() => { el.classList.remove("fx-holding"); el.dispatchEvent(new CustomEvent("fx-confirm", { bubbles: true })); }, reduced ? Math.min(ms, 400) : ms);
    };
    const stop = () => { clearTimeout(t); el.classList.remove("fx-holding"); };
    el.addEventListener("pointerdown", start);
    el.addEventListener("keydown", start);
    ["pointerup", "pointerleave", "pointercancel", "keyup", "blur"].forEach((ev) => el.addEventListener(ev, stop));
    el.addEventListener("click", (e) => e.preventDefault()); // clique rapido nao apaga nada
  }

  // ---------- Botao ima: puxa ate 4 px na direcao do mouse, num raio de 56 px ----------
  const magnets = new Set();
  let raf = 0, mx = 0, my = 0;
  function frame() {
    raf = 0;
    for (const el of magnets) {
      if (!el.isConnected) { magnets.delete(el); continue; }
      const r = el.getBoundingClientRect();
      const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
      const dx = mx - cx, dy = my - cy;
      const reach = Math.max(r.width, r.height) / 2 + 56;
      const d = Math.hypot(dx, dy);
      if (d < reach) {
        const k = (1 - d / reach) * 0.18;
        const tx = Math.max(-4, Math.min(4, dx * k)), ty = Math.max(-3, Math.min(3, dy * k));
        el.style.translate = `${tx.toFixed(1)}px ${ty.toFixed(1)}px`;
      } else if (el.style.translate) el.style.translate = "";
    }
  }
  if (!reduced) {
    document.addEventListener("pointermove", (e) => { mx = e.clientX; my = e.clientY; if (!raf && magnets.size) raf = requestAnimationFrame(frame); }, { passive: true });
    document.addEventListener("pointerleave", () => magnets.forEach((el) => { el.style.translate = ""; }));
  }
  function bindMagnet(el) { if (!reduced) { el.classList.add("fx-magnet"); magnets.add(el); } }

  // ---------- Aba deslizante ----------
  // <div class="fx-seg"><button data-v="a">A</button>...</div> ; fx.seg(el, valor) move o indicador
  function seg(el, value) {
    let ind = el.querySelector(":scope > .fx-ind");
    if (!ind) { ind = document.createElement("i"); ind.className = "fx-ind"; el.prepend(ind); }
    const btns = [...el.querySelectorAll(":scope > button")];
    const i = Math.max(0, btns.findIndex((b) => b.dataset.v === String(value)));
    const prev = Number(el.dataset.fxIdx ?? -1);
    btns.forEach((b, k) => b.classList.toggle("on", k === i));
    const b = btns[i]; if (!b) return;
    const W = el.clientWidth;
    el.classList.toggle("fx-go-right", i > prev);
    el.classList.toggle("fx-go-left", i < prev);
    if (prev < 0 || reduced) { el.classList.remove("fx-go-right", "fx-go-left"); }
    ind.style.left = b.offsetLeft + "px";
    ind.style.right = (W - b.offsetLeft - b.offsetWidth) + "px";
    el.dataset.fxIdx = i;
  }

  // ---------- Botao que vira barra de progresso ----------
  // const p = fx.progress(btn, "Aplicando..."); p.set(0.6); await p.done();
  function progress(btn, label) {
    btn.classList.add("fx-progress", "fx-busy");
    const old = btn.textContent;
    if (label) btn.textContent = label;
    const set = (v) => btn.style.setProperty("--fx-p", String(Math.max(0, Math.min(1, v))));
    set(0); requestAnimationFrame(() => set(0.85));
    return {
      set,
      done: () => new Promise((res) => { set(1); setTimeout(res, reduced ? 0 : 160); }),
      reset: () => { btn.classList.remove("fx-busy"); set(0); btn.textContent = old; }
    };
  }

  // ---------- Balao com peso: inclina para tras quando o controle e arrastado ----------
  function bindBalloon(input, fmt) {
    if (input.fxBalloon) return; input.fxBalloon = true;
    const wrap = document.createElement("span"); wrap.className = "fx-range"; wrap.style.display = "block";
    input.parentNode.insertBefore(wrap, input); wrap.appendChild(input);
    const b = document.createElement("span"); b.className = "fx-balloon"; wrap.appendChild(b);
    let angle = 0, target = 0, lastX = null, lastT = 0, anim = 0, hideT = 0;
    const thumb = 16;
    const xOf = () => {
      const min = Number(input.min || 0), max = Number(input.max || 100), v = Number(input.value);
      return (v - min) / (max - min || 1) * (input.clientWidth - thumb) + thumb / 2;
    };
    const draw = () => {
      const x = xOf();
      b.textContent = fmt ? fmt(input.value) : input.value;
      b.style.left = (x - b.offsetWidth / 2) + "px";
      b.style.transform = `rotate(${angle.toFixed(2)}deg)`;
    };
    const tick = () => {
      // mola amortecida: o balao "atrasa" e volta ao prumo
      target *= 0.82;
      angle += (target - angle) * 0.25;
      draw();
      if (Math.abs(angle) > 0.15 || Math.abs(target) > 0.15) anim = requestAnimationFrame(tick);
      else { angle = 0; target = 0; draw(); anim = 0; }
    };
    const move = () => {
      const now = performance.now(), x = xOf();
      if (lastX !== null && !reduced) {
        const v = (x - lastX) / Math.max(8, now - lastT); // px por ms
        target = Math.max(-22, Math.min(22, -v * 28));
      }
      lastX = x; lastT = now;
      if (!anim && !reduced) anim = requestAnimationFrame(tick); else draw();
    };
    const show = () => { clearTimeout(hideT); b.classList.add("fx-show"); lastX = null; draw(); };
    const hide = () => { clearTimeout(hideT); hideT = setTimeout(() => b.classList.remove("fx-show"), 350); };
    input.addEventListener("pointerdown", show);
    input.addEventListener("focus", show);
    input.addEventListener("input", () => { if (!b.classList.contains("fx-show")) show(); move(); });
    ["pointerup", "pointercancel", "blur", "change"].forEach((ev) => input.addEventListener(ev, hide));
    return { refresh: draw };
  }

  self.fx = { bindHold, bindMagnet, seg, progress, bindBalloon, reduced };
})();
