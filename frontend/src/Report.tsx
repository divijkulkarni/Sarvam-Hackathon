import { useState } from "react";
export const pct = (n: any) => (n == null ? "—" : (100 * n).toFixed(1) + "%");
export function save(j: any, csv = false) {
  const a = document.createElement("a");
  const s = csv
    ? [
        "condition,wer,cer,latency_s,rtf,errors,status,source,model,mode,language,seconds,run_id,product,project_owner",
        ...j.rows.map((r: any) =>
          [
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
          ].join(","),
        ),
      ].join("\n")
    : JSON.stringify(
        {
          ...j,
          product: "VoiceBench AI",
          tagline: "Find where speech AI breaks.",
          projectOwner: "Divij Kulkarni",
          repository: "https://github.com/divijkulkarni/Sarvam-Hackathon",
          provider: j.config.source === "Live" ? "Sarvam AI" : null,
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
  const { rows, config: c, summary: s, boundary: b } = j,
    r = rows[i],
    m = r?.[profile];
  const values = rows.map((x: any) => x.normalized?.[metric]),
    max = Math.max(
      0.1,
      ...values.filter(Number.isFinite),
      metric === "wer" ? c.limit : 0,
    );
  const clean = rows[0]?.normalized?.wer;
  const edits = rows
    .flatMap((x: any) => x.normalized?.alignment || [])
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
          <button onClick={() => save(j)}>JSON</button>
          <button onClick={() => save(j, true)}>CSV</button>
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
                  "Micro WER " + pct(s.micro),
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
                          pct(x.normalized?.wer) +
                          " · CER " +
                          pct(x.normalized?.cer)),
                  ),
                  "© 2026 Divij Kulkarni",
                ].join("\n\n"),
              )
            }
          >
            Markdown
          </a>
          <button onClick={() => window.print()}>Print / PDF</button>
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
      {baseline && baseline.id !== j.id && (
        <article>
          Model & configuration comparison · normalized micro WER
          <p>
            {baseline.config.name} · {baseline.config.model} ·{" "}
            {baseline.config.language} ({baseline.config.source},{" "}
            {baseline.config.mode}) {pct(baseline.summary.micro)} → {c.name} ·{" "}
            {c.model} · {c.language} ({c.source}, {c.mode}) {pct(s.micro)}
          </p>
          {j.pairing &&
          j.pairing === baseline.pairing &&
          j.version === baseline.version &&
          j.state === "complete" &&
          baseline.state === "complete" &&
          c.mode === baseline.config.mode &&
          s.micro != null &&
          baseline.summary.micro != null &&
          !s.failed &&
          !baseline.summary.failed &&
          !s.skipped &&
          !baseline.summary.skipped ? (
            <strong>
              {s.micro > baseline.summary.micro
                ? "Observed regression"
                : s.micro === baseline.summary.micro
                  ? "No WER change"
                  : "Observed improvement"}{" "}
              · {((s.micro - baseline.summary.micro) * 100).toFixed(2)}{" "}
              percentage points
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
          <h3>Robustness · normalized</h3>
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
          {b.missing?.length > 0 && (
            <>Unscored points ({b.missing.join(", ")}). Boundary uncertain. </>
          )}
          {b.recovery?.length > 0 && (
            <>
              Non-monotonic results. Passed again at {b.recovery.join(", ")}
              .{" "}
            </>
          )}
          WER limit {pct(c.limit)} ·{" "}
          {b.first
            ? "First observed failure at " +
              b.first +
              (b.last ? " after passing " + b.last : "")
            : b.last
              ? "No crossing in scored baseline and noise tests."
              : "No scored noise baseline."}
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
                    <button
                      className={i === k ? "active" : ""}
                      onClick={() => I(k)}
                    >
                      {x.label}
                    </button>
                  </td>
                  <td>{x.error || pct(x.normalized?.wer)}</td>
                  <td>
                    {clean != null && x.normalized
                      ? ((x.normalized.wer - clean) * 100).toFixed(1)
                      : "—"}
                  </td>
                  <td>{pct(x.normalized?.cer)}</td>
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
          {["normalized", "strict"].map((k) => (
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
                {profile === "strict" ? c.reference : r.normalizedRef}
              </p>
              Output · {profile === "strict" ? r.text : r.normalizedText}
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
              {r.risks.map((v: any, k: number) => (
                <p className="delete" key={k}>
                  {v.kind} · {v.term} · expected {v.expected}, found {v.heard}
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
              ? "No compatible scored reference. Translation is unscored."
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
