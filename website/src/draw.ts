// SVG for the two rank rulers and the gain interval chart. Colours come from CSS custom properties so dark mode follows.
export type Model = "sasrec" | "poprec" | "transition";
export interface Case { user: number; target: number; group: string; ranks: Record<Model, { full: number; sampled: number }> }
export interface Interval { value: number; low: number; high: number }
export interface Chart { full: Interval; sampled: Interval; difference: Interval; margin: number; verdict: string }

export const MODEL_NAMES: Record<Model, string> = { sasrec: "SASRec", poprec: "PopRec", transition: "Transition control" };

const W = 640, L = 16, R = 16;
const fmt = (r: number) => (Number.isInteger(r) ? r.toLocaleString("en-US") : r.toFixed(1));

// Ranks are counts of items scored above the true item, so 0 is first place; log10(rank + 1) puts 0 at the left edge.
function logX(rank: number, maxRank: number): number {
  return L + (Math.log10(rank + 1) / Math.log10(maxRank + 1)) * (W - L - R);
}

// Labels near the right edge are anchored at their end so they never run past the drawing.
function label(px: number, y: number, text: string, cls: string): string {
  const anchor = px > W - 160 ? "end" : px < L + 40 ? "start" : "middle";
  return `<text x="${px}" y="${y}" class="${cls}" text-anchor="${anchor}">${text}</text>`;
}

export function rulers(c: Case, cmp: Model, catalogue: number, idBase: string): string {
  const x = (r: number) => logX(r, catalogue);
  const cut = x(9.5);
  const ticks = [0, 10, 100, 1000, 10000].filter((t) => t <= catalogue);
  const rows = [
    { key: "sampled" as const, label: "Among 100 sampled items", y: 62, end: x(100) },
    { key: "full" as const, label: `Full catalogue, ${catalogue.toLocaleString("en-US")} items`, y: 150, end: x(catalogue) },
  ];
  const s = c.ranks.sasrec, o = c.ranks[cmp];
  const marks = rows.map((row) => {
    const sx = x(s[row.key]), ox = x(o[row.key]);
    return `
      <text x="${L}" y="${row.y - 34}" class="r-label">${row.label}</text>
      <line x1="${L}" y1="${row.y}" x2="${row.end}" y2="${row.y}" class="r-line"/>
      <line x1="${row.end}" y1="${row.y - 6}" x2="${row.end}" y2="${row.y + 6}" class="r-line"/>
      <circle cx="${ox}" cy="${row.y}" r="7" class="m-cmp"/>
      <circle cx="${sx}" cy="${row.y}" r="5" class="m-sasrec"/>
      ${label(sx, row.y + 24, `SASRec ${fmt(s[row.key])}`, "r-val")}
      ${label(ox, row.y - 12, `${MODEL_NAMES[cmp]} ${fmt(o[row.key])}`, "r-val r-cmp")}`;
  }).join("");
  const tickMarks = ticks.map((t) => `<line x1="${x(t)}" y1="178" x2="${x(t)}" y2="184" class="r-tick"/><text x="${x(t)}" y="200" class="r-tick-label" text-anchor="middle">${t.toLocaleString("en-US")}</text>`).join("");
  // The cut is drawn in one segment per ruler, starting below that ruler's label, so it never crosses the label text.
  const cutMarks = [[40, 92], [126, 174]].map(([y1, y2]) => `<rect x="${L}" y="${y1}" width="${cut - L}" height="${y2 - y1}" class="cut-band"/><line x1="${cut}" y1="${y1}" x2="${cut}" y2="${y2}" class="cut"/>`).join("");
  const title = `Rank rulers for user ${c.user}`;
  const desc = `Items scored above the true item. Among 100 sampled items: SASRec ${fmt(s.sampled)}, ${MODEL_NAMES[cmp]} ${fmt(o.sampled)}. In the full catalogue: SASRec ${fmt(s.full)}, ${MODEL_NAMES[cmp]} ${fmt(o.full)}. The top-10 cut is marked on both.`;
  return `<svg viewBox="0 0 ${W} 222" role="img" aria-labelledby="${idBase}-t ${idBase}-d" class="rulers">
    <title id="${idBase}-t">${title}</title><desc id="${idBase}-d">${desc}</desc>
    ${cutMarks}
    <text x="${cut + 6}" y="170" class="cut-label">top-10 cut</text>
    ${marks}
    ${tickMarks}
    <text x="${W - R}" y="218" class="r-tick-label" text-anchor="end">items scored above the true item, log scale</text>
  </svg>
  <table class="mobile-rank-values">
    <caption>Items scored above the true item. The shaded area marks the top 10 on each log-scale ruler.</caption>
    <thead><tr><th scope="col">Model</th><th scope="col">Sampled</th><th scope="col">Full</th></tr></thead>
    <tbody>
      <tr><th scope="row"><span class="rank-dot" aria-hidden="true"></span>SASRec</th><td>${fmt(s.sampled)}</td><td>${fmt(s.full)}</td></tr>
      <tr><th scope="row"><span class="rank-dot ring" aria-hidden="true"></span>${MODEL_NAMES[cmp]}</th><td>${fmt(o.sampled)}</td><td>${fmt(o.full)}</td></tr>
    </tbody>
  </table>`;
}

function gainPlot(ch: Chart, compact: boolean): string {
  const width = compact ? 280 : W, height = compact ? 270 : 204;
  const lo = 0, hi = 1.6, X0 = compact ? 18 : 150, X1 = width - 24;
  const axis = compact ? 246 : 172;
  const id = compact ? "gain-phone" : "gain";
  const x = (v: number) => X0 + ((v - lo) / (hi - lo)) * (X1 - X0);
  const rows: [string, Interval, string][] = [
    ["Full ranking", ch.full, "G full"],
    ["100 sampled items", ch.sampled, "G sampled"],
    ["Difference D", ch.difference, "D"],
  ];
  const body = rows.map(([label, iv], i) => {
    const y = compact ? 53 + i * 66 : 44 + i * 52;
    const cls = i === 2 ? "iv iv-d" : "iv";
    return `<text x="${compact ? X0 : 0}" y="${compact ? y - 18 : y + 5}" class="c-label">${label}</text>
      <line x1="${x(iv.low)}" y1="${y}" x2="${x(iv.high)}" y2="${y}" class="${cls}"/>
      <line x1="${x(iv.low)}" y1="${y - 6}" x2="${x(iv.low)}" y2="${y + 6}" class="${cls}"/>
      <line x1="${x(iv.high)}" y1="${y - 6}" x2="${x(iv.high)}" y2="${y + 6}" class="${cls}"/>
      <circle cx="${x(iv.value)}" cy="${y}" r="5" class="iv-dot"/>
      <text x="${compact ? X0 : x(iv.value)}" y="${compact ? y + 23 : y - 12}" class="c-val" text-anchor="${compact ? "start" : "middle"}">${iv.value.toFixed(3)} (${iv.low.toFixed(3)} to ${iv.high.toFixed(3)})</text>`;
  }).join("");
  const ticks = [0, 0.4, 0.8, 1.2, 1.6].map((t) => `<line x1="${x(t)}" y1="${axis}" x2="${x(t)}" y2="${axis + 6}" class="r-tick"/><text x="${x(t)}" y="${axis + 21}" class="r-tick-label" text-anchor="middle">${t.toFixed(1)}</text>`).join("");
  const desc = `Relative NDCG@10 gain of SASRec over PopRec with 95% intervals. Full ranking ${ch.full.value.toFixed(3)}, 100 sampled items ${ch.sampled.value.toFixed(3)}, difference ${ch.difference.value.toFixed(3)} from ${ch.difference.low.toFixed(3)} to ${ch.difference.high.toFixed(3)}, against a margin of ${ch.margin.toFixed(2)}. Verdict: ${ch.verdict}.`;
  return `<svg viewBox="0 0 ${width} ${height}" role="img" aria-labelledby="${id}-t ${id}-d" class="gain ${compact ? "compact" : "wide"}">
    <title id="${id}-t">Relative gain over PopRec under each ranking, and their difference</title><desc id="${id}-d">${desc}</desc>
    <line x1="${x(0)}" y1="16" x2="${x(0)}" y2="${axis}" class="axis0"/>
    <line x1="${x(ch.margin)}" y1="16" x2="${x(ch.margin)}" y2="${axis}" class="cut"/>
    <text x="${x(ch.margin) + 6}" y="${axis - 6}" class="cut-label">margin ${ch.margin.toFixed(2)}</text>
    ${body}
    ${ticks}
  </svg>`;
}

export function gainChart(ch: Chart): string {
  return gainPlot(ch, false) + gainPlot(ch, true);
}
