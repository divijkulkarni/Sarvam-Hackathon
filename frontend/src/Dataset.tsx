import { useRef, useState } from "react";
import { Study } from "./Study";
import { Validation } from "./Validation";
export function Dataset({ cfg, c, api, upload, open, lockNavigation }: any) {
  const [rows, R] = useState<any[]>([]),
    [busy, B] = useState(false),
    [message, M] = useState(""),
    stop = useRef(false);
  const duplicateNames =
    new Set(rows.map((r) => r.file.name)).size !== rows.length;
  const live = c.source === "Live",
    seconds = rows.reduce((s, r) => s + (r.meta?.seconds || 0), 0),
    cost = live ? (seconds * cfg.rate) / 60 : 0;
  function edit(i: number, o: any) {
    R((rs) => rs.map((r, k) => (k === i ? { ...r, ...o } : r)));
  }
  async function add(files: File[]) {
    lockNavigation(true);
    B(true);
    M("");
    for (const file of files) {
      try {
        const meta = await upload("inspect", file, {});
        R((rs) => [
          ...rs,
          { file, meta, reference: "", expected: "unknown", critical: "" },
        ]);
      } catch (e: any) {
        M(file.name + " · " + e.message);
      }
    }
    lockNavigation(false);
    B(false);
  }
  async function run() {
    if (!live) return;
    if (
      !confirm(
        "Send " +
          rows.length +
          " clips to Sarvam for approximately ₹" +
          cost.toFixed(3) +
          "?",
      )
    )
      return;
    lockNavigation(true);
    B(true);
    stop.current = false;
    R((rs) => rs.map((r) => ({ ...r, result: null, error: null })));
    for (let i = 0; i < rows.length && !stop.current; i++) {
      const r = rows[i];
      M("Running " + (i + 1) + " / " + rows.length);
      try {
        const { id } = await upload("runs", r.file, {
          ...c,
          levels: [],
          terms: c.model === "saaras:v4" ? c.terms : "",
          approve: live,
          name: "Dataset clip " + (i + 1),
          reference: r.reference,
          critical: r.critical,
        });
        for (;;) {
          const j = await api("runs/" + id);
          if (j.summary) {
            edit(i, { result: j });
            if (j.summary.failed) stop.current = true;
            break;
          }
          await new Promise((r) => setTimeout(r, 500));
        }
      } catch (e: any) {
        edit(i, { error: e.message });
        stop.current = true;
      }
    }
    lockNavigation(false);
    B(false);
    M(stop.current ? "Stopped. Remaining clips skipped." : "Finished");
  }
  const ok = rows.filter((r) => r.result?.summary.success),
    scored = ok.map((r) => r.result.rows[0].normalized).filter(Boolean);
  const languages = ok.filter(
    (r) => r.expected !== "unknown" && r.result.rows[0].language,
  );
  return (
    <article>
      <h3>
        Dataset builder · {c.source} · {c.model} · {c.mode}
      </h3>
      <p>
        Clean clips only. Choose Live and a language in Evaluate Speech before
        running. Sample cannot transcribe recordings. Expected language is an
        annotation. Provider codes outside Hindi and Marathi are outside
        evaluation scope.
      </p>
      <fieldset disabled={busy}>
        <label>
          Add recordings
          <input
            type="file"
            multiple
            accept="audio/*"
            onChange={(e) => add(Array.from(e.target.files || []))}
          />
        </label>
        <label>
          Import JSON labels by exact filename
          <input
            type="file"
            accept=".json"
            onChange={async (e) => {
              try {
                const labels = JSON.parse(await e.target.files![0].text());
                if (
                  !Array.isArray(labels) ||
                  labels.some(
                    (l) =>
                      typeof l.name !== "string" ||
                      !l.name ||
                      typeof l.reference !== "string" ||
                      typeof l.critical !== "string" ||
                      !cfg.languages.includes(l.expected),
                  )
                )
                  throw Error();
                if (
                  duplicateNames ||
                  new Set(labels.map((l) => l.name)).size !== labels.length
                ) {
                  M(
                    "Duplicate filename. Use unique filenames for label import.",
                  );
                  return;
                }
                M("");
                R(
                  rows.map((r) => {
                    const l = labels.find((l) => l.name === r.file.name);
                    return l
                      ? {
                          file: r.file,
                          meta: r.meta,
                          reference: l.reference,
                          critical: l.critical,
                          expected: l.expected,
                        }
                      : r;
                  }),
                );
              } catch {
                M("Invalid manifest. Use the exported JSON format.");
              }
            }}
          />
        </label>
        {duplicateNames ? (
          <p>Use unique filenames to export labels.</p>
        ) : (
          <a
            download="labels.json"
            href={
              "data:application/json;charset=utf-8," +
              encodeURIComponent(
                JSON.stringify(
                  rows.map((r) => ({
                    name: r.file.name,
                    reference: r.reference,
                    critical: r.critical,
                    expected: r.expected,
                  })),
                ),
              )
            }
          >
            Export labels JSON
          </a>
        )}
        {rows.map((r, i) => (
          <details key={i}>
            <summary>
              {r.file.name} · {r.error || r.result?.state || "Ready"}{" "}
              {r.result?.config.source}
            </summary>
            {["reference", "critical", "expected"].map((k) => (
              <label key={k}>
                {k}
                <input
                  value={r[k]}
                  onChange={(e) =>
                    edit(i, { [k]: e.target.value, result: null })
                  }
                />
              </label>
            ))}
            <button onClick={() => R(rows.filter((v) => v !== r))}>
              Remove
            </button>
            {r.result && (
              <button onClick={() => open(r.result)}>View report</button>
            )}
          </details>
        ))}
        <p>
          {rows.length} clips · {seconds.toFixed(2)} s ·{" "}
          {live ? rows.length : 0} requests · ₹{cost.toFixed(3)}
        </p>
        <button
          disabled={
            !live ||
            !rows.length ||
            rows.some(
              (r) =>
                !cfg.languages.includes(r.expected) ||
                r.reference.length > 3000 ||
                r.critical.length > 500,
            ) ||
            (live &&
              (!cfg.configured ||
                (cfg.budget != null && cost > cfg.budget) ||
                (cfg.cap != null && rows.length > cfg.cap)))
          }
          onClick={run}
        >
          Run dataset
        </button>
      </fieldset>
      {busy && (
        <button onClick={() => (stop.current = true)}>
          Stop after current clip
        </button>
      )}
      <p>{message}</p>
      {ok.length > 0 && (
        <p>
          Results from {ok[0].result.config.source} ·{" "}
          {ok[0].result.config.model} · {ok[0].result.config.mode} · {ok.length}{" "}
          succeeded · {scored.length} scored · micro WER{" "}
          {scored.length
            ? (
                (100 * scored.reduce((s, m) => s + m.errors, 0)) /
                scored.reduce((s, m) => s + m.words, 0)
              ).toFixed(1) + "%"
            : "—"}{" "}
          ·{" "}
          {
            languages.filter((r) => r.expected === r.result.rows[0].language)
              .length
          }
          /{languages.length} labeled language matches
        </p>
      )}
      {cfg.localStudy &&
      ["localhost", "127.0.0.1"].includes(window.location.hostname) ? (
        <Study api={api} busy={busy} lockNavigation={lockNavigation} />
      ) : (
        <p>Annotation imports require the local VoiceBench server.</p>
      )}
      <Validation
        api={api}
        cfg={cfg}
        lockNavigation={lockNavigation}
        busy={busy}
      />
    </article>
  );
}
