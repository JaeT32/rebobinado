#!/usr/bin/env node
// Verifica una página generada en Chrome headless con tamaño de móvil.
// Sin paquetes: usa el WebSocket integrado de Node ≥ 22 y el protocolo DevTools.
//
//   node tests/browser_check.mjs docs/index.html [--shots docs/img] [--story iker]
//
// Comprueba: sin errores de JS, se abre una historia al tocar, se avanza y retrocede,
// el enlace con hash abre su historia, las barras de los gráficos apoyan en la misma
// línea de base (regresión del alineado de PR #7), y con prefers-reduced-motion
// no hay animaciones. Con --shots guarda capturas PNG (portada y varias tarjetas).
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const args = process.argv.slice(2);
const page = args.find((a) => !a.startsWith("--") && !args[args.indexOf(a) - 1]?.startsWith("--"));
const opt = (name) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : undefined; };
if (!page) { console.error("Uso: node tests/browser_check.mjs PAGINA.html [--shots DIR] [--story ID]"); process.exit(2); }
const shots = opt("--shots");
const url = pathToFileURL(resolve(page)).href;
const W = 390, H = 844;

const profile = mkdtempSync(join(tmpdir(), "rebobinado-chrome-"));
const port = 9300 + Math.floor(Math.random() * 500);
const chrome = spawn(process.env.CHROME || "google-chrome", [
  "--headless=new", `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`,
  "--no-first-run", "--no-default-browser-check", "--disable-gpu", "--hide-scrollbars",
  "--disable-extensions", "--allow-file-access-from-files",
  // En CI (contenedores y Ubuntu ≥ 24.04 con AppArmor) el sandbox de Chrome no puede arrancar.
  ...(process.env.CI ? ["--no-sandbox"] : []),
  "about:blank",
], { stdio: ["ignore", "ignore", "pipe"] });
let chromeErr = "";
chrome.stderr.on("data", (d) => { chromeErr = (chromeErr + d).slice(-2000); });

// ¿Algún elemento de la tarjeta activa se sale de ella? (los adornos no cuentan)
const FIT = `(() => { const c = document.querySelector('.card.on'); const r = c.getBoundingClientRect();
  return [...c.children].filter(k => !k.matches('.blob, .grain')).some(k => {
    const b = k.getBoundingClientRect(); return b.top < r.top - 1 || b.bottom > r.bottom + 1 || b.right > r.right + 1; }); })()`;
// ¿Apoyan todas las barras del gráfico activo en la misma línea de base y sus
// etiquetas quedan debajo? (regresión de PR #7: sin min-height en .bars em,
// las columnas con etiqueta subían la barra ~19px respecto a las vacías)
const CHARTS = `(() => { const out = [];
  const name = document.querySelector('.card.on').getAttribute('aria-label') || '';
  for (const bars of document.querySelectorAll('.card.on .bars')) {
    const bottoms = [...bars.querySelectorAll('span')].map((s) => s.getBoundingClientRect().bottom);
    const spread = Math.max(...bottoms) - Math.min(...bottoms);
    if (spread > 1) out.push(name + ': ' + spread.toFixed(1) + 'px de desnivel entre barras');
    for (const col of bars.children) {
      const em = col.querySelector('em'), sp = col.querySelector('span');
      if (em && sp && em.getBoundingClientRect().top < sp.getBoundingClientRect().bottom - 1)
        out.push(name + ': la etiqueta «' + em.textContent + '» pisa su barra');
    }
  }
  return out; })()`;
const failures = [];
const errors = [];
const ok = (cond, msg) => { console.log(`${cond ? "✓" : "✗"} ${msg}`); if (!cond) failures.push(msg); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function cdpConnect() {
  for (let i = 0; i < 200; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: "PUT" });
      if (r.ok) return (await r.json()).webSocketDebuggerUrl;
    } catch { /* aún arrancando */ }
    await sleep(150);
  }
  throw new Error("Chrome no arranca (¿está instalado? usa CHROME=/ruta/al/binario)\n" + chromeErr);
}

let ws, seq = 0;
const pending = new Map();
const listeners = [];
function send(method, params = {}) {
  const id = ++seq;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((res, rej) => pending.set(id, { res, rej, method }));
}
function waitEvent(name, timeout = 10000) {
  return new Promise((res, rej) => {
    const t = setTimeout(() => rej(new Error(`timeout esperando ${name}`)), timeout);
    listeners.push({ name, fn: (p) => { clearTimeout(t); res(p); } });
  });
}
async function evaluate(expr) {
  const r = await send("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(`${expr}: ${r.exceptionDetails.exception?.description || r.exceptionDetails.text}`);
  return r.result.value;
}
async function shot(name) {
  if (!shots) return;
  await sleep(250);
  const { data } = await send("Page.captureScreenshot", { format: "png" });
  mkdirSync(shots, { recursive: true });
  writeFileSync(join(shots, `${name}.png`), Buffer.from(data, "base64"));
  console.log(`  captura → ${join(shots, name + ".png")}`);
}
async function load(u) {
  if (u.includes("#")) { // un cambio solo de hash no recarga: pasamos antes por about:blank
    const blank = waitEvent("Page.loadEventFired");
    await send("Page.navigate", { url: "about:blank" });
    await blank;
  }
  const loaded = waitEvent("Page.loadEventFired");
  await send("Page.navigate", { url: u });
  await loaded;
  await sleep(200);
}

try {
  ws = new WebSocket(await cdpConnect());
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) {
      const p = pending.get(m.id); pending.delete(m.id);
      m.error ? p.rej(new Error(`${p.method}: ${m.error.message}`)) : p.res(m.result);
    } else if (m.method) {
      if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
      if (m.method === "Runtime.consoleAPICalled" && m.params.type === "error") errors.push(m.params.args.map((a) => a.value ?? a.description).join(" "));
      if (m.method === "Log.entryAdded" && m.params.entry.level === "error") errors.push(m.params.entry.text);
      for (let i = listeners.length - 1; i >= 0; i--) if (listeners[i].name === m.method) { listeners[i].fn(m.params); listeners.splice(i, 1); }
    }
  };
  await send("Page.enable"); await send("Runtime.enable"); await send("Log.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: 2, mobile: true });
  await send("Emulation.setTouchEmulationEnabled", { enabled: true });

  await load(url);
  const tiles = await evaluate("document.querySelectorAll('[data-story]').length");
  ok(tiles >= 2, `portada con ${tiles} tarjetas de historia`);
  const overflow = await evaluate("document.documentElement.scrollWidth - window.innerWidth");
  ok(overflow <= 0, `sin scroll horizontal a ${W}px (sobra ${overflow}px)`);
  ok(await evaluate("!!document.querySelector('.credit a[href]')"), "pie «Hecho con Rebobinado» con enlace");
  ok(await evaluate("document.querySelectorAll('.credit .avatars .avatar').length >= 2"), "pie con avatares de participantes");
  await shot("01-portada");

  // Abrir la historia del grupo tocando su tarjeta.
  await evaluate("document.querySelector('[data-story]').click()");
  await sleep(150);
  let st = await evaluate("rebobinado.state()");
  ok(st.story && st.cards > 3, `se abre la historia «${st.story}» con ${st.cards} tarjetas`);
  ok(await evaluate("!document.getElementById('player').hidden && !!document.querySelector('.card.on')"), "el reproductor se ve y hay una tarjeta activa");
  ok(await evaluate("location.hash.length > 1"), `la URL lleva hash (${await evaluate("location.hash")})`);
  await evaluate("rebobinado.pause()");
  await shot("02-grupo-portada");

  // Tocar a la derecha avanza; a la izquierda retrocede.
  await evaluate("document.querySelector('.tap.next').click()");
  st = await evaluate("rebobinado.state()");
  ok(st.card === 1, "tocar a la derecha avanza");
  await shot("03-grupo-total");
  await evaluate("document.querySelector('.tap.prev').click()");
  st = await evaluate("rebobinado.state()");
  ok(st.card === 0, "tocar a la izquierda retrocede");

  // Recorrer todas las tarjetas y comprobar que el contenido cabe.
  await evaluate(`window.overflows = () => ${FIT}`);
  const clipped = await evaluate(`(() => {
    const out = [];
    const n = rebobinado.state().cards;
    for (let i = 0; i < n; i++) {
      rebobinado.show(i); rebobinado.pause();
      if (overflows()) out.push(i + ': ' + (document.querySelector('.card.on').getAttribute('aria-label') || ''));
    }
    rebobinado.show(0); rebobinado.pause();
    return out;
  })()`);
  ok(clipped.length === 0, `todas las tarjetas del grupo caben${clipped.length ? ": no caben " + clipped.join(", ") : ""}`);
  await evaluate(`window.chartIssues = () => ${CHARTS}`);
  const misaligned = await evaluate(`(() => {
    const out = [];
    const n = rebobinado.state().cards;
    for (let i = 0; i < n; i++) {
      rebobinado.show(i); rebobinado.pause();
      out.push(...chartIssues());
    }
    rebobinado.show(0); rebobinado.pause();
    return out;
  })()`);
  ok(misaligned.length === 0, `las barras de los gráficos del grupo apoyan en la misma línea de base${misaligned.length ? ": " + misaligned.join("; ") : ""}`);
  if (shots) {
    const labels = await evaluate("[...document.querySelectorAll('.card')].map(c => c.getAttribute('aria-label'))");
    const want = { "El tema del año": "04-grupo-tema", "El día que ardió el grupo": "05-grupo-dia", "El ritmo del año": "06-grupo-ritmo", "Ticket del año": "07-grupo-ticket", "Premios del grupo": "08-grupo-premios" };
    for (const [label, name] of Object.entries(want)) {
      const i = labels.indexOf(label);
      if (i >= 0) { await evaluate(`rebobinado.show(${i}); rebobinado.pause()`); await shot(name); }
    }
  }

  // Esc cierra.
  await send("Input.dispatchKeyEvent", { type: "keyDown", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 });
  await sleep(100);
  ok(await evaluate("document.getElementById('player').hidden"), "Esc cierra la historia");

  // Enlace directo con hash a la historia de una persona.
  const story = opt("--story") || await evaluate("document.querySelectorAll('[data-story]')[1].dataset.story");
  await load(url + "#" + story);
  st = await evaluate("rebobinado.state()");
  ok(st.story === story, `el enlace #${story} abre su historia`);
  await evaluate("rebobinado.pause()");
  await shot("09-persona-portada");
  await evaluate(`window.overflows = () => ${FIT}`);
  await evaluate(`window.chartIssues = () => ${CHARTS}`);
  const pclipped = await evaluate(`(() => {
    const out = []; const n = rebobinado.state().cards;
    for (let i = 0; i < n; i++) { rebobinado.show(i); rebobinado.pause();
      if (overflows()) out.push(i); }
    return out; })()`);
  ok(pclipped.length === 0, `todas las tarjetas de ${story} caben${pclipped.length ? ": no caben " + pclipped : ""}`);
  const pmisaligned = await evaluate(`(() => {
    const out = []; const n = rebobinado.state().cards;
    for (let i = 0; i < n; i++) { rebobinado.show(i); rebobinado.pause();
      out.push(...chartIssues()); }
    return out; })()`);
  ok(pmisaligned.length === 0, `las barras de los gráficos de ${story} apoyan en la misma línea de base${pmisaligned.length ? ": " + pmisaligned.join("; ") : ""}`);
  if (shots) {
    const labels = await evaluate("[...document.querySelectorAll('.card')].map(c => c.getAttribute('aria-label'))");
    const i = labels.findIndex((l) => l && (l.startsWith("Tu estado") || l.startsWith("Relationship")));
    if (i >= 0) { await evaluate(`rebobinado.show(${i}); rebobinado.pause()`); await shot("10-persona-estado"); }
    const j = labels.indexOf("Tu frase del año");
    if (j >= 0) { await evaluate(`rebobinado.show(${j}); rebobinado.pause()`); await shot("11-persona-frase"); }
  }

  // El avance automático funciona (sin pausa, en ~7 s pasa a la siguiente).
  await load(url + "#" + story);
  await sleep(7600);
  st = await evaluate("rebobinado.state()");
  ok(st.card >= 1, "avanza solo tras unos segundos");

  // prefers-reduced-motion: sin animaciones.
  await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value: "reduce" }] });
  await load(url + "#" + story);
  const anim = await evaluate("getComputedStyle(document.querySelector('.card.on .blob')).animationName");
  ok(anim === "none", `con prefers-reduced-motion no hay animación (animation-name: ${anim})`);

  ok(errors.length === 0, `sin errores de JavaScript${errors.length ? ":\n    " + errors.join("\n    ") : ""}`);
} catch (e) {
  failures.push(String(e));
  console.error("✗", e.message);
} finally {
  try { ws?.close(); } catch {}
  chrome.kill();
  await sleep(300);
  try { rmSync(profile, { recursive: true, force: true }); } catch {}
}
console.log(failures.length ? `\n${failures.length} comprobación(es) fallida(s).` : "\nTodo bien.");
process.exit(failures.length ? 1 : 0);
