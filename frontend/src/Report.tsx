import { useState } from "react";
import { Assisted } from "./Assisted";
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
        ? "No breaking point was observed under the scored conditions."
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
function flags(row: any) {
  const count = row.risks?.length ?? row.riskCount;
  return row.semanticCoverage === "unsupported" && !count ? null : count;
}

function estimateLabel(e: any) {
  return (
    "Experimental WER " +
    pct(e.wer) +
    " · " +
    (e.projection ?? "Roman") +
    " CER " +
    pct(e.projectedCer ?? e.cer ?? e.romanizedCer)
  );
}

function evidenceSummary(d: any) {
  if (!d.evidenceVersion)
    return (
      "Legacy review count " +
      d.unresolved +
      "/" +
      d.total +
      " (includes proposals)"
    );
  if (d.total == null)
    return "Canonical alignment withheld · protected flags " + d.protectedFlags;
  return [
    d.literal + " canonical literal",
    d.proposed + " proposed matches",
    d.unresolved + " unresolved",
    d.differences + " lexical differences",
    d.insertions + " insertions",
    d.deletions + " deletions",
    d.protectedFlags + " protected flags (separate)",
  ].join(" · ");
}

function ranked(side: any) {
  if (side.status !== "ok") return side.status;
  return (
    "target rank " +
    (side.rank ?? "absent") +
    " [" +
    side.candidates.join(", ") +
    "]"
  );
}

function Diagnostic({ data: d }: any) {
  return (
    <section aria-label="Cross-script review">
      <h4>Experimental cross-script review</h4>
      <p>
        Matches other than literal ones are unverified. Experimental WER counts
        unresolved pairs as substitutions. These edits alone cannot establish
        recognition errors.
      </p>
      {d.score && (
        <>
          <p>
            <b>
              Enhanced cross-script (policy {d.score.policy}, method{" "}
              {d.score.method}, not validated accuracy):{" "}
              {estimateLabel(d.score)}
            </b>
          </p>
          <p>
            WER range {pct(d.score.lower)}–{pct(d.score.upper)} · confirmed{" "}
            {pct(d.score.confirmedCoverage)} · proposed{" "}
            {pct(d.score.uncertainCoverage)}
          </p>
          <p>
            {d.score.substitutions} substitutions · {d.score.deletions}{" "}
            deletions · {d.score.insertions} insertions ·{" "}
            {d.score.protectedMatches} protected matches ·{" "}
            {d.score.referenceWords} reference words ·{" "}
            {d.score.romanizedCharacters} projected characters. Bounds accept
            all proposals and unresolved pairs at the low end, only canonical
            literal matches at the high end. These are policy scenarios, not
            confidence intervals.
          </p>
        </>
      )}
      <p>
        {evidenceSummary(d)} · {d.ambiguous} ambiguous source spans
      </p>
      <p>
        {d.language && (
          <>
            {d.language} ({d.routeSource}) ·{" "}
          </>
        )}
        IndicXlit {d.revision.slice(0, 8)} ·{" "}
        {d.modelReady
          ? "installed"
          : "unavailable — check the optional runtime and run python -m backend.xlit"}
      </p>
      <p>{d.reasons.join(" · ")}</p>
      {d.columns && (
        <details>
          <summary>Advanced · Review original words and proposals</summary>
          <div className="diff">
            {d.columns.map((col: any, i: number) => {
              const label = (t: any) =>
                t
                  ? t.original +
                    " [" +
                    t.canonical +
                    "]" +
                    (t.proposal ? " → " + t.proposal + "?" : "") +
                    (t.loanReading
                      ? " · loanword reading: " + t.loanReading + "?"
                      : "")
                  : "∅";
              return (
                <span
                  key={i}
                  className={col.result === "literal" ? "equal" : "tag"}
                >
                  {col.match === "confirmed"
                    ? "canonical literal"
                    : col.match || col.result}{" "}
                  · {label(col.reference)} / {label(col.hypothesis)}
                  {col.editGroup && " · edit group " + col.editGroup}
                  {col.readingWarning && " · " + col.readingWarning}
                  {col.loanWarning && " · " + col.loanWarning}
                  {col.variantWarning && " · " + col.variantWarning}
                  {(col.reference?.tokenLang || col.hypothesis?.tokenLang) &&
                    " · token cues: " +
                      (col.reference?.tokenLang ?? "∅") +
                      " / " +
                      (col.hypothesis?.tokenLang ?? "∅")}
                  {col.reviewOnly && (
                    <>
                      {" "}
                      · Review only. Candidate ranks can overlap for different
                      words.{" "}
                      {col.reviewOnly.membership && (
                        <>
                          Target found · {col.reviewOnly.membership}
                          {!col.reviewOnly.complete && " (incomplete search)"} ·
                          other Roman forms{" "}
                          {col.reviewOnly.competingRomanForms ?? "unavailable"}{" "}
                          ·{" "}
                        </>
                      )}
                      Reading {col.reviewOnly.reading} · Latin → native{" "}
                      {ranked(col.reviewOnly.forward)} · native → Latin{" "}
                      {ranked(col.reviewOnly.reverse)}
                    </>
                  )}
                </span>
              );
            })}
          </div>
        </details>
      )}
    </section>
  );
}

const definition =
  "Match rates count equal reference words or Unicode code points divided by their respective totals on the selected alignment. Extra words are reported separately.";
const disclaimer =
  "Experimental estimates and proposed matches require review. Translation is unscored.";
export function save(j: any, csv = false, mode = "normalized") {
  const active = view(j, mode);
  const a = document.createElement("a");
  const s = csv
    ? [
        "condition,wer,cer,latency_s,rtf,errors,status,source,model,mode,language,seconds,run_id,product,project_owner,wer_fraction,wer_percent,cer_fraction,cer_percent,latency_seconds,rtf_ratio,snr_db,evaluation_mode,normalization_version,selected_status,wer_limit_fraction,first_failure,warning,risk_count,run_estimated_cost_inr,semantic_coverage,processing_mode,comparable_columns,total_columns,unresolved_columns,model_revision,experimental_wer,experimental_projected_cer,projection,route_language,route_source,experimental_lower,experimental_upper,evidence_version,canonical_literal,proposed,lexical_differences,experimental_insertions,experimental_deletions,protected_flags,word_match_rate,character_match_rate,matched_reference_words,reference_words,matched_reference_characters,reference_characters,extra_output_words,context_method,grouped_wer,context_proposed_words,context_unresolved_words,match_definition,review_limit",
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
            flags(r),
            j.estimated,
            r.semanticCoverage,
            r.processingMode,
            r.diagnostic?.comparable,
            r.diagnostic?.total,
            r.diagnostic?.unresolved,
            j.modelRevision,
            r.diagnostic?.score?.wer,
            r.diagnostic?.score?.projectedCer,
            r.diagnostic?.score?.projection,
            r.diagnostic?.language,
            r.diagnostic?.routeSource,
            r.diagnostic?.score?.lower,
            r.diagnostic?.score?.upper,
            r.diagnostic ? (r.diagnostic.evidenceVersion ?? "legacy") : "",
            r.diagnostic?.literal,
            r.diagnostic?.proposed,
            r.diagnostic?.differences,
            r.diagnostic?.insertions,
            r.diagnostic?.deletions,
            r.diagnostic?.protectedFlags,
            r.matches?.[mode]?.wordRate,
            r.matches?.[mode]?.characterRate,
            r.matches?.[mode]?.matchedWords,
            r.matches?.[mode]?.referenceWords,
            r.matches?.[mode]?.matchedCharacters,
            r.matches?.[mode]?.referenceCharacters,
            m?.insert,
            r.contextReview?.method,
            r.contextReview?.wer,
            r.contextReview?.counts?.proposed,
            r.contextReview?.counts?.unresolved,
            definition,
            disclaimer,
          ]
            .map(cell)
            .join(",");
        }),
      ].join("\n")
    : JSON.stringify(
        {
          ...j,
          product: "VoiceBench AI",
          evaluationFocus: ["hi-IN", "mr-IN"],
          simulation: j.config.source === "Sample",
          tagline: "Find where speech AI breaks.",
          projectOwner: "Divij Kulkarni",
          repository: "https://github.com/divijkulkarni/Sarvam-Hackathon",
          provider: j.config.source === "Live" ? "Sarvam AI" : null,
          normalizationVersion: version(j),
          evaluationMode: mode,
          selectedSummary: active.summary,
          selectedBoundary: active.boundary,
          metricNotes: [definition, disclaimer],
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
function Summary({ row, mode }: any) {
  if (!row || row.error) return null;
  const score = row[mode],
    m = row.matches?.[mode];
  const matched = m?.matchedWords ?? score?.correct;
  const wordRate =
    m?.wordRate ??
    (score?.words && Number.isFinite(score.correct)
      ? score.correct / score.words
      : null);

  return (
    <section className="overview" aria-label="Performance summary">
      <div className="row split">
        <strong>
          {row.label} · {mode} alignment
        </strong>
        <span>Extra output words · {score?.insert ?? "—"}</span>
      </div>
      <div className="stats">
        {[
          [
            "Word Match Rate",
            pct(wordRate),
            wordRate == null
              ? "Unavailable"
              : matched + " of " + score.words + " reference words",
          ],
          [
            "Character Match Rate",
            pct(m?.characterRate),
            m
              ? m.matchedCharacters +
                " of " +
                m.referenceCharacters +
                " code points"
              : "Alignment unavailable",
          ],
          [
            "Critical Discrepancies",
            row.strict ? (flags(row) ?? "—") : "—",
            "Review flags · partial checks",
          ],
          [
            "Response Time",
            row.latency == null ? "—" : row.latency.toFixed(2) + " s",
            row.latency == null
              ? "No provider timing"
              : "STT call for this condition",
          ],
        ].map(([label, value, detail]) => (
          <article
            key={label}
            className={
              value === "—"
                ? "unavailable"
                : label === "Critical Discrepancies" && Number(value) > 0
                  ? "flagged"
                  : ""
            }
          >
            <small>{label}</small>
            <h2>{value}</h2>
            <span>{detail}</span>
          </article>
        ))}
      </div>
      <p>
        Match rates count equal reference items. Extra words do not lower these
        rates. Zero flags cannot guarantee preserved meaning.
      </p>
    </section>
  );
}
const labels: Record<string, string> = {
  literal: "Exact",
  deterministic: "Deterministic",
  proposed: "Proposed",
  unresolved: "Unresolved",
  different: "Lexical differences",
  deleted: "Missing",
};
function Context({ review, children }: any) {
  return (
    <div className="overview">
      {review && (
        <article className="coverage">
          <div className="row split">
            <h3>Context review</h3>
            <span>Experimental · {review.referenceWords} reference words</span>
          </div>
          <div className="segments" aria-hidden="true">
            {Object.keys(labels).map((key) => (
              <span
                key={key}
                className={"swatch " + key}
                style={{
                  width:
                    (100 * review.counts[key]) / review.referenceWords + "%",
                }}
              />
            ))}
          </div>
          <div className="legend">
            {Object.entries(labels).map(([key, label]) => (
              <span key={key}>
                <i className={"swatch " + key} />
                {label} <b>{review.counts[key]}</b> ·{" "}
                {pct(review.counts[key] / review.referenceWords)}
              </span>
            ))}
          </div>
          <p>
            Insertions · {review.insertions} extra words outside the bar. Each
            original reference word counts once, even in grouped spans.
            Proposals require review and never raise the match rates.
          </p>
          {(review.protectedConflict || review.ambiguous) && (
            <p className="caution">
              Grouped score withheld ·{" "}
              {review.protectedConflict
                ? "protected difference"
                : "ambiguous field"}
              .
            </p>
          )}
          {review.precisionChanged && (
            <p className="info">
              Reported decimal precision differs · check original amounts.
            </p>
          )}

          {children}
        </article>
      )}
      {!review && children && (
        <article>
          <h3>Context review</h3>
          {children}
        </article>
      )}
    </div>
  );
}

function describeValue(value: unknown) {
  const original = String(value ?? "unknown");
  const inr = original.match(/^(-?)([0-9]+)(\.[0-9]+)? inr$/i);
  if (!inr) return original;
  return inr[1] + "₹" + BigInt(inr[2]).toLocaleString("en-IN") + (inr[3] ?? "");
}
function Findings({ row }: any) {
  const n = row.strict ? flags(row) : null;
  if (n == null) return <p>Critical checks unavailable for this condition.</p>;
  return (
    <article className={n ? "findings attention" : "findings"}>
      <h3>Critical findings</h3>
      {!n ? (
        <p>No critical discrepancies detected within supported checks.</p>
      ) : !row.risks?.length ? (
        <p>{n} saved flags · details were not retained.</p>
      ) : (
        row.risks.map((v: any, index: number) => {
          const kind = v.label || v.kind || "Change",
            missing = v.heard === "absent";
          const title =
            kind === "negation" && missing
              ? "Negation missing"
              : (kind === "amount" || kind === "number") &&
                  /inr/i.test(String(v.expected))
                ? "Amount changed"
                : kind === "command or scope"
                  ? "Command or negation scope changed"
                  : kind;
          return (
            <div className="issue" key={index}>
              <strong>{title}</strong>
              {kind === "negation" && missing && (
                <p>
                  The output omits a negative instruction. Check the recording
                  before acting.
                </p>
              )}
              <div>
                Expected <b>{describeValue(v.expected)}</b> · Detected{" "}
                <b>{describeValue(v.heard)}</b>
              </div>
              <span>
                {v.status ?? "legacy"} · {kind} · {v.term}
              </span>
            </div>
          );
        })
      )}
      <p>Check names, medical terms and omissions manually.</p>
    </article>
  );
}
function TextPair({ c, r, audioUrl, m }: any) {
  const [status, setStatus] = useState("");
  const translated = c.mode === "translate";
  if (r.text == null)
    return <article>Metrics-only history. No transcript retained.</article>;
  return (
    <article className="transcript">
      <div className="row split">
        <h3>{translated ? "English translation" : "Transcript comparison"}</h3>
        <button
          disabled={!r.text}
          onClick={async () => {
            try {
              await navigator.clipboard.writeText(r.text);
              setStatus("Copied");
            } catch {
              setStatus("Select the output text and copy it manually.");
            }
          }}
        >
          Copy transcript
        </button>
      </div>
      {status && <span role="status">{status}</span>}
      {audioUrl && (
        <label className="interactive">
          Original recording
          <audio controls src={audioUrl} />
        </label>
      )}
      <div className="textgrid">
        {c.reference && (
          <div>
            <small>
              {translated ? "Reference translation" : "Original reference"}
            </small>
            <p dir="auto">{c.reference}</p>
          </div>
        )}
        <div>
          <small>
            {translated ? "English output" : "Generated transcript"}
          </small>
          <p dir="auto">{r.text || "Empty transcript"}</p>
        </div>
      </div>
      {translated ? (
        <p>Manual translation review only. Translation quality is unscored.</p>
      ) : !c.reference ? (
        <p>
          No reference provided. Match rates and error scores are unavailable.
        </p>
      ) : r.contextReview?.columns?.length ? (
        <div className="overview pairs">
          <p>
            Context alignment · experimental. Proposals do not count toward
            match rates. See Technical Metrics for the independent word
            alignment.
          </p>
          <div className="wordflow">
            {r.contextReview.columns.map((x: any, k: number) => (
              <span className={"pair " + x.status} key={k}>
                {x.status === "literal" ? (
                  x.reference.original
                ) : (
                  <>
                    {x.reference?.original ?? "∅"} →{" "}
                    {x.hypothesis?.original ?? "∅"}
                  </>
                )}
                <small>{labels[x.status] ?? "Extra"}</small>
              </span>
            ))}
          </div>
        </div>
      ) : (
        m?.alignment && (
          <div className="diff" aria-label="Word differences">
            {m.alignment.map(([t, a, b]: string[], k: number) => (
              <span key={k} className={t}>
                {t === "equal"
                  ? a
                  : t === "delete"
                    ? "Missing · " + a
                    : t === "insert"
                      ? "Extra · " + b
                      : "Substitution · " + a + " → " + b}
              </span>
            ))}
          </div>
        )
      )}
    </article>
  );
}
function Metrics({ r }: any) {
  const e = r.diagnostic?.score;
  return (
    <article className="measures">
      <h3>Evaluation metrics</h3>
      <div className="metricGrid">
        {(
          [
            ["Enhanced WER", r.enhanced?.wer],
            ["Enhanced CER", r.enhanced?.cer],
            ...(e
              ? [
                  ["Experimental cross-script WER", e.wer],
                  [
                    "Experimental projected CER",
                    e.projectedCer ?? e.romanizedCer,
                  ],
                ]
              : []),
          ] as [string, number | undefined][]
        ).map(([label, v]) => (
          <div key={label}>
            <span>{label}</span>
            <strong>{v == null ? "Unavailable" : pct(v)}</strong>
          </div>
        ))}
      </div>
      <p>
        Enhanced scores use canonical text.
        {e &&
          " The separate cross-script estimate uses projected text and unverified proposals. It cannot establish recognition accuracy."}
      </p>
    </article>
  );
}
export function Report({ j, baseline, audioUrl, allowReview }: any) {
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
    previousEstimate = baseline?.profiles?.enhanced?.estimate,
    estimate = mode === "enhanced" ? j.profiles?.enhanced?.estimate : null,
    crossing = threshold(j, b),
    r = rows[i],
    m = r?.[mode];
  const values = rows.map((x: any) => x[mode]?.[metric]),
    max = Math.max(
      0.1,
      ...values.filter(Number.isFinite),
      metric === "wer" ? c.limit : 0,
    );
  const clean = rows[0]?.[mode]?.wer,
    translated = c.mode === "translate",
    scored = !translated && !!r?.strict;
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
  const table = (
    <div
      className="scroll"
      tabIndex={0}
      role="region"
      aria-label="Condition metrics"
    >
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
            {estimate && <th>Experimental WER / projected CER</th>}
          </tr>
        </thead>
        <tbody>
          {rows.map((x: any, k: number) => (
            <tr key={k}>
              <td>
                <span className="print-only">{x.label}</span>
                <button
                  aria-pressed={i === k}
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
                {x.strict ? (flags(x) ?? "—") : "—"}
                {x.semanticCoverage === "unsupported" &&
                  flags(x) != null &&
                  " review cues"}
              </td>
              <td>{x.language || "—"}</td>
              {estimate && (
                <td>
                  {x.diagnostic?.score
                    ? pct(x.diagnostic.score.wer) +
                      " / " +
                      pct(x.diagnostic.score.projectedCer)
                    : "—"}
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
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
      <div className="row split reportHead">
        <div>
          <h3>
            {c.name} · {j.state}
          </h3>
          <span>
            {c.source === "Sample" ? "Sample" : c.model} ·{" "}
            {c.language === "unknown" ? r?.language || "Auto" : c.language} ·{" "}
            {c.mode} · {r?.label || "No result"}
          </span>
        </div>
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
                  "Hindi and Marathi evaluation · " +
                    (c.source === "Sample"
                      ? "Simulated text only. No speech measured."
                      : "Live transcription. Flags require review."),
                  "Find where speech AI breaks.",
                  j.id,
                  c.model + " / " + c.mode + " / " + c.language,
                  "Estimated INR " + j.estimated.toFixed(3),
                  "Evaluation " + mode + " · " + version(j),
                  "WER limit " + pct(c.limit) + " · " + crossing,
                  ...rows.map(
                    (x: any) =>
                      x.label +
                      " · " +
                      mode +
                      " word match " +
                      pct(x.matches?.[mode]?.wordRate) +
                      " · character match " +
                      pct(x.matches?.[mode]?.characterRate) +
                      " · insertions " +
                      (x[mode]?.insert ?? "—"),
                  ),
                  definition,
                  disclaimer,
                  ...warnings,
                  ...rows.map(
                    (x: any) =>
                      x.label +
                      " · " +
                      (x.contextReview?.method ?? "No grouped review") +
                      " · grouped WER " +
                      pct(x.contextReview?.wer) +
                      " · enhanced WER " +
                      pct(x.enhanced?.wer) +
                      " · enhanced CER " +
                      pct(x.enhanced?.cer),
                  ),
                  ...(estimate
                    ? [
                        estimateLabel(estimate) +
                          " · experimental rows " +
                          estimate.rows +
                          "/" +
                          estimate.expected,
                      ]
                    : []),
                  ...rows.map(
                    (x: any) =>
                      x.label +
                      " · " +
                      (x.processingMode ?? "legacy") +
                      " · semantic coverage " +
                      (x.semanticCoverage ?? "unknown") +
                      (x.diagnostic
                        ? " · review required · " +
                          evidenceSummary(x.diagnostic) +
                          " · unresolved pairs count as experimental substitutions" +
                          (x.diagnostic.score
                            ? " · " + estimateLabel(x.diagnostic.score)
                            : "")
                        : ""),
                  ),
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
                      (flags(x) ?? "—"),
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
      {j.warning && <p className="caution">{j.warning}</p>}
      {c.source === "Sample" && (
        <p className="info">
          Illustrative sample · fixed example transcripts, independent of
          uploaded speech. No provider measurements.
        </p>
      )}
      <div className="row split selectors">
        <strong>Performance overview</strong>
        <span className="print-only">
          {r?.label} · {mode}
        </span>
        <div className="row">
          {rows.length > 1 && (
            <label>
              Audio condition
              <select value={i} onChange={(e) => I(Number(e.target.value))}>
                {rows.map((x: any, k: number) => (
                  <option key={k} value={k}>
                    {x.label}
                    {flags(x) ? " · " + flags(x) + " flags" : ""}
                  </option>
                ))}
              </select>
            </label>
          )}
          {j.profiles && !translated && rows.some((x: any) => x.strict) && (
            <label className="interactive">
              Evaluation metric
              <select value={profile} onChange={(e) => P(e.target.value)}>
                {["normalized", "strict", "enhanced"].map((k) => (
                  <option key={k}>{k}</option>
                ))}
              </select>
            </label>
          )}
        </div>
      </div>
      {r?.error ? (
        <p role="alert">
          {r.label} · {r.error}
        </p>
      ) : r ? (
        <>
          <Summary row={r} mode={mode} />
          {risk > 0 && rows.length > 1 && (
            <p className="caution">
              {risk} review flags across conditions. Select a flagged condition
              to inspect the details.
            </p>
          )}
          <TextPair
            key={i}
            c={c}
            r={r}
            audioUrl={audioUrl}
            m={translated ? null : m}
          />
          {scored && <Findings row={r} />}
          {!!r.warnings?.length && (
            <p className="info">{r.warnings.join(" ")}</p>
          )}
          {(() => {
            const lang =
              c.language && c.language !== "unknown" ? c.language : r.language;
            if (
              lang &&
              lang !== "unknown" &&
              !["hi-IN", "mr-IN"].includes(lang)
            )
              return (
                <p className="info">
                  {lang} is outside the Hindi and Marathi evaluation scope.
                  Language-specific checks are experimental or unavailable.
                </p>
              );
            return null;
          })()}
          {scored && <Metrics r={r} />}
        </>
      ) : (
        <p>No completed condition is available.</p>
      )}
      {mode === "enhanced" && s.unscored > 0 && (
        <p>
          Enhanced results are incomplete. Only fully scored rows contribute to
          aggregates.
        </p>
      )}{" "}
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
      <details className="advanced" key={mode} open={mode === "enhanced"}>
        <summary>Technical Metrics</summary>
        <p>
          {c.source === "Live" ? (
            <>
              {c.model} · {c.mode} · {c.language} · {c.noise} noise · seed{" "}
              {c.seed} ·{" "}
            </>
          ) : (
            "Simulated conditions · "
          )}
          {s.success} successful · {s.failed} failed · {s.skipped} skipped ·{" "}
          {s.unscored} unscored ·{" "}
          {j.attempts == null
            ? j.requests + " calls"
            : j.requests +
              " STT submissions · " +
              j.attempts +
              " HTTP attempts"}{" "}
          · ≈ ₹{j.estimated.toFixed(3)}
        </p>
        <p>
          Evaluation · {mode} · {version(j)}.{" "}
          {r?.reviewVersion && <>Warnings · {r.reviewVersion}. </>}{" "}
          {j.profiles &&
            "Enhanced scores use canonical text independently of input settings. Proposals affect only the separate experimental estimate."}
        </p>{" "}
        <p>
          Equal spans in minimum-edit alignments count toward matches. Strict
          uses whitespace words and original Unicode code points including
          spaces. Normalized uses NFC, case folding and your digit, punctuation
          and filler settings. Enhanced uses canonical text when available.
          Counts refer to the selected condition. Aggregate errors below use
          scored conditions.
        </p>
        {r?.contextReview && (
          <p>
            Grouped experimental WER · {pct(r.contextReview.wer)} ·{" "}
            {r.contextReview.errors} edits / {r.contextReview.units} reference
            groups · {r.contextReview.method}. Grouped suffixes and quantities
            count once here. Unresolved spans count as errors. Context coverage
            uses original word counts. The separate cross-script diagnostic uses
            its original tokenization and may withhold a decimal comparison.
          </p>
        )}
        {r &&
          ["strict", "normalized", "enhanced"].map((k) => (
            <p key={k}>
              {k} · WER {pct(r[k]?.wer)} · CER {pct(r[k]?.cer)} · substitutions{" "}
              {r[k]?.replace ?? "—"} · insertions {r[k]?.insert ?? "—"} ·
              deletions {r[k]?.delete ?? "—"}
            </p>
          ))}
        {r?.diagnostic && <Diagnostic data={r.diagnostic} />}
        {r?.contextReview?.columns && (
          <details>
            <summary>Grouped alignment and source offsets</summary>
            <pre>{JSON.stringify(r.contextReview.columns, null, 2)}</pre>
          </details>
        )}
        <div className="stats">
          {[
            ["Micro WER", pct(s.micro)],
            ["Macro WER", pct(s.macro)],
            [
              "Median latency",
              s.median == null ? "—" : s.median.toFixed(2) + " s",
            ],
            [
              "Risk flags",
              rows.some((x: any) => x.strict && flags(x) != null) ? risk : "—",
            ],
          ].map(([k, v]) => (
            <article key={k}>
              <small>{k}</small>
              <h2>{v}</h2>
            </article>
          ))}
        </div>{" "}
        {estimate && (
          <article>
            <h4>Enhanced · cross-script estimate</h4>
            <strong>{estimateLabel(estimate)}</strong>
            <p>
              {estimate.rows}/{estimate.expected} conditions ·{" "}
              {estimate.referenceWords} reference words. Excluded from validated
              scores and breaking points.
            </p>
            {previousEstimate &&
              j.pairing &&
              j.pairing === baseline.pairing &&
              version(j) === version(baseline) &&
              j.modelRevision === baseline.modelRevision &&
              estimate.rows === estimate.expected &&
              previousEstimate.method === estimate.method &&
              previousEstimate.rows === previousEstimate.expected &&
              estimate.expected === previousEstimate.expected &&
              rows.every(
                (x: any, k: number) =>
                  x.diagnostic?.language ===
                    baseline.rows[k]?.diagnostic?.language &&
                  x.diagnostic?.modelReady ===
                    baseline.rows[k]?.diagnostic?.modelReady,
              ) && (
                <p>
                  Paired experimental baseline ·{" "}
                  {estimateLabel(previousEstimate)}
                </p>
              )}
          </article>
        )}
        {rows.length === 1 && scored && (
          <>
            <p>Noise robustness has not been established.</p> {table}
          </>
        )}
        {r && (
          <>
            {" "}
            {r.semanticCoverage && (
              <p>
                Semantic coverage · {r.semanticCoverage} · {r.processingMode}
                {r.comparisonCoverage && (
                  <> · Match status: {r.comparisonCoverage}</>
                )}
                {r.semanticCoverageNote && <> — {r.semanticCoverageNote}</>}
              </p>
            )}{" "}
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
            {m?.alignment && (
              <>
                <h4>Search alignment</h4>{" "}
                <div className="row">
                  <input
                    aria-label="Find word"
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
                          {t === "equal" ? a : (a || "∅") + " → " + (b || "∅")}
                        </span>
                      ),
                  )}
                </div>
              </>
            )}
          </>
        )}
        {edits.length > 0 && (
          <div>
            <h4>Recurring word edits</h4>{" "}
            {Object.entries(counts)
              .sort((a, b) => b[1] - a[1])
              .slice(0, 8)
              .map(([k, n]) => (
                <span className="tag" key={k}>
                  {k} × {n}
                </span>
              ))}
          </div>
        )}
      </details>
      {scored && (r.contextReview || (c.reference && r.text)) && (
        <Context review={r.contextReview}>
          {c.reference && r.text && c.mode !== "translate" && (
            <Assisted
              allowReview={allowReview}
              key={JSON.stringify([j.id, i, c.reference, r.text])}
              reference={c.reference}
              hypothesis={r.text}
              language={
                c.language && c.language !== "unknown" ? c.language : r.language
              }
            />
          )}
        </Context>
      )}
      {rows.length > 1 && (
        <article className="robustness">
          {values.filter(Number.isFinite).length > 1 && (
            <>
              {" "}
              <div className="row split">
                <h3>
                  Robustness · {mode} · {metric.toUpperCase()}
                </h3>
                <div>
                  {["wer", "cer"].map((k) => (
                    <button
                      key={k}
                      aria-pressed={metric === k}
                      className={metric === k ? "active" : ""}
                      onClick={() => M(k)}
                    >
                      {k.toUpperCase()}
                    </button>
                  ))}
                </div>
              </div>{" "}
              <div className="chart">
                <div style={{ minWidth: Math.max(280, rows.length * 86) }}>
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
                            role="button"
                            aria-label={
                              rows[k].label +
                              " " +
                              metric.toUpperCase() +
                              " " +
                              pct(v)
                            }
                            tabIndex={0}
                            aria-pressed={i === k}
                            onKeyDown={(event) => {
                              if (event.key === "Enter" || event.key === " ") {
                                event.preventDefault();
                                I(k);
                              }
                            }}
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
                      <span key={k}>
                        {x.label}
                        <br />
                        {pct(values[k])}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </>
          )}
          {values.some(Number.isFinite) ? (
            <p>
              WER limit {pct(c.limit)} · {crossing}
            </p>
          ) : (
            <h3>Condition details · unscored</h3>
          )}
          {table}
        </article>
      )}
      <p>
        CSV and Markdown are summaries. JSON includes available original text
        and may contain private information.
      </p>
    </>
  );
}
