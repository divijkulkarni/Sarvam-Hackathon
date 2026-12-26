import { useState } from "react";

function download(name: string, value: unknown) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([JSON.stringify(value, null, 2)], { type: "application/json" }),
  );
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function pct(value: number | null) {
  return value == null ? "—" : (value * 100).toFixed(2) + "%";
}
function rate(x: any) {
  return pct(x.value) + " (" + x.n + "/" + x.d + ")";
}
function excerpt(text: string, range: number[] | null) {
  return range ? Array.from(text).slice(range[0], range[1]).join("") : "∅";
}

export function Study({ api, busy, lockNavigation }: any) {
  const [data, setData] = useState<any>(),
    [result, setResult] = useState<any>(),
    [message, setMessage] = useState(""),
    [running, setRunning] = useState(false),
    [dimension, setDimension] = useState("partition");
  async function process(file?: File) {
    setResult(undefined);
    setRunning(true);
    setMessage("");
    lockNavigation(true);
    try {
      if (file) {
        setData(undefined);
        if (file.size > 12100000) throw Error();
      }
      const payload = file ? JSON.parse(await file.text()) : data;
      const response = await api(
        "validation/study" + (file ? "?check=true" : ""),
        {
          method: "POST",
          redirect: "error",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        },
      );
      if (file) setData(payload);
      else setResult(response);
      setMessage(
        file
          ? "Manifest checked. Review provenance before scoring."
          : "Study complete. No provider requests.",
      );
    } catch {
      setMessage(
        file
          ? "Import failed. Check schema 2, permissions, duplicate cases and split overlap. Local access required."
          : "Evaluation failed. Check the local server and batch size.",
      );
    } finally {
      lockNavigation(false);
      setRunning(false);
    }
  }
  return (
    <details style={{ overflowWrap: "anywhere" }}>
      <summary>Evaluator validation and annotations</summary>
      <p>
        Test the scoring policy locally with a schema 2 JSON file. Check
        reviewer claims and permissions independently. Pending cases have no
        answer key.
      </p>
      <fieldset disabled={busy || running}>
        <label>
          Study manifest
          <input
            type="file"
            accept="application/json"
            onChange={(e) => {
              const f = e.target.files?.[0];
              e.target.value = "";
              if (f) void process(f);
            }}
          />
        </label>
        {data && (
          <>
            <p>
              {data.version} · {data.cases.length} samples ·{" "}
              {data.cases.filter((c: any) => c.annotation === "pending").length}{" "}
              pending
            </p>
            <button onClick={() => void process()}>Evaluate policy</button>
            <button
              onClick={() => download("voicebench-annotations.json", data)}
            >
              Export annotations with transcripts
            </button>
            <details>
              <summary>Review annotation records</summary>
              <p>
                Keep this export private. Edit labels in the JSON using the
                bilingual guide, then import the revised file.
              </p>
              {data.cases.map((c: any) => (
                <details key={c.id}>
                  <summary>
                    {c.id} · {c.partition} · {c.annotation}
                  </summary>
                  <p>
                    {c.source} · {c.provenance} · {c.rights} · {c.language} ·{" "}
                    {c.script} ·{" "}
                    {c.codeSwitching ? "code-switching" : "single language"}
                  </p>
                  <p>
                    Reference <bdi>{c.reference}</bdi>
                  </p>
                  <p>
                    Prediction <bdi>{c.hypothesis || "∅"}</bdi>
                  </p>
                  <p>
                    {c.relationship ?? "Pending"} · Confidence{" "}
                    {c.confidence ?? "—"} · Expected flags{" "}
                    {c.expectedCritical?.join(", ") ?? "unaudited"}
                  </p>
                </details>
              ))}
            </details>
          </>
        )}
      </fieldset>
      <p role="status">{running ? "Processing locally…" : message}</p>
      {result && (
        <>
          <h3>Evaluation engine results</h3>
          <p>
            {result.policy} · {result.context} · {result.definition} ·{" "}
            {result.evaluated} evaluated · {result.unscored} unscored ·{" "}
            {result.skipped} skipped · {result.ms} ms
          </p>
          <p>
            Dataset SHA-256{" "}
            <code style={{ whiteSpace: "normal" }}>{result.fingerprint}</code>
          </p>
          <p>
            IndicXlit {result.installed ? "available" : "unavailable"} ·{" "}
            {result.model}
          </p>
          <p>
            Declared labels only. These counts measure agreement with labels.
            Experimental acceptance cannot verify meaning or speech accuracy.
          </p>
          <button onClick={() => download("voicebench-study.json", result)}>
            Export study JSON
          </button>
          <label>
            Group within partition
            <select
              value={dimension}
              onChange={(e) => setDimension(e.target.value)}
            >
              {[
                "partition",
                "language",
                "script",
                "category",
                "annotation",
                "profile",
              ].map((k) => (
                <option key={k}>{k}</option>
              ))}
            </select>
          </label>
          {result.groups
            .filter((g: any) => g.dimension === dimension)
            .map((g: any) => (
              <section key={JSON.stringify([g.partition, g.value])}>
                <h4>
                  {g.partition}
                  {dimension !== "partition" ? " · " + g.value : ""} ·{" "}
                  {g.labeled}/{g.samples} labeled
                </h4>
                <p>
                  Mean strict WER {pct(g.macro.strictWer.value)} · CER{" "}
                  {pct(g.macro.strictCer.value)} ({g.macro.strictWer.d} samples)
                  · Mean normalized WER {pct(g.macro.normalizedWer.value)} · CER{" "}
                  {pct(g.macro.normalizedCer.value)} ({g.macro.normalizedWer.d}{" "}
                  samples)
                </p>
                <p>
                  True accepts {g.trueAcceptance} · True rejects{" "}
                  {g.trueRejection} · Abstentions {rate(g.abstentionRate)}
                </p>
                <p>
                  False accepts {rate(g.falseAcceptanceRate)} · False rejects{" "}
                  {rate(g.falseRejectionRate)}
                </p>
                <p>
                  Acceptance precision {rate(g.acceptancePrecision)} · Recall{" "}
                  {rate(g.acceptanceRecall)}
                </p>
                <p>
                  Coverage {rate(g.coverage)} · Accuracy on decisions{" "}
                  {rate(g.selectiveAccuracy)}
                </p>
                <p>
                  Critical checks {g.criticalAudited} · Precision{" "}
                  {rate(g.criticalPrecision)} · Recall {rate(g.criticalRecall)}
                </p>
              </section>
            ))}
          <h4>Per-sample review</h4>
          {result.rows.map((r: any, i: number) => (
            <details key={r.id}>
              <summary>
                {r.id} · {r.decision} · {r.profile} · {r.annotation}
              </summary>
              <p>
                Strict WER {pct(r.strictWer)} · CER {pct(r.strictCer)} ·
                Normalized WER {pct(r.normalizedWer)} · CER{" "}
                {pct(r.normalizedCer)}
              </p>
              <p>
                {r.profile} WER {pct(r.wer)} · Experimental projected CER{" "}
                {pct(r.projectedCer)} · Unresolved {r.unresolved ?? "—"}
              </p>
              <p>
                Flags {r.flags.join(", ") || "—"} ·{" "}
                {r.warnings.concat(r.reasons).join(" ")}
              </p>
              {r.spans.map((s: any, j: number) => (
                <p key={j}>
                  <bdi>{excerpt(data.cases[i].reference, s.reference)}</bdi> →{" "}
                  <bdi>{excerpt(data.cases[i].hypothesis, s.hypothesis)}</bdi> ·{" "}
                  {s.result} ({s.match})
                </p>
              ))}
            </details>
          ))}
        </>
      )}
    </details>
  );
}
