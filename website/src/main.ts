import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Method { nodes: number; layout: number[]; q: number }
interface Route { seed: number; n: number; m: number; pois: [number, number][]; eq6: Method; order: Method; dp: { layout: number[]; q: number }; R: number }
interface Series { key: string; lenses: number; routes: number; geometric_mean_R: number; ci95_R: [number, number] }
type Data = StudyData & { routes: Route[]; series: Series[]; sources: Record<string, string> };

const PREFS_KEY = "detail-lenses-prefs";
const ROWS = "results/extension/primary-n8.jsonl";
const SVG = "http://www.w3.org/2000/svg";
const TILE = 100;

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const plate = document.querySelector<HTMLElement>("#plate")!;
const caseBox = document.querySelector<HTMLElement>("#case")!;
const chart = document.querySelector<HTMLElement>("#chart")!;

// Tile centres of the 16 ring tiles of the 5 x 5 page, y up, clockwise from the top-left tile (PROTOCOL.md).
const SLOTS: [number, number][] = [
  ...[0, 1, 2, 3, 4].map((x) => [x + 0.5, 4.5] as [number, number]),
  ...[1, 2, 3, 4].map((y) => [4.5, 4.5 - y] as [number, number]),
  ...[1, 2, 3, 4].map((x) => [4.5 - x, 0.5] as [number, number]),
  ...[1, 2, 3].map((y) => [0.5, 0.5 + y] as [number, number]),
];
const sx = (x: number) => x * TILE;
const sy = (y: number) => (5 - y) * TILE;
const fmt = (v: number) => v.toLocaleString("en-US");

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>, parent?: Element, text?: string): SVGElementTagNameMap[K] {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  parent?.appendChild(node);
  return node;
}

function drawPlate(r: Route, shown: number): void {
  const svg = el("svg", { viewBox: "0 0 500 500", "aria-hidden": "true", focusable: "false" });
  for (let i = 0; i < 25; i++) {
    const x = i % 5, y = Math.floor(i / 5);
    const ring = x === 0 || y === 0 || x === 4 || y === 4;
    el("rect", { x: x * TILE, y: y * TILE, width: TILE, height: TILE, class: ring ? "tile ring" : "tile map" }, svg);
  }
  const route = r.pois.map(([x, y]) => `${sx(x)},${sy(y)}`).join(" ");
  el("polyline", { points: route, class: "route" }, svg);
  const layout = r.dp.layout;
  for (let i = 0; i < shown; i++) {
    const [px, py] = r.pois[i];
    const [cx, cy] = SLOTS[layout[i]];
    el("line", { x1: sx(px), y1: sy(py), x2: sx(cx), y2: sy(cy), class: "leader" }, svg);
  }
  r.pois.forEach(([x, y]) => el("circle", { cx: sx(x), cy: sy(y), r: 9, class: "poi" }, svg));
  for (let i = 0; i < shown; i++) {
    const [cx, cy] = SLOTS[layout[i]];
    el("rect", { x: sx(cx) - 40, y: sy(cy) - 40, width: 80, height: 80, rx: 6, class: "lens" }, svg);
    el("text", { x: sx(cx), y: sy(cy) + 13, class: "lens-num", "text-anchor": "middle" }, svg, String(i + 1));
  }
  plate.replaceChildren(svg);
  plate.setAttribute("aria-label", `Route seed ${r.seed}: ${r.n} points of interest joined in route order; lenses ${shown === r.n ? "on" : `1 to ${shown} of ${r.n} on`} border slots ${layout.slice(0, shown).join(", ")}.`);
}

function drawChart(series: Series[]): void {
  const w = 640, h = 230, x0 = 120, x1 = 600, top = 40, gap = 56;
  const x = (v: number) => x0 + v * (x1 - x0);
  const svg = el("svg", { viewBox: `0 0 ${w} ${h}`, "aria-hidden": "true", focusable: "false" });
  el("line", { x1: x(0), y1: 20, x2: x(0), y2: h - 30, class: "axis" }, svg);
  el("line", { x1: x(1), y1: 20, x2: x(1), y2: h - 30, class: "axis" }, svg);
  el("line", { x1: x(0.7), y1: 20, x2: x(0.7), y2: h - 30, class: "target" }, svg);
  el("text", { x: x(0), y: h - 8, "text-anchor": "middle", class: "tick" }, svg, "0");
  el("text", { x: x(1), y: h - 8, "text-anchor": "middle", class: "tick" }, svg, "1");
  el("text", { x: x(0.7), y: 14, "text-anchor": "middle", class: "tick" }, svg, "target 0.70");
  series.forEach((s, i) => {
    const y = top + i * gap;
    const lead = s.lenses === 8 ? " lead" : "";
    el("text", { x: 8, y: y + 5, class: "row-label" }, svg, `${s.lenses} lenses`);
    el("line", { x1: x(s.ci95_R[0]), y1: y, x2: x(s.ci95_R[1]), y2: y, class: "ci" + lead }, svg);
    el("circle", { cx: x(s.geometric_mean_R), cy: y, r: 7, class: "dot" + lead }, svg);
    el("text", { x: x(s.ci95_R[1]) + 12, y: y + 5, class: "value" + lead }, svg, s.geometric_mean_R.toFixed(3));
  });
  chart.replaceChildren(svg);
}

function render(data: Data): void {
  const routes = data.routes;
  const byR = [...routes].sort((a, b) => a.R - b.R);
  const rank = new Map(byR.map((r, i) => [r.seed, i + 1]));
  const picks: Record<string, Route> = { largest: byR[0], middle: byR[Math.floor(byR.length / 2) - 1], smallest: byR[byR.length - 1] };
  const prefs = readPrefs(PREFS_KEY, { seed: picks.middle.seed });
  let current = routes.find((r) => r.seed === Number(prefs.seed)) ?? picks.middle;
  let shown = current.n;

  caseBox.innerHTML = `
    <h3 id="case-title"></h3>
    <div class="picks" role="group" aria-label="Shortcuts by nodes ratio">
      <button type="button" data-pick="largest" aria-pressed="false">Largest cut</button>
      <button type="button" data-pick="middle" aria-pressed="false">Middle route</button>
      <button type="button" data-pick="smallest" aria-pressed="false">Smallest cut</button>
    </div>
    <label class="field" for="route-select">Route<select id="route-select"></select></label>
    <div class="bars" role="region" aria-label="Nodes processed on this route">
      <div class="bar-row"><span class="bar-label">Equation 6 search</span><span class="bar-value mono" id="eq6-nodes"></span><span class="bar eq6" id="eq6-bar"></span></div>
      <div class="bar-row"><span class="bar-label">Order-aware search</span><span class="bar-value mono" id="order-nodes"></span><span class="bar order" id="order-bar"></span></div>
    </div>
    <dl class="pair-list facts">
      <dt>Nodes ratio R</dt><dd class="mono" id="case-r"></dd>
      <dt>Rank by R</dt><dd id="case-rank"></dd>
      <dt>Layout cost</dt><dd id="case-q"></dd>
      <dt>Slots, route order</dt><dd class="mono" id="case-slots"></dd>
    </dl>
    <div class="playback">
      <button type="button" id="play">Play lens order</button>
      <button type="button" id="pause">Pause</button>
      <p id="playstate" aria-live="polite"></p>
    </div>
    <p><button type="button" id="export" class="primary">Export route record</button></p>`;

  const select = caseBox.querySelector<HTMLSelectElement>("#route-select")!;
  select.append(...routes.map((r) => new Option(`Seed ${r.seed}, R ${r.R.toFixed(3)}`, String(r.seed))));
  const playBtn = caseBox.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = caseBox.querySelector<HTMLButtonElement>("#pause")!;
  const playstate = caseBox.querySelector<HTMLElement>("#playstate")!;
  if (reducedMotion.matches) { playBtn.hidden = true; pauseBtn.hidden = true; }
  const text = (id: string, v: string) => { caseBox.querySelector<HTMLElement>(id)!.textContent = v; };

  const playback = new Playback(current.n, 600, (i) => { shown = i + 1; drawPlate(current, shown); }, (s) => {
    playstate.textContent = s === "playing" ? "Playing: lenses placed in route order" : s === "paused" ? `Lens playback paused at lens ${shown} of ${current.n}` : `All ${current.n} lenses placed`;
  });

  function show(r: Route): void {
    current = r;
    shown = r.n;
    playback.pause();
    playback.jump(r.n - 1);
    select.value = String(r.seed);
    const same = Math.abs(r.eq6.q - r.dp.q) <= 1e-9 && Math.abs(r.order.q - r.dp.q) <= 1e-9;
    text("#case-title", `Route seed ${r.seed}`);
    text("#eq6-nodes", `${fmt(r.eq6.nodes)} nodes`);
    text("#order-nodes", `${fmt(r.order.nodes)} nodes`);
    const max = Math.max(r.eq6.nodes, r.order.nodes);
    caseBox.querySelector<HTMLElement>("#eq6-bar")!.style.setProperty("--w", `${(100 * r.eq6.nodes) / max}%`);
    caseBox.querySelector<HTMLElement>("#order-bar")!.style.setProperty("--w", `${(100 * r.order.nodes) / max}%`);
    text("#case-r", r.R.toFixed(3));
    text("#case-rank", `${rank.get(r.seed)} of ${routes.length} (1 is the largest cut)`);
    text("#case-q", same ? "Same in both searches and the dynamic program" : "Differs from the dynamic program");
    text("#case-slots", r.dp.layout.join(", "));
    playstate.textContent = `All ${r.n} lenses placed`;
    caseBox.querySelectorAll<HTMLButtonElement>("[data-pick]").forEach((b) => b.setAttribute("aria-pressed", String(picks[b.dataset.pick!].seed === r.seed)));
    writePrefs(PREFS_KEY, { seed: r.seed });
  }

  caseBox.querySelectorAll<HTMLButtonElement>("[data-pick]").forEach((b) => b.addEventListener("click", () => show(picks[b.dataset.pick!])));
  select.addEventListener("change", () => show(routes.find((r) => String(r.seed) === select.value) ?? current));
  playBtn.addEventListener("click", () => { playback.jump(0); playback.play(); });
  pauseBtn.addEventListener("click", () => playback.pause());
  caseBox.querySelector("#export")!.addEventListener("click", () => {
    const r = current;
    downloadJson(`detail-lens-route-${r.seed}.json`, {
      kind: "detail-lens route record", seed: r.seed, lenses: r.n, slots: r.m, eq6: r.eq6, order: r.order, dp: r.dp, R: r.R,
      same_optimum: Math.abs(r.eq6.q - r.dp.q) <= 1e-9 && Math.abs(r.order.q - r.dp.q) <= 1e-9,
      source: { file: ROWS, sha256: data.sources[ROWS] },
    }, data, ["C2", "C3", "C4"]);
  });
  show(current);
  drawChart(data.series);
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.routes) || !data.routes.length || !Array.isArray(data.series)) throw new Error("unexpected data shape");
    render(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = `Saved results loaded: ${data.routes.length} routes`;
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
