/* Crawley Mesh Community - meshsim.js
 *
 * Animates flood and direct packets on the mesh diagram in the FAQ answer
 * 'How does it work?', reading the nodes and links from the SVG markup,
 * and highlights the step being played in the list above the diagram.
 * Each step becomes a button that plays it from its start.
 * Adds a pause/play button, doesn't autoplay with prefers-reduced-motion,
 * and pauses when off screen or when the tab is hidden.
 */
(() => {
  "use strict";

  const fig = document.querySelector("[data-meshsim]");
  if (!fig || !window.requestAnimationFrame) return;

  const NS = "http://www.w3.org/2000/svg";
  const svg = fig.querySelector("svg");
  const fxLayer = svg.querySelector(".ms-fx");
  const routeLayer = svg.querySelector(".ms-route");
  const stepEls = fig.querySelectorAll(".meshsim__step");
  const foot = fig.querySelector(".meshsim__foot");
  const legend = fig.querySelector(".meshsim__legend");
  const hint = fig.querySelector(".meshsim__hint");

  /* --- Read the network from the markup --------------------------------- */

  const nodes = {};
  svg.querySelectorAll(".ms-node").forEach((el) => {
    const [x, y] = el.getAttribute("transform").match(/[\d.]+/g).map(Number);
    nodes[el.dataset.id] = {
      x,
      y,
      repeater: el.classList.contains("ms-node--rpt"),
      nbrs: [],
    };
  });
  svg.querySelectorAll(".ms-link").forEach((line) => {
    nodes[line.dataset.a].nbrs.push(line.dataset.b);
    nodes[line.dataset.b].nbrs.push(line.dataset.a);
  });

  /* --- Timing ------------------------------------------------------------ */

  const AIR = 700; // ms a packet spends on air per hop
  const RIPPLE = 650; // ms a transmit ripple lasts
  const MARK = 1500; // ms a ✓ / × mark stays up
  const HOLD = 2200; // ms to hold after each step
  const GAP = 1200; // ms pause before the loop restarts
  // ms each repeater waits before rebroadcasting.
  const DELAY = { r1: 450, r2: 550, r3: 300, r4: 220 };
  const delayOf = (id) => DELAY[id] ?? 250;

  /* --- Simulators: they return a list of timed visual events ------------- */

  const hop = (from, to, t, kind, fate) => ({ type: "hop", from, to, t, kind, fate });

  /**
   * Flood: each repeater rebroadcasts a packet once and drops later copies.
   * to: a node id, or "*" for everyone (channel messages).
   */
  function flood(from, to, kind) {
    const ev = [];
    const seen = new Set([from]);
    const delivered = new Set();
    let firstPath = null;
    let end = 0;
    const queue = [{ node: from, t: 0, prev: null, path: [] }];

    while (queue.length) {
      queue.sort((a, b) => a.t - b.t);
      const tx = queue.shift();
      ev.push({ type: "ripple", node: tx.node, t: tx.t, kind });

      for (const n of nodes[tx.node].nbrs) {
        if (n === tx.prev) continue; // skip the node it came from
        const arrive = tx.t + AIR;
        end = Math.max(end, arrive);

        if (nodes[n].repeater) {
          if (seen.has(n)) {
            ev.push(hop(tx.node, n, tx.t, kind, "dup"));
            ev.push({ type: "mark", node: n, t: arrive, sym: "×", cls: "dup" });
          } else {
            seen.add(n);
            ev.push(hop(tx.node, n, tx.t, kind, "ok"));
            queue.push({ node: n, t: arrive + delayOf(n), prev: tx.node, path: [...tx.path, n] });
          }
          continue;
        }

        const wanted = to === "*" ? n !== from : n === to;
        if (!wanted) {
          ev.push(hop(tx.node, n, tx.t, kind, "faint")); // heard, not for them
        } else if (delivered.has(n)) {
          ev.push(hop(tx.node, n, tx.t, kind, "dup"));
          ev.push({ type: "mark", node: n, t: arrive, sym: "×", cls: "dup" });
        } else {
          delivered.add(n);
          ev.push(hop(tx.node, n, tx.t, kind, "ok"));
          ev.push({ type: "mark", node: n, t: arrive, sym: "✓", cls: "ok" });
          if (n === to) firstPath = { path: tx.path, t: arrive };
        }
      }
    }
    return { ev, end, firstPath };
  }

  /**
   * Direct: everyone in range hears each hop, but only the next repeater on
   * the packet's route passes it on.
   */
  function direct(from, path, to, kind, t0 = 0) {
    const ev = [];
    const route = [from, ...path, to];
    let t = t0;
    for (let i = 0; i < route.length - 1; i++) {
      const node = route[i];
      const next = route[i + 1];
      ev.push({ type: "ripple", node, t, kind });
      for (const n of nodes[node].nbrs) {
        if (n === route[i - 1]) continue;
        ev.push(hop(node, n, t, kind, n === next ? "ok" : "faint"));
      }
      t += AIR;
      if (next === to) ev.push({ type: "mark", node: to, t, sym: "✓", cls: "ok" });
      else t += delayOf(next);
    }
    return { ev, end: t };
  }

  /* --- The story ---------------------------------------------------------- */

  // Routing matches MeshCore's src/Mesh.cpp, src/helpers/BaseChatMesh.cpp, and docs/faq.md.
  // The path is the one the first copy takes, each way.
  const flooded = flood("u1", "u2", "flood");
  const acked = flood("u2", "u1", "ack");
  if (!flooded.firstPath || !acked.firstPath) return;
  const path = flooded.firstPath.path;
  acked.ev.push({ type: "route", t: acked.firstPath.t });
  const sent = direct("u1", path, "u2", "direct");
  const sentAck = direct("u2", acked.firstPath.path, "u1", "ack", sent.end + 500);

  // One step per item in the list above the diagram.
  // route: the path is highlighted from the start of the step.
  const steps = [
    // Flood: a first message, with no path known.
    flooded,
    // Path found: the ack floods back, carrying the path.
    acked,
    // Direct: the next message and its ack follow the path.
    { ev: sent.ev.concat(sentAck.ev), end: sentAck.end, route: true },
    // Channel: floods to everyone, with no ack.
    flood("u3", "*", "flood"),
  ];

  /* --- Rendering ---------------------------------------------------------- */

  const el = (tag, attrs, parent = fxLayer) => {
    const node = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    parent.append(node);
    return node;
  };

  // Messages are envelopes (filled for flood, outlined for direct); an ack is a tick.
  function packetShape(kind, fate) {
    const cls = `ms-pkt ms-pkt--${kind}${fate === "faint" ? " ms-pkt--faint" : ""}`;
    if (kind === "ack") return el("path", { class: cls, d: "M-4.5 0.5 -1.5 3.5 4.5 -3.5" });
    const envelope = el("g", { class: cls });
    el("rect", { class: "ms-env__body", x: -7, y: -4.75, width: 14, height: 9.5, rx: 1.25 }, envelope);
    el("path", { class: "ms-env__flap", d: "M-6.3 -4.1 0 0.9 6.3 -4.1" }, envelope);
    return envelope;
  }

  let stepIndex = -1;
  let events = [];
  let stepEnd = 0;
  let clock = 0; // ms into the current step
  const live = new Map(); // event index -> SVG element
  let routeShown = false;

  function drawRoute() {
    const ids = ["u1", ...path, "u2"];
    el("polyline", { class: "ms-route-line", points: ids.map((id) => `${nodes[id].x},${nodes[id].y}`).join(" ") }, routeLayer);
    routeShown = true;
  }

  function startStep(i) {
    stepIndex = i;
    const step = steps[i];
    events = step.ev;
    stepEnd = step.end + HOLD + (i === steps.length - 1 ? GAP : 0);
    clock = 0;
    live.forEach((node) => node.remove());
    live.clear();
    routeLayer.replaceChildren();
    routeShown = false;
    if (step.route) drawRoute();
    stepEls.forEach((li, k) => {
      li.classList.toggle("is-current", k === i);
      if (k === i) jumps[k].setAttribute("aria-current", "step");
      else jumps[k].removeAttribute("aria-current");
    });
  }

  function render() {
    events.forEach((e, k) => {
      if (e.type === "route") {
        if (clock >= e.t && !routeShown) drawRoute();
        return;
      }
      const span = e.type === "hop" ? AIR : e.type === "ripple" ? RIPPLE : MARK;
      const p = (clock - e.t) / span;
      let node = live.get(k);

      if (p < 0 || p > 1) {
        if (node) {
          node.remove();
          live.delete(k);
        }
        return;
      }

      if (e.type === "hop") {
        if (!node) live.set(k, (node = packetShape(e.kind, e.fate)));
        const a = nodes[e.from];
        const b = nodes[e.to];
        const x = a.x + (b.x - a.x) * p;
        const y = a.y + (b.y - a.y) * p;
        node.setAttribute("transform", `translate(${x} ${y})`);
      } else if (e.type === "ripple") {
        if (!node) live.set(k, (node = el("circle", { class: `ms-ripple ms-ripple--${e.kind}`, cx: nodes[e.node].x, cy: nodes[e.node].y })));
        node.setAttribute("r", 10 + 30 * p);
        node.setAttribute("opacity", (0.7 * (1 - p)).toFixed(3));
      } else if (e.type === "mark") {
        if (!node) {
          // ✓ goes bottom right, × bottom left.
          const n = nodes[e.node];
          const dx = (n.repeater ? 11 : 13) * (e.cls === "dup" ? -1 : 1);
          live.set(k, (node = el("text", { class: `ms-mark ms-mark--${e.cls}`, x: n.x + dx, y: n.y + 15, "text-anchor": dx < 0 ? "end" : "start" })));
          node.textContent = e.sym;
        }
        node.setAttribute("opacity", p > 0.75 ? ((1 - p) * 4).toFixed(3) : 1);
      }
    });
  }

  /* --- Play / pause ------------------------------------------------------- */

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  let playing = !reduceMotion.matches;
  let onScreen = true;
  let raf = 0;
  let last = 0;

  function tick(now) {
    clock += Math.min(now - last, 100); // at most 100 ms per frame
    last = now;
    if (clock >= stepEnd) startStep((stepIndex + 1) % steps.length);
    render();
    raf = requestAnimationFrame(tick);
  }

  function update() {
    const run = playing && onScreen && !document.hidden;
    if (run && !raf) {
      if (stepIndex < 0) startStep(0);
      last = performance.now();
      raf = requestAnimationFrame(tick);
    } else if (!run && raf) {
      cancelAnimationFrame(raf);
      raf = 0;
    }
    button.textContent = playing ? "Pause" : "Play";
    button.setAttribute("aria-label", `${playing ? "Pause" : "Play"} animation`);
  }

  const button = document.createElement("button");
  button.type = "button";
  button.className = "meshsim__toggle";
  button.addEventListener("click", () => {
    playing = !playing;
    update();
  });
  foot.insertBefore(button, hint);
  legend.hidden = false;
  hint.hidden = false;

  // Each step becomes a button that plays it from its start.
  const jumps = [...stepEls].map((li, i) => {
    const jump = document.createElement("button");
    jump.type = "button";
    jump.className = "meshsim__jump";
    jump.append(...li.childNodes);
    jump.addEventListener("click", () => {
      startStep(i);
      playing = true;
      update();
    });
    li.append(jump);
    return jump;
  });

  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => {
      onScreen = entry.isIntersecting;
      update();
    }).observe(fig);
  }
  document.addEventListener("visibilitychange", update);

  update();
})();
