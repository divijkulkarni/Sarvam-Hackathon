import { Dataset } from "./Dataset";
import { useEffect, useState, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  AudioLines,
  ArrowRight,
  Mic,
  Upload,
  Activity,
  FlaskConical,
  History,
  Settings2,
  Square,
  Pause,
  Play,
  Download,
  Trash2,
  Layers3,
  SlidersHorizontal,
} from "lucide-react";
import "@fontsource-variable/inter";
import "./style.css";
import { Report, pct, save } from "./Report";
type Opt = Record<string, any>;
const initial: Opt = {
  name: "My benchmark",
  reference: "",
  language: "unknown",
  mode: "transcribe",
  model: "saaras:v4",
  terms: "",
  critical: "",
  levels: [],
  seed: 42,
  noise: "Pink",
  limit: 0.25,
  source: "Sample",
  retain: false,
  fillers: "",
  digits: true,
  punctuation: true,
  accent: "",
};
const quick = ["20 dB", "10 dB", "5 dB"];
async function api(path: string, init?: RequestInit) {
  const res = await fetch("/api/" + path, {
    ...init,
    signal: AbortSignal.timeout(60000),
  });
  if (!res.ok)
    throw Error(
      (await res.json().catch(() => null))?.detail ||
        "Request failed. Check the local server.",
    );
  return res.headers.get("content-type")?.includes("audio")
    ? res.blob()
    : res.json();
}
function upload(path: string, file: File, c: Opt, label = "Clean") {
  const body = new FormData();
  body.append("file", file);
  body.append("settings", JSON.stringify(c));
  body.append("label", label);
  return api(path, { method: "POST", body });
}
function wave(n: number) {
  return Array.from(
    { length: n },
    (_, i) =>
      0.08 +
      0.92 *
        Math.abs(Math.sin(i * 0.093) * Math.cos(i * 0.031)) *
        (0.24 + 0.76 * Math.abs(Math.cos(i * 7.19))),
  );
}
function Wave({
  data,
  pos = 0,
  onSeek,
}: {
  data: number[];
  pos?: number;
  onSeek?: (x: number) => void;
}) {
  return (
    <div
      className="wave"
      onClick={(e) => {
        const r = e.currentTarget.getBoundingClientRect();
        onSeek?.((e.clientX - r.left) / r.width);
      }}
    >
      {data.map((v, i) => (
        <i
          key={i}
          style={{
            height: Math.max(3, v * 96) + "%",
            background: i / data.length < pos ? "#49e1ca" : undefined,
          }}
        />
      ))}
    </div>
  );
}
function Home({ go, demo }: any) {
  const [pos, set] = useState(0.48);
  return (
    <main>
      <section className="hero">
        <div>
          <small>
            <b /> SARVAM AI　 /　 SPEECH EVALUATION
          </small>
          <h1>
            Find where
            <br />
            speech AI <em>breaks.</em>
          </h1>
          <p>Benchmark speech recognition against the way India speaks.</p>
          <div className="row">
            <button className="primary" onClick={() => go("Studio")}>
              Run a Benchmark <ArrowRight />
            </button>
            <button onClick={demo}>
              <Play /> Explore Demo
            </button>
          </div>
        </div>
        <article className="scope">
          <div className="row split">
            <small>
              <Activity /> SIGNAL EXPLORER
            </small>
            <span className="tag">Illustration</span>
          </div>
          <div className="plot">
            <Wave data={wave(110)} pos={pos} onSeek={set} />
            <div className="cursor" style={{ left: pos * 100 + "%" }} />
          </div>
          <input
            aria-label="Explore waveform"
            type="range"
            min="0"
            max="100"
            value={pos * 100}
            onChange={(e) => set(+e.target.value / 100)}
          />
          <div className="ticks">
            {["00:00", "00:02", "00:04", "00:06", "00:08"].map((t) => (
              <span key={t}>{t}</span>
            ))}
          </div>
          <div className="quote">
            {"Kal morning mujhe Pune se Mumbai ki ticket book karni hai"
              .split(" ")
              .map((w, i) => (
                <span
                  key={i}
                  className={
                    i === Math.min(10, Math.floor(pos * 11)) ? "highlight" : ""
                  }
                >
                  {w}{" "}
                </span>
              ))}
          </div>
        </article>
      </section>
      <section className="steps">
        {[
          [Mic, "Record speech", "Capture a clip or upload audio."],
          [
            SlidersHorizontal,
            "Simulate conditions",
            "Vary noise, speed and bandwidth.",
          ],
          [Activity, "Measure failures", "Trace edits to individual words."],
          [Layers3, "Improve settings", "Retest with language hints."],
        ].map(([Icon, title, line]: any, i) => (
          <div key={title}>
            <small>
              <Icon /> 0{i + 1}
            </small>
            <h3>{title}</h3>
            {line}
          </div>
        ))}
      </section>
    </main>
  );
}
function App() {
  const [start, Start] = useState(0),
    [end, End] = useState(0);
  const [cfg, C] = useState<Opt>(),
    [page, P] = useState("Home"),
    [c, set] = useState(initial),
    [file, F] = useState<File>(),
    [url, U] = useState(""),
    [meta, M] = useState<Opt>(),
    [data, D] = useState(wave(160)),
    [pos, X] = useState(0),
    [err, E] = useState(""),
    [busy, B] = useState(false),
    [job, J] = useState<Opt>(),
    [history, H] = useState<Opt[]>([]),
    [search, S] = useState(""),
    [record, R] = useState(""),
    [timer, T] = useState(0),
    [preview, V] = useState(""),
    [baseline, A] = useState<Opt>(),
    [zoom, Z] = useState(1);
  const previewToken = useRef(0);
  useEffect(() => {
    previewToken.current++;
    V("");
  }, [file, c.noise, c.levels, page]);
  const audio = useRef<HTMLAudioElement>(null),
    rec = useRef<MediaRecorder | null>(null),
    input = useRef<HTMLInputElement>(null);
  const patch = (v: Opt) => set((old) => ({ ...old, ...v }));
  const fail = (e: any) => E(e.message || "Unable to complete request.");
  const go = (p: string) => {
    P(p);
    E("");
    window.scrollTo(0, 0);
    if (p === "History") api("runs").then(H).catch(fail);
  };
  useEffect(() => {
    api("config").then(C).catch(fail);
    const release = () =>
      rec.current?.stream.getTracks().forEach((t) => t.stop());
    window.addEventListener("pagehide", release);
    return () => {
      window.removeEventListener("pagehide", release);
      release();
    };
  }, []);
  useEffect(() => () => URL.revokeObjectURL(url), [url]);
  useEffect(() => () => URL.revokeObjectURL(preview), [preview]);
  useEffect(() => {
    if (record === "recording") {
      const i = setInterval(() => T((t) => t + 1), 1000);
      return () => clearInterval(i);
    }
  }, [record]);
  useEffect(() => {
    if (timer >= 29 && record === "recording") rec.current?.stop();
  }, [timer]);
  async function load(f: File) {
    E("");
    M(undefined);
    F(undefined);
    V("");
    U("");
    B(true);
    X(0);
    try {
      if (f.size > 12000000) throw Error("Choose audio up to 12 MB.");
      const m = await upload("inspect", f, {});
      A(undefined);
      F(f);
      M(m);
      Start(0);
      End(m.seconds);
      U(URL.createObjectURL(f));
      const ctx = new AudioContext();
      try {
        const b = await ctx.decodeAudioData(await f.arrayBuffer());
        const a = b.getChannelData(0),
          n = Math.floor(a.length / 180);
        D(
          Array.from(
            { length: 180 },
            (_, i) =>
              a
                .subarray(i * n, (i + 1) * n)
                .reduce((v, w) => Math.max(v, Math.abs(w)), 0) /
              Math.max(0.01, m.peak),
          ),
        );
      } catch {
        D([]);
      } finally {
        ctx.close();
      }
    } catch (e) {
      fail(e);
    } finally {
      B(false);
    }
  }
  async function mic() {
    let stream: MediaStream | undefined;
    try {
      B(true);
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const r = new MediaRecorder(stream);
      r.onerror = () => {
        stream?.getTracks().forEach((t) => t.stop());
        R("");
        E("Recording failed. Check the audio device.");
      };
      rec.current = r;
      const chunks: Blob[] = [];
      r.ondataavailable = (e) => chunks.push(e.data);
      r.onstop = () => {
        r.stream.getTracks().forEach((t) => t.stop());
        R("");
        load(
          new File(
            chunks,
            "Microphone." + (r.mimeType.includes("mp4") ? "m4a" : "webm"),
            { type: r.mimeType },
          ),
        );
      };
      r.start();
      B(false);
      R("recording");
      T(0);
      E("");
    } catch {
      B(false);
      stream?.getTracks().forEach((t) => t.stop());
      E(
        "Microphone unavailable. Allow microphone access on localhost or upload a file.",
      );
    }
  }
  const paired =
    baseline && !baseline.replay && file && baseline.config.source === c.source;
  const levels = page === "Stress Lab" ? c.levels : [];
  const seconds =
    (meta?.seconds || 0) *
    (1 +
      levels.reduce(
        (s: number, l: string) => s + (l.endsWith("x") ? 1 / parseFloat(l) : 1),
        0,
      ));
  const estimate = (seconds * (cfg?.rate || 0)) / 60;
  const overBudget = cfg?.budget != null && estimate > cfg.budget;
  const overCap = cfg?.cap != null && levels.length + 1 > cfg.cap;
  async function run(f: File, opts: Opt) {
    B(true);
    E("");
    J(undefined);
    try {
      const { id } = await upload("runs", f, opts);
      go("Results");
      for (;;) {
        const result = await api("runs/" + id);
        J(result);
        if (!["running", "queued"].includes(result.state)) break;
        await new Promise((r) => setTimeout(r, 400));
      }
    } catch (e) {
      J(undefined);
      go("History");
      fail(e);
    } finally {
      B(false);
    }
  }
  function demo() {
    A(undefined);
    const opts = {
      ...initial,
      reference: cfg!.fixture,
      critical: "Pune,Mumbai,fifteen hundred",
      levels: quick,
      name: "Hinglish • illustrative",
    };
    set(opts);
    F(undefined);
    M(undefined);
    U("");
    B(true);
    api("demo")
      .then((j) => {
        J(j);
        go("Results");
      })
      .catch(fail)
      .finally(() => B(false));
  }
  if (!cfg)
    return (
      <main>
        <h2>VoiceBench AI</h2>
        {err ? (
          <p role="alert">{err}</p>
        ) : (
          <p role="status">Connecting to the local server…</p>
        )}
      </main>
    );
  const field = (k: string, title: string, options?: string[]) => (
    <label>
      {title}
      {options ? (
        <select value={c[k]} onChange={(e) => patch({ [k]: e.target.value })}>
          {options.map((x) => (
            <option key={x} value={x}>
              {x === "unknown" ? "Auto detect" : x}
            </option>
          ))}
        </select>
      ) : (
        <input value={c[k]} onChange={(e) => patch({ [k]: e.target.value })} />
      )}
    </label>
  );
  const live = c.source === "Live";
  const show =
    page === "Home"
      ? "Sample"
      : page === "Results"
        ? job?.config.source
        : c.source;
  return (
    <>
      <header>
        <nav>
          <button
            className="brand"
            disabled={busy || !!record}
            onClick={() => go("Home")}
          >
            <img src="/voicebench.svg" width="34" height="34" alt="" />
            VoiceBench <em>AI</em>
          </button>
          {[
            ["Studio", Mic],
            ["Stress Lab", FlaskConical],
            ["Datasets", Layers3],
            ["History", History],
            ["Settings", Settings2],
          ].map(([p, Icon]: any) => (
            <button
              key={p}
              className={page === p ? "active" : ""}
              disabled={busy || !!record}
              onClick={() => {
                if (p === "Stress Lab" && !c.levels.length)
                  patch({ levels: quick });
                go(p);
              }}
            >
              <Icon />
              {p}
            </button>
          ))}
          <small className="tag">
            {job?.replay && page === "Results" ? "Replay · " : ""}
            {show || "Sample"} mode
          </small>
        </nav>
      </header>
      {cfg.limitsValid === false && (
        <div role="alert">
          Live disabled. Check rates, budget and timeout in .env.
        </div>
      )}
      {err && <div role="alert">{err}</div>}
      {page === "Home" ? (
        busy ? (
          <p role="status">Loading VoiceBench AI sample…</p>
        ) : (
          <Home go={go} demo={demo} />
        )
      ) : (
        <main>
          <div className="row split">
            <h2>{page === "Studio" ? "Benchmark Studio" : page}</h2>
            {page === "Results" &&
              job &&
              !busy &&
              !job.replay &&
              !job.dataset &&
              file && (
                <button
                  onClick={() => {
                    if (!job.replay && job.id !== "example") A(job);
                    go(job.config.levels.length ? "Stress Lab" : "Studio");
                  }}
                >
                  Improve & retest <ArrowRight />
                </button>
              )}
          </div>
          {["Studio", "Stress Lab"].includes(page) && (
            <div className="workspace">
              <div>
                <article
                  onDragOver={(e) => e.preventDefault()}
                  onDrop={(e) => {
                    e.preventDefault();
                    if (!busy && !record && e.dataTransfer.files[0])
                      load(e.dataTransfer.files[0]);
                  }}
                >
                  <div className="row split">
                    <small>
                      <AudioLines /> AUDIO INPUT
                    </small>
                    <span>{file?.name || "Up to 30 s · 12 MB"}</span>
                  </div>
                  {!file ? (
                    <div className="drop">
                      <Wave data={data} />
                      <h3>
                        {record
                          ? "Recording · " + timer + " s"
                          : "Drop your recording here"}
                      </h3>
                      WAV, FLAC, MP3, OGG, WebM or M4A
                    </div>
                  ) : (
                    <>
                      <div style={{ overflowX: "auto" }}>
                        <div style={{ width: zoom * 100 + "%" }}>
                          <Wave
                            data={data}
                            pos={pos}
                            onSeek={(v) => {
                              if (audio.current)
                                audio.current.currentTime = v * meta!.seconds;
                            }}
                          />
                        </div>
                      </div>
                      <audio
                        ref={audio}
                        controls
                        src={url}
                        onTimeUpdate={(e) =>
                          X(e.currentTarget.currentTime / meta!.seconds)
                        }
                      />
                      <label>
                        Waveform zoom
                        <input
                          type="range"
                          min="1"
                          max="5"
                          value={zoom}
                          onChange={(e) => Z(+e.target.value)}
                        />
                      </label>
                      <details>
                        <summary>Trim recording</summary>
                        <div className="row">
                          <label>
                            From (s)
                            <input
                              type="number"
                              step=".1"
                              value={start}
                              onChange={(e) => Start(+e.target.value)}
                            />
                          </label>
                          <label>
                            To (s)
                            <input
                              type="number"
                              step=".1"
                              value={end}
                              onChange={(e) => End(+e.target.value)}
                            />
                          </label>
                          <button
                            disabled={
                              busy ||
                              start < 0 ||
                              end > meta!.seconds ||
                              end - start < 0.1
                            }
                            onClick={async () => {
                              try {
                                const blob = await upload("preview", file, {
                                  ...initial,
                                  start,
                                  end,
                                });
                                load(new File([blob], "Trimmed.wav"));
                              } catch (e) {
                                fail(e);
                              }
                            }}
                          >
                            Apply trim
                          </button>
                        </div>
                      </details>
                    </>
                  )}
                  <input
                    hidden
                    type="file"
                    accept="audio/*"
                    ref={input}
                    onChange={(e) => {
                      if (e.target.files?.[0]) load(e.target.files[0]);
                      e.target.value = "";
                    }}
                  />
                  <div className="row">
                    {record ? (
                      <>
                        <button
                          onClick={() => {
                            if (record === "recording") {
                              rec.current?.pause();
                              R("paused");
                            } else {
                              rec.current?.resume();
                              R("recording");
                            }
                          }}
                        >
                          <Pause />
                          {record === "paused" ? "Resume" : "Pause"}
                        </button>
                        <button onClick={() => rec.current?.stop()}>
                          <Square /> Stop
                        </button>
                      </>
                    ) : (
                      <>
                        <button
                          disabled={busy}
                          onClick={() => input.current?.click()}
                        >
                          <Upload /> Upload audio
                        </button>
                        <button disabled={busy} onClick={mic}>
                          <Mic /> Record
                        </button>
                        {file && (
                          <button
                            onClick={() => {
                              F(undefined);
                              M(undefined);
                              U("");
                              V("");
                              D(wave(160));
                            }}
                          >
                            Remove
                          </button>
                        )}
                      </>
                    )}
                  </div>
                  {meta && (
                    <p className="info">
                      {meta.seconds.toFixed(2)} s · {meta.size} bytes ·{" "}
                      {meta.rate || "—"} Hz · {meta.channels || "—"} ch ·{" "}
                      {meta.format} · RMS {meta.rms.toFixed(3)} · peak{" "}
                      {meta.peak.toFixed(3)} · {pct(meta.silence)} silence ·{" "}
                      {pct(meta.clip)} clipped
                      <br />
                      {meta.issues.join(" ")}
                    </p>
                  )}
                </article>
                {page === "Stress Lab" && (
                  <article>
                    <small>CONDITIONS · CLEAN INCLUDED</small>
                    <div className="row">
                      {["Quick", "Full noise", "Reset"].map((v, i) => (
                        <button
                          key={v}
                          onClick={() =>
                            patch({
                              levels: [quick, cfg.levels.slice(0, 6), []][i],
                            })
                          }
                        >
                          {v}
                        </button>
                      ))}
                    </div>
                    {field("noise", "Synthetic noise", ["Pink", "White"])}
                    <div className="row">
                      {cfg.levels.map((l: string) => (
                        <button
                          key={l}
                          className={levels.includes(l) ? "active" : ""}
                          onClick={() =>
                            patch({
                              levels: levels.includes(l)
                                ? levels.filter((v: string) => v !== l)
                                : [...levels, l],
                            })
                          }
                        >
                          {l}
                        </button>
                      ))}
                    </div>
                    <label>
                      Maximum WER (%)
                      <input
                        type="number"
                        min="0"
                        max="1000"
                        value={Math.round(c.limit * 100)}
                        onChange={(e) =>
                          patch({ limit: +e.target.value / 100 })
                        }
                      />
                    </label>
                    {file && (
                      <>
                        <label>
                          Preview condition
                          <select
                            key={JSON.stringify([c.noise, c.levels])}
                            defaultValue=""
                            onChange={async (e) => {
                              const token = ++previewToken.current;
                              V("");
                              try {
                                const blob = await upload(
                                  "preview",
                                  file,
                                  c,
                                  e.target.value,
                                );
                                if (token === previewToken.current)
                                  V(URL.createObjectURL(blob));
                              } catch (e) {
                                fail(e);
                              }
                            }}
                          >
                            <option disabled value="">
                              Select audio
                            </option>
                            {["Clean", ...levels].map((l) => (
                              <option key={l}>{l}</option>
                            ))}
                          </select>
                        </label>
                        {preview && <audio controls src={preview} />}
                      </>
                    )}
                  </article>
                )}
                <article>
                  <label>
                    Reference transcript · optional
                    <textarea
                      placeholder="Enter exactly what was said, in the expected output script"
                      value={c.reference}
                      onChange={(e) => patch({ reference: e.target.value })}
                    />
                  </label>
                  {field(
                    "critical",
                    "Critical words or phrases, comma separated",
                  )}
                  <p>
                    Reference stays local. Translation is unscored. Match the
                    reference script to your selected mode.
                  </p>
                </article>
              </div>
              <aside>
                {paired && (
                  <article>
                    <small>RETEST · ONE CHANGE</small>
                    <p>
                      Reuse the clip and conditions. Confirm any new charge
                      below.
                    </p>
                    <button
                      onClick={() =>
                        set({ ...baseline.config, language: "unknown" })
                      }
                    >
                      Auto detect
                    </button>
                    <button
                      onClick={() => set({ ...baseline.config, terms: "" })}
                    >
                      Clear keyterms
                    </button>
                    <button
                      onClick={() =>
                        set({
                          ...baseline.config,
                          terms: "",
                          model:
                            baseline.config.model === "saaras:v4"
                              ? "saaras:v3"
                              : "saaras:v4",
                        })
                      }
                    >
                      Switch model without hints
                    </button>
                  </article>
                )}
                <article>
                  <small>
                    <Settings2 /> CONFIGURATION
                  </small>
                  {field("source", "Run mode", ["Sample", "Live"])}
                  {!live ? (
                    <p>
                      Fixed Hinglish fixture, independent of audio and settings.
                      Use Explore Demo for its matching reference.
                    </p>
                  ) : (
                    <p>
                      Audio and keyterms go to Sarvam.{" "}
                      {cfg.configured ? "Key configured." : "Missing API key."}
                    </p>
                  )}
                  {field("name", "Run name")}
                  {field("model", "Sarvam model", ["saaras:v4", "saaras:v3"])}
                  {field("language", "Input language", cfg.languages)}
                  {field("mode", "Output mode", cfg.modes)}
                  {c.model === "saaras:v4" &&
                    field("terms", "Keyterms · comma separated")}
                  <details>
                    <summary>Scoring & privacy</summary>
                    {field(
                      "annotations",
                      "Language tags · one per normalized word, e.g. hi en hi",
                    )}
                    {field("accent", "Self-reported accent")}
                    {field("fillers", "Ignore fillers · space separated")}
                    {[
                      ["digits", "Convert decimal digits"],
                      ["punctuation", "Clean punctuation"],
                      ["retain", "Save transcript and reference in history"],
                    ].map(([k, l]) => (
                      <label key={k}>
                        <input
                          type="checkbox"
                          checked={c[k]}
                          onChange={() => patch({ [k]: !c[k] })}
                        />
                        {l}
                      </label>
                    ))}
                  </details>
                  <hr />
                  {levels.length + 1} clips · {seconds.toFixed(1)} s ·{" "}
                  {live ? levels.length + 1 : 0} requests{" "}
                  {live && (overBudget || overCap) && (
                    <p role="alert">
                      {overBudget && (
                        <>Estimated cost exceeds ₹{cfg.budget}. </>
                      )}
                      {overCap && (
                        <>Selected conditions exceed {cfg.cap} requests.</>
                      )}
                    </p>
                  )}
                  <h3>≈ ₹{live ? estimate.toFixed(3) : "0"}</h3>
                  <button
                    className="primary full"
                    disabled={
                      !file ||
                      !!record ||
                      busy ||
                      (live && (!cfg.configured || overBudget || overCap))
                    }
                    onClick={() => {
                      if (
                        !live ||
                        confirm(
                          "Send " +
                            (levels.length + 1) +
                            " clips to Sarvam for approximately ₹" +
                            estimate.toFixed(3) +
                            "?",
                        )
                      )
                        run(file!, {
                          ...c,
                          terms: c.model === "saaras:v4" ? c.terms : "",
                          levels,
                          approve: live,
                        });
                    }}
                  >
                    {busy
                      ? "Processing…"
                      : live
                        ? "Run paid benchmark"
                        : "Run sample"}
                    <ArrowRight />
                  </button>
                </article>
              </aside>
            </div>
          )}
          {page === "Results" && job && (
            <>
              {busy ? (
                <article>
                  {job.state} · {job.current} · {job.rows.length} /{" "}
                  {job.config.levels.length + 1}
                  <button
                    onClick={() =>
                      api("runs/" + job.id + "/cancel", {
                        method: "POST",
                        body: "{}",
                      }).catch(fail)
                    }
                  >
                    Cancel
                  </button>
                </article>
              ) : (
                <>
                  {job.id !== "example" &&
                    (job.replay || job.dataset || !file ? (
                      <p className="interactive">
                        Retest unavailable. The original audio is not attached
                        to this report.{" "}
                        {!job.config.reference &&
                          "The reference is also unavailable."}{" "}
                        Upload or record the same clip in Studio to start a new
                        benchmark.{" "}
                        <button onClick={() => go("Studio")}>
                          Open Studio
                        </button>
                      </p>
                    ) : (
                      !job.config.reference?.trim() && (
                        <p className="interactive">
                          Enter a reference in Studio to score a retest. Without
                          it, only transcription is available.
                        </p>
                      )
                    ))}
                  <Report key={job.id} j={job} baseline={baseline} />
                </>
              )}
            </>
          )}
          {page === "History" && (
            <>
              <div className="row">
                <input
                  placeholder="Search runs"
                  value={search}
                  onChange={(e) => S(e.target.value)}
                />
                <button onClick={() => go("Studio")}>New benchmark</button>
              </div>
              <p>
                {history.length} saved runs ·{" "}
                {history.reduce((s, j) => s + j.summary.success, 0)} successful
                clips · ₹
                {history.reduce((s, j) => s + j.estimated, 0).toFixed(3)}{" "}
                estimated
              </p>
              {!history.length && <p>Run a benchmark to see results here.</p>}
              {history
                .filter((j) =>
                  j.config.name.toLowerCase().includes(search.toLowerCase()),
                )
                .map((j) => (
                  <article key={j.id} className="row split">
                    <div>
                      {j.config.name} · {j.config.source}
                      <p>
                        {new Date(j.created * 1000).toLocaleString()} ·{" "}
                        {j.config.mode} · normalized micro WER{" "}
                        {pct(j.summary.micro)} ·{" "}
                        {j.normalizationVersion ?? "legacy"}
                      </p>
                    </div>
                    <button
                      onClick={() => {
                        J({ ...j, replay: true });
                        go("Results");
                      }}
                    >
                      Replay
                    </button>
                    <button onClick={() => A(j)}>
                      {baseline?.id === j.id ? "Pinned" : "Pin to compare"}
                    </button>
                    <button aria-label="Download JSON" onClick={() => save(j)}>
                      <Download />
                    </button>
                    <button
                      aria-label="Delete"
                      onClick={async () => {
                        if (confirm("Delete saved run?")) {
                          try {
                            await api("runs/" + j.id, { method: "DELETE" });
                          } catch (e) {
                            fail(e);
                            return;
                          }
                          go("History");
                        }
                      }}
                    >
                      <Trash2 />
                    </button>
                  </article>
                ))}
            </>
          )}
          <div hidden={page !== "Datasets"}>
            <Dataset
              lockNavigation={B}
              cfg={cfg}
              c={c}
              api={api}
              upload={upload}
              open={(j: Opt) => {
                J({ ...j, dataset: true });
                go("Results");
              }}
            />
          </div>
          {page === "Settings" && (
            <article>
              <h3>VoiceBench AI v1.1 · Local server connected</h3>Sarvam key{" "}
              {cfg.configured ? "present (unverified)" : "missing"} · ₹
              {cfg.rate}/min
              {cfg.cap != null && <> · {cfg.cap} requests per run</>}
              {cfg.budget != null && <> · ₹{cfg.budget} per run</>}
              <p>
                Edit .env and restart to change settings. Audio is temporary.
                History saves metrics and run names unless transcript retention
                is enabled. Use History to delete saved records.
              </p>
              <a href="/docs">Developer API ↗</a>
              <p>
                <strong>VoiceBench AI</strong>
                <br />
                Developed by{" "}
                <a href="https://github.com/divijkulkarni">Divij Kulkarni</a>
                <br />
                Powered by Sarvam AI
              </p>
              <p>
                <a href="/LICENSE">MIT License</a> ·{" "}
                <a href="/THIRD_PARTY_NOTICES.md">Third-party notices</a>
              </p>
            </article>
          )}
        </main>
      )}
      {page !== "Settings" && (
        <footer className="app-footer">© 2026 Divij Kulkarni</footer>
      )}
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
