import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { rulers, gainChart, MODEL_NAMES, type Case, type Chart } from "./draw";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const PREFS_KEY = "study-097-prefs";
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

interface Prefs { user: number | null; cmp: "poprec" | "transition" }

const fmtRank = (r: number) => (Number.isInteger(r) ? r.toLocaleString("en-US") : r.toLocaleString("en-US", { minimumFractionDigits: 1 }));
const inTop = (r: number) => r < 10;

function claimText(data: StudyData, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return c.text;
}

function render(data: StudyData): void {
  const cases = data.cases as Case[];
  const groups = data.groups as Record<string, string>;
  const N = data.catalogue_items as number;
  for (const id of ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9"]) $(`#claim-${id.toLowerCase()}`).textContent = claimText(data, id);
  $("#hero-finding").textContent = claimText(data, "C1");

  const prefs = readPrefs<Prefs>(PREFS_KEY, { user: null, cmp: "poprec" });
  let current = cases.find((c) => c.user === prefs.user) ?? cases[0];
  let cmp: Prefs["cmp"] = prefs.cmp === "transition" ? "transition" : "poprec";

  const hero = cases[0];
  $("#hero-rulers").innerHTML = rulers(hero, "poprec", N, `hero-${hero.user}`);
  $("#hero-case-caption").textContent = `Saved case, user ${hero.user}. SASRec scores ${fmtRank(hero.ranks.sasrec.sampled)} of the 100 sampled items above the true item, so it is in the top 10; in the full catalogue of ${N.toLocaleString("en-US")} items it scores ${fmtRank(hero.ranks.sasrec.full)} above it.`;

  const list = $("#case-list");
  list.innerHTML = Object.entries(groups).map(([g, label]) => {
    const btns = cases.filter((c) => c.group === g).map((c) => `<button type="button" class="case" data-user="${c.user}" aria-pressed="false">User ${c.user}</button>`).join("");
    return `<div class="case-group"><p class="group-label">${label}</p><div class="case-row">${btns}</div></div>`;
  }).join("");

  const radios = [...document.querySelectorAll<HTMLInputElement>("input[name=cmp]")];
  radios.forEach((r) => { r.checked = r.value === cmp; });

  function show(c: Case): void {
    current = c;
    list.querySelectorAll<HTMLButtonElement>("button.case").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.user) === c.user)));
    $("#case-title").textContent = `User ${c.user}, true item ${c.target}`;
    $("#case-group").textContent = groups[c.group];
    $("#bench-rulers").innerHTML = rulers(c, cmp, N, `bench-${c.user}`);
    const rows = (["sasrec", cmp] as const).map((m) => {
      const r = c.ranks[m];
      return `<tr><th scope="row">${MODEL_NAMES[m]}</th><td>${fmtRank(r.sampled)}</td><td>${inTop(r.sampled) ? "yes" : "no"}</td><td>${fmtRank(r.full)}</td><td>${inTop(r.full) ? "yes" : "no"}</td></tr>`;
    }).join("");
    $("#rank-table").innerHTML = `<caption>Items scored above the true item (0 is first place; a half counts a tie as half above)</caption><thead><tr><th scope="col">Model</th><th scope="col">Among 100 sampled</th><th scope="col">Top 10</th><th scope="col">Full catalogue</th><th scope="col">Top 10</th></tr></thead><tbody>${rows}</tbody>`;
    const s = c.ranks.sasrec, o = c.ranks[cmp];
    const lead = (a: number, b: number) => (a < b ? "SASRec ranks it higher" : a > b ? `${MODEL_NAMES[cmp]} ranks it higher` : "the two tie");
    const sampledLead = lead(s.sampled, o.sampled), fullLead = lead(s.full, o.full);
    $("#case-reading").textContent = sampledLead === fullLead
      ? `Among 100 sampled items and in the full catalogue alike, ${fullLead}.`
      : `Among 100 sampled items ${sampledLead}; in the full catalogue ${fullLead}.`;
    writePrefs(PREFS_KEY, { user: c.user, cmp });
  }

  list.addEventListener("click", (e) => {
    const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button.case");
    if (!b) return;
    playback.pause();
    show(cases.find((c) => c.user === Number(b.dataset.user))!);
  });
  radios.forEach((r) => r.addEventListener("change", () => { cmp = r.value === "transition" ? "transition" : "poprec"; show(current); }));

  $("#export").addEventListener("click", () => {
    downloadJson(`case-user-${current.user}.json`, {
      kind: "case-card",
      user: current.user,
      target: current.target,
      group: current.group,
      comparison: cmp,
      ranks: current.ranks,
      top10: Object.fromEntries(Object.entries(current.ranks).map(([m, r]) => [m, { sampled: inTop(r.sampled), full: inTop(r.full) }])),
      per_user_sha256: data.per_user_sha256,
    }, data, ["C1", "C3", "C5"]);
  });

  const playBtn = $<HTMLButtonElement>("#play"), pauseBtn = $<HTMLButtonElement>("#pause"), playState = $("#playstate");
  const playback = new Playback(cases.length, 1600, (i) => show(cases[i]), (st) => {
    playState.textContent = st;
    playBtn.hidden = st === "playing" || reducedMotion.matches;
    pauseBtn.hidden = st !== "playing";
  });
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.addEventListener("click", () => { playback.jump(cases.indexOf(current)); playback.play(); });
  pauseBtn.addEventListener("click", () => playback.pause());

  show(current);

  const chart = data.chart as Chart;
  $("#gain-chart").innerHTML = gainChart(chart);
  $("#chart-caption").textContent = claimText(data, "C2");
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cases) || typeof data.chart !== "object") throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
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
