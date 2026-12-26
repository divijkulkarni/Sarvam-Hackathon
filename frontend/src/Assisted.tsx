import { useEffect, useRef, useState } from "react";

export function Assisted({
  reference,
  hypothesis,
  language: initial,
  allowReview = true,
}: {
  reference: string;
  hypothesis: string;
  language: string;
  allowReview?: boolean;
}) {
  const [sarvam, S] = useState(false),
    [groq, G] = useState(false),
    [busy, B] = useState(false),
    [data, D] = useState<any>(),
    [error, E] = useState("");
  const [language, setLanguage] = useState(
    ["hi-IN", "mr-IN"].includes(initial) ? initial : "",
  );
  const controller = useRef<AbortController | null>(null);
  useEffect(() => () => controller.current?.abort(), []);
  if (initial && !["unknown", "hi-IN", "mr-IN"].includes(initial)) return null;
  async function run() {
    controller.current = new AbortController();
    B(true);
    if (!sarvam && !groq) D(undefined);
    E("");
    try {
      const res = await fetch("/api/hybrid", {
        signal: AbortSignal.any([
          controller.current.signal,
          AbortSignal.timeout(60000),
        ]),
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(sarvam || groq ? { "X-Confirm-Text": "share" } : {}),
        },
        body: JSON.stringify({ reference, hypothesis, language, sarvam, groq }),
      });
      if (!res.ok) {
        E(
          res.status === 403
            ? "Requires a personal deployment and explicit consent."
            : "Check both transcripts (1–1,000 characters).",
        );
        return;
      }
      D(await res.json());
    } catch {
      E(
        controller.current?.signal.aborted
          ? "Cancelled. Requests already sent may incur charges."
          : "Review could not complete. Check the local server.",
      );
    } finally {
      B(false);
      S(false);
      G(false);
    }
  }
  return (
    <details>
      <summary>Experimental assisted review</summary>
      <label>
        Review language
        <select
          disabled={busy}
          value={language}
          onChange={(e) => {
            setLanguage(e.target.value);
            D(undefined);
            S(false);
            G(false);
            E("");
          }}
        >
          <option value="">Choose language</option>
          <option value="hi-IN">Hindi</option>
          <option value="mr-IN">Marathi</option>
        </select>
      </label>
      <p>
        Local by default. Each selected provider receives both original texts
        for this row. Only share authorized text. Usage charges may apply. Audio
        stays local during review. Scores remain unchanged.
      </p>
      {allowReview && (
        <>
          <label>
            <input
              type="checkbox"
              disabled={busy}
              checked={sarvam}
              onChange={(e) => S(e.target.checked)}
            />{" "}
            Share with Sarvam Transliteration
          </label>
          <label>
            <input
              type="checkbox"
              disabled={busy}
              checked={groq}
              onChange={(e) => G(e.target.checked)}
            />{" "}
            Share with Groq GPT-OSS-20B
          </label>
        </>
      )}
      <button disabled={busy || !language} onClick={run}>
        {busy
          ? "Reviewing…"
          : sarvam || groq
            ? "Send authorized text and review"
            : "Review locally"}
      </button>
      {busy && (
        <button onClick={() => controller.current?.abort()}>
          Cancel review
        </button>
      )}
      {error && <p role="alert">{error}</p>}
      {data && (
        <section aria-live="polite">
          {busy && (
            <p>Previous review shown while optional providers respond.</p>
          )}
          <h4>
            {data.assisted.status} ·{" "}
            {data.assisted.reviewRequired
              ? "Human review required"
              : "Exact text"}
          </h4>
          <p>
            {data.sarvam && data.groq
              ? "Hybrid"
              : data.sarvam || data.groq
                ? "Cloud-assisted"
                : "Local"}{" "}
            · {data.localMs} ms local · {data.totalMs} ms total. Text evidence
            only.
          </p>
          <details>
            <summary>Original pair and independent scores</summary>
            <p>Reference · {reference}</p>
            <p>Recognized · {hypothesis}</p>
            {["strict", "normalized"].map((k) => {
              const s = data[k]?.score;
              return (
                <p key={k}>
                  {k} ·{" "}
                  {s
                    ? "WER " +
                      (100 * s.wer).toFixed(1) +
                      "% · CER " +
                      (100 * s.cer).toFixed(1) +
                      "%"
                    : "unscored"}
                </p>
              );
            })}
            <p>
              IndicXlit ·{" "}
              {data.v9?.diagnostic?.modelReady
                ? "available"
                : data.v9?.diagnostic
                  ? "unavailable"
                  : "not invoked"}{" "}
              · Experimental WER{" "}
              {data.v9?.diagnostic?.score
                ? (data.v9.diagnostic.score.wer * 100).toFixed(1) + "%"
                : "—"}
            </p>
          </details>
          {[
            ["Protected differences", data.protected.flags],
            ["Local review notes", data.localReview?.warnings ?? []],
            [
              "Groq change suggestions",
              data.groq?.data?.critical_changes ?? [],
            ],
            ["Support", data.assisted.support],
            ["Agreement", data.assisted.agreement],
            ["Conflict", data.assisted.conflicts],
            ["Unavailable", data.assisted.unavailable],
            ["Review notes", data.assisted.reasons],
          ].map(([k, v]) =>
            v.length ? (
              <p key={k}>
                {k} · {v.join(" · ")}
              </p>
            ) : null,
          )}
          {data.sarvam?.map((x: any, i: number) => (
            <p key={i}>
              Candidate only · Sarvam {i ? "output" : "reference"} · {x.status}{" "}
              · {x.latencyMs ?? 0} ms · ₹{x.estimatedINR ?? 0} estimated
              <br />
              {x.data?.text}
            </p>
          ))}
          {data.groq && (
            <p>
              Groq · {data.groq.data?.decision ?? data.groq.status} ·{" "}
              {data.groq.latencyMs} ms ·{" "}
              {data.groq.estimatedUSD == null
                ? "cost unknown"
                : "estimated $" + data.groq.estimatedUSD}
            </p>
          )}
          {data.groq?.data?.comparisons.map((x: any, i: number) => (
            <p key={i}>
              {x.reference} → {x.hypothesis} · {x.classification} ·{" "}
              {x.explanation}
            </p>
          ))}
          <details>
            <summary>All evidence and score denominators</summary>
            <pre style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>
              {JSON.stringify(data, null, 2)}
            </pre>
          </details>
          <a
            download="assisted-review.json"
            href={
              "data:application/json;charset=utf-8," +
              encodeURIComponent(JSON.stringify(data, null, 2))
            }
          >
            Download review JSON with transcripts
          </a>
        </section>
      )}
    </details>
  );
}
