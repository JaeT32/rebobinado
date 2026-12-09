#!/usr/bin/env node
// Convierte un rebobinado HTML en vídeos MP4 (uno por historia) para enviarlos
// por WhatsApp, donde un HTML no se entiende. Sin paquetes de Node: usa el
// WebSocket integrado de Node ≥ 22 y el protocolo DevTools, como browser_check.mjs.
// Necesita Chrome (o Chromium) y ffmpeg instalados.
//
//   node make_video.mjs rebobinado-2026.html [--out DIR] [--segundos 5]
//                              [--story ID] [--fps 24] [--alto 1280]
//
// Genera un MP4 vertical (720×alto) por historia en DIR (por defecto, junto al
// HTML, en videos/). Cada tarjeta dura --segundos segundos (por defecto 5).
// Con --story se limita a una historia (puede repetirse); sin él, todas.
//
// Variables de entorno: CHROME (binario de Chrome) y FFMPEG (binario de ffmpeg)
// si no están en el PATH.
import { spawn, spawnSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve, dirname, basename } from "node:path";
import { pathToFileURL } from "node:url";

const args = process.argv.slice(2);
const opt = (name) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : undefined; };
const all = (name) => { const out = []; for (let i = args.indexOf(name); i >= 0; i = args.indexOf(name, i + 1)) out.push(args[i + 1]); return out; };
const page = args.find((a) => !a.startsWith("--") && !args[args.indexOf(a) - 1]?.startsWith("--"));
if (!page) { console.error("Uso: node make_video.mjs PAGINA.html [--out DIR] [--segundos 5] [--story ID] [--fps 24]"); process.exit(2); }
if (!existsSync(resolve(page))) { console.error(`No existe: ${page}`); process.exit(2); }

const html = resolve(page);
const outDir = resolve(opt("--out") || join(dirname(html), "videos"));
const secPerCard = parseFloat(opt("--segundos") || "5");
const fps = parseInt(opt("--fps") || "24", 10);
const height = parseInt(opt("--alto") || "1280", 10);
const width = Math.round(height * 9 / 16);
const only = all("--story");
const chromeBin = process.env.CHROME || "google-chrome";
const ffmpegBin = process.env.FFMPEG || "ffmpeg";

function slug(s) {
  return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 40) || "historia";
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

if (spawnSync(ffmpegBin, ["-version"], { stdio: "ignore" }).status !== 0) {
  console.error(`No encuentro ffmpeg (${ffmpegBin}). Instálalo o avísame con FFMPEG=/ruta/al/binario.`);
  process.exit(1);
}

// --- Arrancar Chrome con DevTools, como en tests/browser_check.mjs ---
const profile = mkdtempSync(join(tmpdir(), "rebobinado-video-"));
const port = 9300 + Math.floor(Math.random() * 500);
const chrome = spawn(chromeBin, [
  "--headless=new", `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`,
  "--no-first-run", "--no-default-browser-check", "--disable-gpu", "--hide-scrollbars",
  "--disable-extensions", "--allow-file-access-from-files",
  ...(process.env.CI ? ["--no-sandbox"] : []),
  "about:blank",
], { stdio: ["ignore", "ignore", "pipe"] });
let chromeErr = "";
chrome.stderr.on("data", (d) => { chromeErr = (chromeErr + d).slice(-2000); });

let ws, seq = 0;
const pending = new Map();
function send(method, params = {}) {
  const id = ++seq;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((res, rej) => pending.set(id, { res, rej, method }));
}
async function evaluate(expression) {
  const r = await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result.value;
}

try {
  for (let i = 0; i < 200; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: "PUT" });
      if (r.ok) { ws = new WebSocket((await r.json()).webSocketDebuggerUrl); break; }
    } catch { /* aún arrancando */ }
    await sleep(150);
  }
  if (!ws) throw new Error(`Chrome no arranca (¿está instalado? usa CHROME=/ruta/al/binario)\n${chromeErr}`);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) {
      const p = pending.get(m.id); pending.delete(m.id);
      m.error ? p.rej(new Error(`${p.method}: ${m.error.message}`)) : p.res(m.result);
    }
  };
  await send("Page.enable"); await send("Runtime.enable");
  await send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile: true });
  await send("Emulation.setTouchEmulationEnabled", { enabled: true });

  const loaded = new Promise((r) => { ws.addEventListener("message", function h(ev) { const m = JSON.parse(ev.data); if (m.method === "Page.loadEventFired") { ws.removeEventListener("message", h); r(); } }); });
  await send("Page.navigate", { url: pathToFileURL(html).href });
  await loaded;
  await evaluate("document.fonts && document.fonts.ready");

  const stories = await evaluate("[...document.querySelectorAll('[data-story]')].map(t => t.dataset.story)");
  const wanted = only.length ? stories.filter((s) => only.includes(s)) : stories;
  if (!wanted.length) throw new Error(`Ninguna historia coincide: ${only.join(", ")}`);

  const framesDir = mkdtempSync(join(tmpdir(), "rebobinado-frames-"));
  mkdirSync(outDir, { recursive: true });

  for (const id of wanted) {
    const cards = await evaluate(`(() => { rebobinado.open(${JSON.stringify(id)}, true); rebobinado.pause(); return rebobinado.state().cards; })()`);
    const frames = [];
    for (let i = 0; i < cards; i++) {
      await evaluate(`rebobinado.show(${i}); rebobinado.pause()`);
      await sleep(600); // deja terminar la transición CSS
      const { data } = await send("Page.captureScreenshot", { format: "png" });
      const f = join(framesDir, `${slug(id)}-${String(i).padStart(2, "0")}.png`);
      writeFileSync(f, Buffer.from(data, "base64"));
      frames.push(f);
    }
    await evaluate("rebobinado.close(true)");
    await sleep(150);

    // Lista de concat de ffmpeg: cada fotograma con su duración.
    const listPath = join(framesDir, `list-${slug(id)}.txt`);
    let list = "";
    for (const f of frames) list += `file '${basename(f)}'\nduration ${secPerCard}\n`;
    list += `file '${basename(frames[frames.length - 1])}'\n`; // el concat pide repetir el último
    writeFileSync(listPath, list);

    const outPath = join(outDir, `rebobinado-${slug(id)}.mp4`);
    const r = spawnSync(ffmpegBin, [
      "-y", "-f", "concat", "-safe", "0", "-i", listPath,
      "-vf", `fps=${fps},scale=${width}:${height},format=yuv420p`,
      "-c:v", "libx264", "-preset", "medium", "-crf", "23",
      "-movflags", "+faststart", outPath,
    ], { stdio: "pipe" });
    if (r.status !== 0) throw new Error(`ffmpeg falló para ${id}: ${r.stderr?.toString().slice(-500)}`);
    console.log(`✓ ${basename(outPath)} (${(frames.length)} tarjetas × ${secPerCard} s)`);
  }
  rmSync(framesDir, { recursive: true, force: true });
  console.log(`\nVídeos en ${outDir}`);
} catch (e) {
  console.error("✗", e.message);
  process.exitCode = 1;
} finally {
  try { ws?.close(); } catch {}
  chrome.kill();
  await sleep(300);
  try { rmSync(profile, { recursive: true, force: true }); } catch {}
}