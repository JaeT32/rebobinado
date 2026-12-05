/* Rebobinado — reproductor de historias. Sin dependencias.
 * Toca a la derecha para avanzar, a la izquierda para volver; mantén pulsado para pausar.
 * Teclado: ← → para moverse, espacio para pausar, Esc para cerrar.
 * Cada historia tiene su enlace: página.html#id-de-la-historia
 */
(function () {
  "use strict";
  var DURATION = 7000;
  var HOLD_MS = 220;
  var player = document.getElementById("player");
  var stage = player.querySelector(".stage");
  var progress = player.querySelector(".progress");
  var title = player.querySelector(".player-title");
  var made = player.querySelector(".made");
  var pauseBtn = player.querySelector(".pause");
  var live = player.querySelector(".live");
  var labels = JSON.parse(document.getElementById("rb-labels").textContent);

  var cards = [], index = 0, current = null, opener = null;
  var elapsed = 0, startedAt = 0, frame = 0, paused = false, held = false;

  function template(id) {
    return id ? document.getElementById("story-" + id) : null;
  }

  function open(id, fromHash) {
    var tpl = template(id);
    if (!tpl) return false;
    if (!current) opener = document.activeElement;
    current = id;
    stage.replaceChildren(tpl.content.cloneNode(true));
    cards = Array.prototype.slice.call(stage.querySelectorAll(".card"));
    progress.replaceChildren.apply(progress, cards.map(function () {
      var s = document.createElement("span");
      s.appendChild(document.createElement("i"));
      return s;
    }));
    title.textContent = tpl.getAttribute("data-title") || "";
    player.hidden = false;
    document.body.classList.add("playing");
    if (!fromHash && location.hash !== "#" + id) history.pushState(null, "", "#" + id);
    setPaused(false);
    show(0);
    player.focus({ preventScroll: true });
    return true;
  }

  function close(fromHash) {
    stop();
    player.hidden = true;
    stage.replaceChildren();
    document.body.classList.remove("playing");
    current = null;
    if (!fromHash && location.hash) history.pushState(null, "", location.pathname + location.search);
    if (opener && opener.focus) opener.focus({ preventScroll: true });
  }

  function show(i) {
    index = Math.max(0, Math.min(i, cards.length - 1));
    cards.forEach(function (c, k) {
      c.classList.toggle("on", k === index);
      c.setAttribute("aria-hidden", k === index ? "false" : "true");
    });
    Array.prototype.forEach.call(progress.children, function (bar, k) {
      bar.className = k < index ? "done" : "";
      bar.firstChild.style.transform = k < index ? "scaleX(1)" : "scaleX(0)";
    });
    made.classList.toggle("show", index === cards.length - 1);
    live.textContent = labels.card.replace("{n}", index + 1).replace("{total}", cards.length) +
      ". " + (cards[index].getAttribute("aria-label") || "");
    elapsed = 0;
    start();
  }

  function start() {
    stop();
    if (paused || held) return;
    startedAt = performance.now();
    frame = requestAnimationFrame(tick);
  }

  function stop() {
    if (frame) cancelAnimationFrame(frame);
    if (startedAt) elapsed += performance.now() - startedAt;
    frame = 0;
    startedAt = 0;
  }

  function tick(now) {
    var p = (elapsed + now - startedAt) / DURATION;
    var bar = progress.children[index];
    if (bar) bar.firstChild.style.transform = "scaleX(" + Math.min(p, 1) + ")";
    if (p >= 1) { elapsed = 0; startedAt = 0; next(); return; }
    frame = requestAnimationFrame(tick);
  }

  function next() {
    if (index < cards.length - 1) show(index + 1);
    else close(false);
  }

  function prev() {
    show(index - 1);
  }

  function setPaused(value) {
    paused = value;
    pauseBtn.classList.toggle("paused", paused);
    pauseBtn.setAttribute("aria-label", paused ? labels.play : labels.pause);
    if (paused) stop(); else if (current) start();
  }

  // Tocar = avanzar/volver. Mantener pulsado = pausa mientras se mantiene.
  function bindTap(el, action) {
    var timer = 0, wasHold = false;
    el.addEventListener("pointerdown", function () {
      wasHold = false;
      timer = setTimeout(function () { wasHold = true; held = true; stop(); }, HOLD_MS);
    });
    function release() {
      clearTimeout(timer);
      if (held) { held = false; start(); }
    }
    el.addEventListener("pointerup", release);
    el.addEventListener("pointercancel", release);
    el.addEventListener("pointerleave", release);
    el.addEventListener("click", function (e) {
      e.preventDefault();
      if (wasHold) { wasHold = false; return; }
      action();
    });
    el.addEventListener("contextmenu", function (e) { e.preventDefault(); });
  }
  bindTap(player.querySelector(".tap.next"), next);
  bindTap(player.querySelector(".tap.prev"), prev);
  pauseBtn.addEventListener("click", function () { setPaused(!paused); });
  player.querySelector(".close").addEventListener("click", function () { close(false); });

  player.addEventListener("keydown", function (e) {
    if (e.key === "ArrowRight") { e.preventDefault(); next(); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); prev(); }
    else if (e.key === "Escape") { e.preventDefault(); close(false); }
    else if (e.key === " " && e.target === player) { e.preventDefault(); setPaused(!paused); }
  });

  document.addEventListener("visibilitychange", function () {
    if (!current) return;
    if (document.hidden) stop(); else start();
  });

  Array.prototype.forEach.call(document.querySelectorAll("[data-story]"), function (tile) {
    tile.addEventListener("click", function () { open(tile.getAttribute("data-story"), false); });
  });

  function route() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (id && template(id)) { if (id !== current) open(id, true); }
    else if (current) close(true);
  }
  window.addEventListener("popstate", route);
  window.addEventListener("hashchange", route);
  route();

  // Gancho para pruebas automáticas.
  window.rebobinado = { open: open, close: close, next: next, prev: prev,
    pause: function () { setPaused(true); }, show: show,
    state: function () { return { story: current, card: index, cards: cards.length, paused: paused }; } };
})();
