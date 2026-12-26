import { useState, useRef } from "react";
function percent(value?: number | null) {
  return value == null ? "—" : (value * 100).toFixed(2) + "%";
}

export function Validation({ api, cfg, lockNavigation, busy }: any) {
  const [data, setData] = useState<any>(),
    [rows, setRows] = useState<any[]>([]),
    [speech, setSpeech] = useState(false),
    [running, setRunning] = useState(false),
    [message, setMessage] = useState(""),
    [limit, setLimit] = useState(0.5);
  const stop = useRef(false);
  function post(path: string, body: any, paid = false) {
    return api("validation/" + path, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(paid ? { "X-Confirm-Synthetic": "paid" } : {}),
      },
      body: JSON.stringify(body),
    });
  }
  async function load(file: File) {
    setData(undefined);
    setRows([]);
    setMessage("");
    setRunning(true);
    try {
      if (file.size > 12000000) throw Error("Manifest too large");
      const manifest = JSON.parse(await file.text());
      const plan = await post("plan?speech=" + speech, manifest);
      setData({ ...plan, cases: manifest.cases });
    } catch {
      setMessage("Check schema 1, unique IDs and language support.");
    } finally {
      setRunning(false);
    }
  }
  const total = data?.costs.reduce((a: number, b: number) => a + b, 0) ?? 0;
  async function run() {
    if (
      speech &&
      !window.confirm(
        "Send remaining reference texts and generated audio to Sarvam for paid synthesis and transcription? Full batch estimate up to ₹" +
          total.toFixed(3),
      )
    )
      return;
    stop.current = false;
    setRunning(true);
    lockNavigation(true);
    setMessage("");
    try {
      for (const c of data.cases.slice(rows.length)) {
        if (stop.current) break;
        const output = await post(speech ? "speech" : "text", c, speech);
        const result = speech ? output.rows[0] : { evaluation: output };
        setRows((old) => [
          ...old,
          {
            id: c.id,
            source: c.source,
            category: c.category,
            language: c.language,
            ...result,
            requests: output.requests ?? 0,
            estimatedINR: output.estimatedINR ?? 0,
            events: output.events,
          },
        ]);
        if (result.error) {
          setMessage(
            "Stopped after failed case. Resume skips completed attempts.",
          );
          break;
        }
      }
    } catch {
      setMessage(
        "Interrupted. Check provider usage before resuming the pending case.",
      );
    } finally {
      setRunning(false);
      lockNavigation(false);
    }
  }
  function save() {
    const url = URL.createObjectURL(
      new Blob(
        [
          JSON.stringify(
            {
              policy: data.policy,
              synthetic: speech,
              plannedRequests: data.requests,
              plannedINR: total,
              rows,
            },
            null,
            2,
          ),
        ],
        { type: "application/json" },
      ),
    );
    const a = document.createElement("a");
    a.href = url;
    a.download = "voicebench-validation.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  return (
    <details>
      <summary>Text validation and synthetic speech</summary>
      <p>
        Import a schema 1 JSON manifest from docs. Reports include labels and
        provenance. Progress stays in this tab.
      </p>
      <fieldset disabled={busy || running}>
        <label>
          <input
            type="checkbox"
            checked={speech}
            onChange={(e) => {
              setSpeech(e.target.checked);
              setRows([]);
              setData(undefined);
              setMessage("");
            }}
          />{" "}
          Paid synthetic round trip
        </label>
        {speech && (
          <>
            <p>
              Uses reference text only. Sarvam receives text and generated
              audio. Intended speech is unverified.
            </p>
            <label>
              Maximum estimated INR
              <input
                type="number"
                min="0"
                step="0.01"
                value={limit}
                onChange={(e) => setLimit(Number(e.target.value))}
              />
            </label>
          </>
        )}
        <label>
          Validation manifest
          <input
            key={String(speech)}
            type="file"
            accept="application/json,.json"
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) void load(f);
              e.target.value = "";
            }}
          />
        </label>
        {data && (
          <>
            <p>
              {data.policy} · {rows.length}/{data.cases.length} processed ·{" "}
              {data.requests} planned calls · up to ₹{total.toFixed(3)}{" "}
              estimated · {rows.reduce((a, r) => a + r.requests, 0)} attempts ·
              ≈ ₹{rows.reduce((a, r) => a + r.estimatedINR, 0).toFixed(3)}
            </p>
            <button
              disabled={
                rows.length === data.cases.length ||
                (speech &&
                  (!cfg.configured ||
                    total > limit ||
                    (cfg.cap != null && data.requests > cfg.cap) ||
                    (cfg.budget != null && total > cfg.budget)))
              }
              onClick={run}
            >
              {rows.length
                ? "Resume validation"
                : speech
                  ? "Confirm paid speech"
                  : "Validate text"}
            </button>
            {rows.length > 0 && (
              <button onClick={save}>Export validation JSON</button>
            )}
          </>
        )}
      </fieldset>
      {running && (
        <button onClick={() => (stop.current = true)}>Stop after case</button>
      )}
      <p>{message}</p>
      {["language", "category"].map((k) =>
        Array.from(new Set(rows.map((r) => r[k]))).map((value) => {
          const group = rows.filter((r) => r[k] === value);
          return (
            <p key={k + value}>
              {value} · {group.length} cases ·{" "}
              {group.filter((r) => r.evaluation?.errors === 0).length} zero
              edits · {group.filter((r) => r.evaluation?.errors == null).length}{" "}
              failed or unscored
            </p>
          );
        }),
      )}
      {rows.map((r) => (
        <details key={r.id}>
          <summary>
            {r.id} · {r.error ?? r.evaluation.profile} ·{" "}
            {r.evaluation?.errors ?? "—"} edits
          </summary>
          {r.evaluation && (
            <>
              <p>
                Strict WER {percent(r.evaluation.strictWer)} · Strict CER{" "}
                {percent(r.evaluation.strictCer)}
              </p>
              <p>
                Normalized WER {percent(r.evaluation.normalizedWer)} ·
                Normalized CER {percent(r.evaluation.normalizedCer)}
              </p>
              {r.evaluation.profile === "experimental" ? (
                <p>
                  Experimental WER {percent(r.evaluation.wer)} · Projected CER{" "}
                  {percent(r.evaluation.projectedCer)} ·{" "}
                  {r.evaluation.unresolved} unresolved. Transliteration
                  proposals can reduce edits without confirming meaning.
                </p>
              ) : r.evaluation.profile === "enhanced" ? (
                <p>Enhanced WER {percent(r.evaluation.wer)}</p>
              ) : (
                <p>Review required. No enhanced score available.</p>
              )}
            </>
          )}
          <p>
            {r.source} · {r.evaluation?.flags.join(", ")} · expected edits{" "}
            {r.evaluation?.expectedErrors ?? "unverified"}
          </p>
        </details>
      ))}
    </details>
  );
}
