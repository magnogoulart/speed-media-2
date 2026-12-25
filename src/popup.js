const GRID = [0.5, 0.75, 1, 1.25, 1.5, 1.75, 2, 2.5, 3, 4];
const DEFAULTS = { rate: 1, musicRate: 1, channelRates: {}, lastRate: 1.5, shorts: true, openMode: "normal",
  chat: false, endcards: false, bgHold: true, stillThere: true, noFeed: false, noRelated: false, noComments: false, liveNormal: true };
const $ = (q) => document.querySelector(q);
// Monta HTML ja escapado sem innerHTML (DOMParser nao executa scripts)
const setHTML = (el, html) => el.replaceChildren(...new DOMParser().parseFromString(html, "text/html").body.childNodes);
const fmt = (v) => String(Math.round(Number(v) * 100) / 100).replace(".", ",") + "x";
const esc = (x) => String(x).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
let s = { ...DEFAULTS };
let ctx = { site: "none", kind: "youtube", channel: null }; // contexto da aba ativa
let tabId = null;

setHTML($("#grid"), GRID.map((v) => `<button data-v="${v}">${fmt(v)}</button>`).join(""));
setHTML($("#musicRate"), GRID.map((v) => `<option value="${v}">${fmt(v)}</option>`).join(""));

// Velocidade que vale no contexto atual (canal salvo > Music > YouTube)
function current() {
  if (ctx.live) return ctx.rate || 1;
  if (ctx.channel && s.channelRates[ctx.channel.key]) return s.channelRates[ctx.channel.key].rate;
  return ctx.site === "music" ? s.musicRate : s.rate;
}
function setCurrent(v) {
  v = Math.round(Math.min(4, Math.max(0.25, v)) * 100) / 100;
  if (ctx.live) { // na live a troca vale so para ela e nao muda o padrao salvo
    ctx.rate = v; render();
    chrome.tabs.sendMessage(tabId, { type: "spd-live-rate", rate: v }, () => void chrome.runtime.lastError);
    return;
  }
  const patch = {};
  if (ctx.channel && s.channelRates[ctx.channel.key]) patch.channelRates = { ...s.channelRates, [ctx.channel.key]: { ...s.channelRates[ctx.channel.key], rate: v } };
  else patch[ctx.site === "music" ? "musicRate" : "rate"] = v;
  save(patch);
}
function save(patch) { Object.assign(s, patch); render(); chrome.storage.local.set(patch); }

let balloon = null;
function render() {
  const r = current();
  $("#cur").textContent = fmt(r);
  document.querySelectorAll("#grid button").forEach((b) => b.classList.toggle("on", Math.abs(+b.dataset.v - r) < 0.001));
  const fine = $("#fine");
  if (document.activeElement !== fine) fine.value = r;
  if (balloon) balloon.refresh();
  const saved = ctx.channel && s.channelRates[ctx.channel.key];
  setHTML($("#ctx"), ctx.live ? `<b>Ao vivo</b>: começa em 1x. A troca vale só para esta live`
    : saved ? `Valendo agora: <b>velocidade deste canal</b>`
    : ctx.site === "music" ? `Valendo agora: <b>YouTube Music</b> (padrão)`
    : ctx.site === "youtube" ? `Valendo agora: <b>YouTube</b> (padrão)`
    : `Ajustando o padrão do <b>YouTube</b>`);
  $("#chan").hidden = !ctx.channel || !!ctx.live;
  if (ctx.channel) {
    $("#chanName").textContent = ctx.channel.name || ctx.channel.key;
    $("#chanSave").hidden = !!saved;
    $("#chanForget").hidden = !saved;
    $("#chanSave").textContent = `Lembrar ${fmt(r)} para este canal`;
  }
  $("#openMode").value = s.openMode;
  $("#musicRate").value = String(s.musicRate);
  document.querySelectorAll("[data-k]").forEach((el) => { el.checked = !!s[el.dataset.k]; });
  const entries = Object.entries(s.channelRates);
  setHTML($("#chanList"), entries.length
    ? entries.map(([k, v]) => `<li><span title="${esc(k)}">${esc(v.name || k)}</span><b>${fmt(v.rate)}</b>` +
      `<button class="fx-hold fx-round" data-hold-ms="550" data-del="${esc(k)}" aria-label="Esquecer canal">×</button></li>`).join("")
    : `<li class="empty">Nenhum canal salvo</li>`);
  document.querySelectorAll("#chanList .fx-hold").forEach(fx.bindHold);
}

// ---------- Abas ----------
const tabs = $("#tabs");
function showTab(v) {
  fx.seg(tabs, v);
  ["speed", "opts", "channels"].forEach((p) => { $("#p-" + p).hidden = p !== v; });
}
tabs.addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) showTab(b.dataset.v); });

// ---------- Velocidade ----------
$("#grid").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) setCurrent(+b.dataset.v); });
$("#fine").addEventListener("input", (e) => setCurrent(+e.target.value));
balloon = fx.bindBalloon($("#fine"), fmt);

// ---------- Canal ----------
fx.bindMagnet($("#chanSave"));
$("#chanSave").addEventListener("click", () => {
  if (!ctx.channel) return;
  save({ channelRates: { ...s.channelRates, [ctx.channel.key]: { rate: current(), name: ctx.channel.name } } });
});
fx.bindHold($("#chanForget"));
$("#chanForget").addEventListener("fx-confirm", () => {
  if (!ctx.channel) return;
  const c = { ...s.channelRates }; delete c[ctx.channel.key]; save({ channelRates: c });
});
$("#chanList").addEventListener("fx-confirm", (e) => {
  const k = e.target.dataset.del; if (!k) return;
  const c = { ...s.channelRates }; delete c[k]; save({ channelRates: c });
});

// ---------- Opcoes ----------
$("#openMode").addEventListener("change", (e) => save({ openMode: e.target.value }));
$("#musicRate").addEventListener("change", (e) => save({ musicRate: +e.target.value }));
document.querySelectorAll("[data-k]").forEach((el) => el.addEventListener("change", () => save({ [el.dataset.k]: el.checked })));

// ---------- Inicializacao ----------
chrome.storage.local.get(DEFAULTS, (v) => {
  s = v; render(); showTab("speed");
  chrome.tabs.query({ active: true, currentWindow: true }, ([tab]) => {
    if (!tab) return;
    tabId = tab.id;
    chrome.tabs.sendMessage(tab.id, { type: "spd-context" }, (res) => {
      if (chrome.runtime.lastError || !res) return; // fora do YouTube
      ctx = res; render();
    });
  });
});
chrome.storage.onChanged.addListener((ch, area) => {
  if (area !== "local") return;
  for (const [k, v] of Object.entries(ch)) s[k] = v.newValue;
  render();
});
