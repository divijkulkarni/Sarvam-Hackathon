import { useState } from "react";
export const pct = (n: any) => (n == null ? "—" : (100 * n).toFixed(1) + "%");
const version = (j: any) => j.normalizationVersion ?? "legacy";
function view(j: any, mode: string) {
  return mode === "normalized" ? j : j.profiles?.[mode];
}
function threshold(j: any, b: any) {
  const cleanOnly = !j.config.levels.some((l: string) => l.includes("dB"));
  return [
    b.first
      ? "First observed failure at " +
        b.first +
        (b.last ? " after passing " + b.last : "")
      : b.last
        ? "No crossing in scored baseline and noise tests."
        : "No scored noise baseline.",
    cleanOnly ? "Noise robustness has not been established." : "",
    b.missing?.length
      ? "Unscored points (" + b.missing.join(", ") + "). Boundary uncertain."
      : "",
    b.recovery?.length
      ? "Non-monotonic results. Passed again at " + b.recovery.join(", ")
      : "",
  ]
    .filter(Boolean)
    .join(" ");
}
function cell(value: unknown) {
  if (typeof value !== "string") return value;
  const safe = /^\s*[=+@-]/.test(value) ? "'" + value : value;
  return /[",\r\n]/.test(safe) ? '"' + safe.replaceAll('"', '""') + '"' : safe;
}
export function save(j: any, csv = false, mode = "normalized") {
  const active = view(j, mode);
  const a = document.createElement("a");
  const s = csv
    ? [
        "condition,wer,cer,latency_s,rtf,errors,status,source,model,mode,language,seconds,run_id,product,project_owner,wer_fraction,wer_percent,cer_fraction,cer_percent,latency_seconds,rtf_ratio,snr_db,evaluation_mode,normalization_version,selected_status,wer_limit_fraction,first_failure,warning,risk_count,run_estimated_cost_inr",
        ...j.rows.map((r: any) => {
          const m = r[mode];
          return [
            r.label,
            r.normalized?.wer,
            r.normalized?.cer,
            r.latency,
            r.rtf,
            r.normalized?.errors,
            r.error ? "failed" : r.normalized ? "ok" : "unscored",
            j.config.source,
            j.config.model,
            j.config.mode,
            r.language,
            r.seconds,
            j.id,
            "VoiceBench AI",
            "Divij Kulkarni",
            m?.wer,
            m ? 100 * m.wer : null,
            m?.cer,
            m ? 100 * m.cer : null,
            r.latency,
            r.rtf,
            r.label.endsWith(" dB") ? parseFloat(r.label) : null,
            mode,
            version(j),
            r.error ? "failed" : m ? "ok" : "unscored",
            j.config.limit,
            active.boundary.first,
            r.warnings?.join(" "),
            r.risks?.length ?? r.riskCount,
            j.estimated,
          ]
            .map(cell)
            .join(",");
        }),
      ].join("\n")
    : JSON.stringify(
        {
          ...j,
          product: "VoiceBench AI",
          tagline: "Find where speech AI breaks.",
          projectOwner: "Divij Kulkarni",
          repository: "https://github.com/divijkulkarni/Sarvam-Hackathon",
          provider: j.config.source === "Live" ? "Sarvam AI" : null,
          normalizationVersion: version(j),
          evaluationMode: mode,
          selectedSummary: active.summary,
          selectedBoundary: active.boundary,
        },
        null,
        2,
      );
  a.href = URL.createObjectURL(
    new Blob([s], { type: csv ? "text/csv" : "application/json" }),
  );
  a.download =
    "voicebench-" + j.config.source + "-" + j.id + (csv ? ".csv" : ".json");
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
export function Report({ j, baseline }: any) {
  const [i, I] = useState(0),
    [profile, P] = useState("normalized"),
    [q, Q] = useState(""),
    [filter, F] = useState("all"),
    [metric, M] = useState("wer");
  const { rows, config: c } = j,
    mode = j.profiles ? profile : "normalized",
    { summary: s, boundary: b } = view(j, mode),
    prior = baseline && view(baseline, mode)?.summary,
    warnings = Array.from(
      new Set<string>(rows.flatMap((x: any) => x.warnings || [])),
    ),
    crossing = threshold(j, b),
    r = rows[i],
    m = r?.[profile];
  const values = rows.map((x: any) => x[mode]?.[metric]),
    max = Math.max(
      0.1,
      ...values.filter(Number.isFinite),
      metric === "wer" ? c.limit : 0,
    );
  const clean = rows[0]?.[mode]?.wer;
  const edits = rows
    .flatMap((x: any) => x[mode]?.alignment || [])
    .filter(([t]: any) => t !== "equal");
  const counts: Record<string, number> = {};
  for (const [, a, b] of edits) {
    let k = (a || "∅") + " → " + (b || "∅");
    counts[k] = (counts[k] || 0) + 1;
  }
  const risk = rows.reduce(
    (a: number, x: any) => a + (x.risks?.length ?? x.riskCount ?? 0),
    0,
  );
  return (
    <>
      <div className="print-heading">
        <img src="/voicebench.svg" width="38" alt="" />
        <div>
          <strong>VoiceBench AI</strong> · Find where speech AI breaks.
          <br />
          Benchmark report ·{" "}
          {c.source === "Live" ? "Sarvam AI" : "Illustrative sample"} · {j.id}
          <br />© 2026 Divij Kulkarni
        </div>
      </div>
      <div className="row split">
        <h3>
          {c.name} · {j.state}
        </h3>
        <div className="row">
          <button onClick={() => save(j, false, mode)}>JSON</button>
          <button onClick={() => save(j, true, mode)}>CSV</button>
          <a
            download="voicebench.md"
            href={
              "data:text/markdown;charset=utf-8," +
              encodeURIComponent(
                [
                  "# VoiceBench AI · " + c.source,
                  "Find where speech AI breaks.",
                  j.id,
                  c.model + " / " + c.mode + " / " + c.language,
                  "Estimated INR " + j.estimated.toFixed(3),
                  "Evaluation " + mode + " · " + version(j),
                  "WER limit " + pct(c.limit) + " · " + crossing,
                  ...warnings,
                  "Micro WER " + pct(s.micro),
                  "Macro WER " + pct(s.macro),
                  "Success " +
                    s.success +
                    " · Failed " +
                    s.failed +
                    " · Skipped " +
                    s.skipped,
                  ...rows.map(
                    (x: any) =>
                      "- " +
                      x.label +
                      " · " +
                      (x.error ||
                        "WER " +
                          pct(x[mode]?.wer) +
                          " · CER " +
                          pct(x[mode]?.cer)) +
                      " · flags " +
                      (x.risks?.length ?? x.riskCount ?? "—"),
                  ),
                  "© 2026 Divij Kulkarni",
                ].join("\n\n"),
              )
            }
          >
            Markdown
          </a>
          <button
            title="Disable Headers and footers in the print dialog to omit the local URL"
            onClick={() => window.print()}
          >
            Print / PDF
          </button>
        </div>
      </div>
      {c.source === "Sample" && (
        <p className="info">
          Illustrative sample · fixed example transcripts, independent of
          uploaded speech. No provider measurements.
        </p>
      )}
      <p>
        {c.model} · {c.mode} · {c.language} · {c.noise} noise · seed {c.seed} ·{" "}
        {s.success} successful · {s.failed} failed · {s.skipped} skipped ·{" "}
        {s.unscored} unscored · {j.requests} calls · ≈ ₹{j.estimated.toFixed(3)}{" "}
        {j.warning}
      </p>
      <p>
        Evaluation · {mode} · {version(j)}.{" "}
        {j.profiles &&
          "Enhanced uses fixed spelling, number and script rules independent of Studio normalization settings. Canonical edits can span several original words."}
      </p>
      {j.profiles && (
        <label className="interactive">
          Evaluation metric
          <select value={profile} onChange={(e) => P(e.target.value)}>
            {["normalized", "strict", "enhanced"].map((k) => (
              <option key={k}>{k}</option>
            ))}
          </select>
        </label>
      )}
      {warnings.map((w) => (
        <p key={w} className="info">
          {w}
        </p>
      ))}
      {baseline && baseline.id !== j.id && (
        <article>
          Model & configuration comparison · {mode} micro WER
          <p>
            {baseline.config.name} · {baseline.config.model} ·{" "}
            {baseline.config.language} ({baseline.config.source},{" "}
            {baseline.config.mode}) {pct(prior?.micro)} → {c.name} · {c.model} ·{" "}
            {c.language} ({c.source}, {c.mode}) {pct(s.micro)}
          </p>
          {version(j) !== version(baseline) ? (
            "Different normalization versions. Scores are not directly comparable."
          ) : prior &&
            j.pairing &&
            j.pairing === baseline.pairing &&
            j.version === baseline.version &&
            j.state === "complete" &&
            baseline.state === "complete" &&
            c.mode === baseline.config.mode &&
            s.micro != null &&
            prior.micro != null &&
            !s.unscored &&
            !prior.unscored &&
            !s.failed &&
            !prior.failed &&
            !s.skipped &&
            !prior.skipped ? (
            <strong>
              {s.micro > prior.micro
                ? "Observed regression"
                : s.micro === prior.micro
                  ? "No WER change"
                  : "Observed improvement"}{" "}
              · {((s.micro - prior.micro) * 100).toFixed(2)} percentage points
            </strong>
          ) : (
            "Unpaired or incomplete data. Check audio, reference and settings."
          )}
        </article>
      )}
      <div className="stats">
        {[
          ["Micro WER", pct(s.micro)],
          ["Macro WER", pct(s.macro)],
          [
            "Median latency",
            s.median == null ? "—" : s.median.toFixed(2) + " s",
          ],
          ["Risk flags", rows.some((x: any) => x.strict) ? risk : "—"],
        ].map(([k, v]) => (
          <article key={k}>
            <small>{k}</small>
            <h2>{v}</h2>
          </article>
        ))}
      </div>
      <article>
        <div className="row split">
          <h3>
            Robustness · {mode} · {metric.toUpperCase()}
          </h3>
          <div>
            {["wer", "cer"].map((k) => (
              <button
                key={k}
                className={metric === k ? "active" : ""}
                onClick={() => M(k)}
              >
                {k.toUpperCase()}
              </button>
            ))}
          </div>
        </div>
        {values.some(Number.isFinite) && (
          <div className="chart">
            <div style={{ minWidth: Math.max(260, rows.length * 68) }}>
              <small>{pct(max)}</small>
              <svg
                viewBox="0 0 600 140"
                width="100%"
                height="155"
                preserveAspectRatio="none"
              >
                {metric === "wer" && (
                  <path
                    d={"M0 " + (135 - (130 * c.limit) / max) + " h600"}
                    stroke="#fbbf24"
                    strokeDasharray="6 5"
                  />
                )}
                {values.map((v: number, k: number) => {
                  let x = 20 + (k * 560) / Math.max(rows.length - 1, 1),
                    y = 135 - (130 * v) / max;
                  return v == null ? null : (
                    <g key={k}>
                      {k > 0 &&
                        values[k - 1] != null &&
                        rows[k].label.includes("dB") && (
                          <line
                            x1={x - 560 / (rows.length - 1)}
                            y1={135 - (130 * values[k - 1]) / max}
                            x2={x}
                            y2={y}
                            stroke="#9586ff"
                            strokeWidth="3"
                          />
                        )}
                      <circle
                        onClick={() => I(k)}
                        cx={x}
                        cy={y}
                        r="5"
                        fill={i === k ? "#42e5ce" : "#998aff"}
                      >
                        <title>
                          {rows[k].label} {pct(v)}
                        </title>
                      </circle>
                    </g>
                  );
                })}
              </svg>
              <small>0%</small>
              <div className="ticks">
                {rows.map((x: any, k: number) => (
                  <span key={k}>{x.label}</span>
                ))}
              </div>
            </div>
          </div>
        )}
        <p>
          WER limit {pct(c.limit)} · {crossing}
        </p>
        <div className="scroll">
          <table>
            <thead>
              <tr>
                {[
                  "Condition",
                  "WER",
                  "Δ pp",
                  "CER",
                  "Latency (s)",
                  "RTF",
                  "Flags",
                  "Language",
                ].map((t) => (
                  <th key={t}>{t}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((x: any, k: number) => (
                <tr key={k}>
                  <td>
                    <span className="print-only">{x.label}</span>
                    <button
                      className={i === k ? "active" : ""}
                      onClick={() => I(k)}
                    >
                      {x.label}
                    </button>
                  </td>
                  <td>{x.error || pct(x[mode]?.wer)}</td>
                  <td>
                    {clean != null && x[mode]
                      ? ((x[mode].wer - clean) * 100).toFixed(1)
                      : "—"}
                  </td>
                  <td>{pct(x[mode]?.cer)}</td>
                  <td>{x.latency?.toFixed(3) ?? "—"}</td>
                  <td>{x.rtf?.toFixed(3) ?? "—"}</td>
                  <td>
                    {x.strict ? (x.risks?.length ?? x.riskCount ?? "—") : "—"}
                  </td>
                  <td>{x.language || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </article>
      {r && !r.error && (
        <article>
          <h3>{r.label} · Transcript comparison</h3>
          {r.warnings?.map((w: string) => (
            <p key={w}>{w}</p>
          ))}
          {(j.profiles
            ? ["normalized", "strict", "enhanced"]
            : ["normalized", "strict"]
          ).map((k) => (
            <button
              className={k === profile ? "active" : ""}
              key={k}
              onClick={() => P(k)}
            >
              {k} · WER {pct(r[k]?.wer)} · CER {pct(r[k]?.cer)}
            </button>
          ))}
          {r.spans && (
            <p>
              {r.spans.warning ||
                "Annotated retention · " +
                  Object.entries(r.spans.groups)
                    .map(([k, v]: any) => k + " " + v.join("/"))
                    .join(" · ") +
                  " · edits adjacent to " +
                  r.spans.affected +
                  "/" +
                  r.spans.switches +
                  " switches"}
            </p>
          )}
          {r.text != null ? (
            <>
              <p>
                Reference ·{" "}
                {profile === "strict"
                  ? c.reference
                  : profile === "enhanced"
                    ? r.enhancedRef
                    : r.normalizedRef}
              </p>
              Output ·{" "}
              {profile === "strict"
                ? r.text
                : profile === "enhanced"
                  ? r.enhancedText
                  : r.normalizedText}
              {profile === "enhanced" && (
                <p>
                  Original reference · {c.reference}
                  <br />
                  Original output · {r.text}
                </p>
              )}
              {m && (
                <>
                  <p>
                    {m.correct} matched · {m.replace} substitutions · {m.delete}{" "}
                    deletions · {m.insert} insertions · grapheme error{" "}
                    {pct(m.ger)}
                  </p>
                  <div className="row">
                    <input
                      placeholder="Find word"
                      onChange={(e) => Q(e.target.value)}
                    />
                    <select
                      aria-label="Filter edits"
                      onChange={(e) => F(e.target.value)}
                    >
                      {["all", "replace", "delete", "insert"].map((k) => (
                        <option key={k}>{k}</option>
                      ))}
                    </select>
                  </div>
                  <div className="diff">
                    {m.alignment.map(
                      ([t, a, b]: string[], k: number) =>
                        (filter === "all" || filter === t) &&
                        (a + " " + b).includes(q) && (
                          <span key={k} className={t} title={t}>
                            {t === "equal"
                              ? a
                              : (a || "∅") + " → " + (b || "∅")}
                          </span>
                        ),
                    )}
                  </div>
                </>
              )}
              {(r.risks ?? []).map((v: any, k: number) => (
                <p className="delete" key={k}>
                  {v.status ?? "legacy"} · {v.kind} · {v.term} · expected{" "}
                  {v.expected}, found {v.heard}
                </p>
              ))}
            </>
          ) : (
            <p>Metrics-only history. No transcript retained.</p>
          )}
        </article>
      )}
      <article>
        <small>BENCHMARK ANALYST · LOCAL RULES</small>
        <h3>Failure fingerprint</h3>
        <p>
          {mode} word edits. Formatting and script differences can produce edits
          without changing meaning. Review flags in context.
        </p>
        {Object.entries(counts)
          .sort((a, b) => b[1] - a[1])
          .slice(0, 8)
          .map(([k, n]) => (
            <span className="tag" key={k}>
              {k} × {n}
            </span>
          ))}
        <p>
          {!s.success
            ? "No successful condition. Check errors before retrying."
            : s.micro == null
              ? "No compatible score. Check the reference, script or translation mode."
              : risk
                ? "Review flagged words before using this output for commands or payments."
                : edits.length
                  ? "Review recurring edits and try manually chosen keyterms on the same clip."
                  : "Review individual scores and test additional speakers."}{" "}
          {b.first && "Repeat near " + b.first + " with a different recording."}{" "}
          Single clips cannot establish a general failure threshold.
        </p>
      </article>
    </>
  );
}
