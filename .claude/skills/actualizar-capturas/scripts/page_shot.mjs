// Captura portada y reproductor de un HTML con Chrome headless (CDP, sin dependencias).
//   node page_shot.mjs PAGINA.html SALIDA_PORTADA.png SALIDA_REPRODUCTOR.png
import { spawn } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [page, outPortada, outPlayer] = process.argv.slice(2);
const chrome = process.env.CHROME || "chrome";
const port = 9400 + (process.pid % 500);
const url = pathToFileURL(resolve(page)).href;

const child = spawn(chrome, [
  "--headless=new", `--remote-debugging-port=${port}`, "--no-first-run",
  "--disable-gpu", "--hide-scrollbars", "about:blank",
]);
const cleanup = () => { try { child.kill(); } catch {} };
process.on("exit", cleanup);

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function waitForDevTools() {
  for (let i = 0; i < 50; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${port}/json/version`);
      if (r.ok) return;
    } catch {}
    await sleep(200);
  }
  throw new Error("DevTools no arrancó");
}

await waitForDevTools();
const newRes = await fetch(`http://127.0.0.1:${port}/json/new?${encodeURIComponent(url)}`, { method: "PUT" });
const target = await newRes.json();
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
ws.onmessage = (ev) => {
  const msg = JSON.parse(ev.data);
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
};
const send = (method, params = {}) => new Promise((res) => {
  const mid = ++id;
  pending.set(mid, res);
  ws.send(JSON.stringify({ id: mid, method, params }));
});
await new Promise((r) => { ws.onopen = r; });
await send("Page.enable");
await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
await send("Page.navigate", { url });
await sleep(1200);

const evalJs = async (expr) => {
  const r = await send("Runtime.evaluate", { expression: expr, returnByValue: true });
  return r.result?.result?.value;
};
await evalJs(`(async () => { if (document.fonts) await document.fonts.ready; })()`);

const shot = async (out) => {
  const s = await send("Page.captureScreenshot", { format: "png" });
  writeFileSync(out, Buffer.from(s.result.data, "base64"));
  console.log("OK " + out);
};

// Portada (viewport inicial)
await shot(outPortada);

// Reproductor: abrir la historia del grupo tocando su tarjeta
await evalJs(`document.querySelector('[data-story]').click()`);
await sleep(900);
const playerVisible = await evalJs(`!document.getElementById('player').hidden`);
if (!playerVisible) { console.error("El reproductor no se abrió"); process.exit(1); }
await shot(outPlayer);

cleanup();
process.exit(0);