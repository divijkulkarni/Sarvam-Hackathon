import { sample } from "./syntheticWav";
import { mockDataset } from "./mockDataset";
import { test, expect } from "@playwright/test";
import fs from "node:fs";
const reference =
  "Kal morning mujhe Pune se Mumbai ki ticket book karni hai budget fifteen hundred rupees hai aur return ticket cancel mat karna";
async function studio(page: any) {
  await page.goto("/");
  await page.getByText("Run a Benchmark").click();
  await page.getByLabel("Run mode").selectOption("Sample");
  await page.locator("input[type=file]").first().setInputFiles(sample);
  await expect(
    page.getByText(/Audio is loaded for local preview/),
  ).toBeVisible();
  await expect(page.getByText("Run sample")).toBeDisabled();
  await page.locator("textarea").fill(reference);
}
test("exports and real chart points", async ({ page }) => {
  await page.goto("/");
  await page.getByText("Explore Demo").click();
  await expect(page.locator(".chart circle")).toHaveCount(4);
  const data: any = {};
  for (const type of ["JSON", "CSV", "Markdown"]) {
    const d = page.waitForEvent("download");
    await page.getByText(type, { exact: true }).click();
    data[type] = fs.readFileSync(await (await d).path(), "utf8");
  }
  const j = JSON.parse(data.JSON);
  expect(j.product).toBe("VoiceBench AI");
  expect(j.projectOwner).toBe("Divij Kulkarni");
  expect(data.Markdown).toContain("© 2026 Divij Kulkarni");
  expect(data.CSV).toContain("VoiceBench AI,Divij Kulkarni");
  expect(j.provider).toBeNull();
  expect(j.config.source).toBe("Sample");
  expect(data.Markdown).toContain("Sample");
  expect(data.CSV).toContain("Sample");
  fs.writeFileSync("qa-export.csv", data.CSV);
  const csv = data.CSV.trim().split("\n");
  expect(csv).toHaveLength(5);
  for (const [i, r] of j.rows.entries()) {
    expect(+csv[i + 1].split(",")[1]).toBe(r.normalized.wer);
    expect(
      await page.locator("tbody tr").nth(i).locator("td").nth(1).innerText(),
    ).toBe((100 * r.normalized.wer).toFixed(1) + "%");
  }
  await page.getByRole("button", { name: "CER", exact: true }).click();
  await expect(page.locator(".chart circle")).toHaveCount(4);
  expect((await page.pdf({ path: "qa-print.pdf" })).length).toBeGreaterThan(
    5000,
  );
});
test("poll interruption does not crash results", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await studio(page);
  let n = 0;
  await page.route("**/api/runs/*", async (route) => {
    if (n++ === 0)
      return route.fulfill({
        json: {
          state: "running",
          id: "local",
          rows: [],
          config: { levels: [], source: "Sample" },
        },
      });
    return route.fulfill({
      status: 503,
      json: { detail: "Polling interrupted" },
    });
  });
  if (await page.getByText("Remove", { exact: true }).first().isVisible())
    await page.getByText("Remove", { exact: true }).first().click();
  await page.getByText("Run sample").click();
  await expect(page.getByRole("alert")).toContainText("Polling interrupted", {
    timeout: 3000,
  });
  expect(errors).toEqual([]);
});
test("layout and offline rehearsal", async ({ page }) => {
  const external: string[] = [];
  page.on("request", (r) => {
    if (
      /^https?:/.test(r.url()) &&
      !r.url().startsWith("http://127.0.0.1:8799/")
    )
      external.push(r.url());
  });
  await page.goto("/");
  for (const [width, height] of [
    [1920, 1080],
    [1536, 864],
    [1366, 768],
    [1280, 720],
    [1024, 768],
    [768, 1024],
    [430, 932],
    [390, 844],
    [360, 800],
  ]) {
    await page.setViewportSize({ width, height });
    await page.getByText("Explore Demo").click();
    await expect(page.getByText("Transcript comparison")).toBeVisible();
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(width);
    if (width === 1366 || width === 360)
      await page.screenshot({ path: "qa-" + width + ".png", fullPage: true });
    await page.locator(".brand").click();
  }

  expect(external).toEqual([]);
});
test("microphone lifecycle with browser test device", async ({
  playwright,
}) => {
  const b = await playwright.chromium.launch({
    channel: "msedge",
    args: [
      "--use-fake-device-for-media-stream",
      "--use-fake-ui-for-media-stream",
    ],
  });
  try {
    const p = await b.newPage();
    await p.goto("http://127.0.0.1:8799/");
    await p.getByText("Run a Benchmark").click();
    await p.evaluate(() => {
      const g = navigator.mediaDevices.getUserMedia.bind(
        navigator.mediaDevices,
      );
      navigator.mediaDevices.getUserMedia = async (o) => {
        const stream = await g(o);
        (window as any).qaTrack = stream.getTracks()[0];
        return stream;
      };
    });
    for (let i = 0; i < 2; i++) {
      await p.getByText("Record", { exact: true }).click();
      await p
        .getByText(/Recording · 1 s/)
        .or(p.getByText("Pause", { exact: true }))
        .first()
        .waitFor();
      await p.waitForTimeout(650);
      await p.getByText("Pause", { exact: true }).click();
      await p.getByText("Resume", { exact: true }).click();
      await p.getByText("Stop", { exact: true }).click();
      await expect(p.getByText("Run sample")).toBeDisabled();
      expect(await p.evaluate(() => (window as any).qaTrack.readyState)).toBe(
        "ended",
      );
    }
  } finally {
    await b.close();
  }
});
test("demo label follows home mode", async ({ page }) => {
  await studio(page);
  await page.getByLabel("Run mode").selectOption("Live");
  await page.locator(".brand").click();
  await expect(page.getByText("Sample mode")).toBeVisible({ timeout: 2000 });
});

test("stress preview, threshold, retest and privacy", async ({ page }) => {
  await studio(page);
  await page.getByText("Stress Lab", { exact: true }).click();
  await page.getByLabel("Maximum WER").fill("10");
  await page.getByLabel("Preview condition").selectOption("10 dB");
  await expect(page.locator("audio")).toHaveCount(2);
  await page.getByLabel("Synthetic noise").selectOption("White");
  await expect(page.locator("audio")).toHaveCount(1);
  if (await page.getByText("Remove", { exact: true }).first().isVisible())
    await page.getByText("Remove", { exact: true }).first().click();
  await page.getByText("Run sample").click();
  await expect(page.getByText(/First observed failure at 5 dB/)).toBeVisible();
  await page.getByText("Improve & retest").click();
  await page.getByLabel("Input language").selectOption("hi-IN");
  if (await page.getByText("Remove", { exact: true }).first().isVisible())
    await page.getByText("Remove", { exact: true }).first().click();
  await page.getByText("Run sample").click();
  await expect(page.getByText(/No WER change/)).toBeVisible();
  await page.getByText("History", { exact: true }).click();
  await page.getByText("Replay", { exact: true }).first().click();
  await expect(page.getByText(/Metrics-only history/)).toBeVisible();
  expect(await page.evaluate(() => localStorage.length)).toBe(0);
});
test("reject corrupt audio and unconfigured Live", async ({ page }) => {
  await page.goto("/");
  await page.getByText("Run a Benchmark").click();
  await page
    .locator("input[type=file]")
    .first()
    .setInputFiles({
      name: "bad.wav",
      mimeType: "audio/wav",
      buffer: Buffer.from("not audio"),
    });
  await expect(page.getByRole("alert")).toBeVisible();
  await page.locator("input[type=file]").first().setInputFiles(sample);
  await page.getByLabel("Run mode").selectOption("Live");
  await expect(page.getByText("Run paid benchmark")).toBeDisabled();
  await expect(page.getByText(/Missing API key/)).toBeVisible();
});
test("multi-clip labels and invalid manifest", async ({ page }) => {
  await mockDataset(page);
  await page.locator(".brand").waitFor();
  await page.evaluate(() => {
    location.hash = "research";
  });
  await page.getByRole("heading", { name: "Research tools" }).waitFor();
  const f = sample.buffer;
  await page.getByLabel("Add recordings").setInputFiles(
    ["a", "b"].map((n) => ({
      name: n + ".wav",
      mimeType: "audio/wav",
      buffer: f,
    })),
  );
  await expect(page.getByText(/2 clips/)).toBeVisible();
  await page.locator('input[accept=".json"]').setInputFiles({
    name: "bad.json",
    mimeType: "application/json",
    buffer: Buffer.from("{}"),
  });
  await expect(page.getByText(/Invalid manifest/)).toBeVisible();
  await page.getByText("Run dataset").click();
  await expect(page.getByText(/2 succeeded/)).toBeVisible();
});

test("dataset keeps its recorded source when settings change", async ({
  page,
}) => {
  await mockDataset(page);
  await page.locator(".brand").waitFor();
  await page.evaluate(() => {
    location.hash = "research";
  });
  await page.getByRole("heading", { name: "Research tools" }).waitFor();
  await page.getByLabel("Add recordings").setInputFiles(sample);
  await page.getByText("Run dataset").click();
  await expect(page.getByText(/1 succeeded/)).toBeVisible();
  await page.getByRole("button", { name: "Evaluate Speech" }).click();
  await page.getByLabel("Run mode").selectOption("Sample");
  await page.locator(".brand").waitFor();
  await page.evaluate(() => {
    location.hash = "research";
  });
  await page.getByRole("heading", { name: "Research tools" }).waitFor();
  await expect(page.getByText(/Results from Live/)).toBeVisible();
});

test("project identity, notices and print attribution", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveTitle(
    "VoiceBench AI · Find where speech AI breaks.",
  );
  await expect(page.locator('link[rel="icon"]')).toHaveAttribute(
    "href",
    "/voicebench.svg",
  );
  await expect(page.locator(".brand img")).toHaveJSProperty("naturalWidth", 40);
  await expect(page.locator('meta[name="author"]')).toHaveAttribute(
    "content",
    "Divij Kulkarni",
  );
  await expect(page.locator(".hero p")).toHaveText(
    "Benchmark Hindi and Marathi speech, including Romanized text and English code-mixing. Compare clean and noisy transcripts and review possible changes in meaning.",
  );
  await expect(page.locator(".app-footer")).toHaveText("© 2026 Divij Kulkarni");
  const schema = await (await page.request.get("/openapi.json")).json();
  expect(schema.info.license.identifier).toBe("MIT");
  expect(schema.info.contact.name).toBe("Divij Kulkarni");
  for (const section of [
    "Evaluate Speech",
    "Stress Lab",
    "Results",
    "History",
    "Settings",
  ]) {
    await page.getByRole("button", { name: section, exact: true }).click();
    await expect(page.locator(".brand")).toContainText("VoiceBench AI");
  }
  await expect(page.getByText(/Developed by Divij Kulkarni/)).toBeVisible();
  expect(await (await page.request.get("/LICENSE")).text()).toContain(
    "Copyright (c) 2026 Divij Kulkarni",
  );
  expect(
    await (await page.request.get("/THIRD_PARTY_NOTICES.md")).text(),
  ).toContain("Cole Bemis");
  await page.locator(".brand").click();
  await page.getByText("Explore Demo").click();
  await page.emulateMedia({ media: "print" });
  await expect(page.locator(".print-heading")).toContainText("VoiceBench AI");
  await expect(page.locator(".print-heading")).toContainText(
    "Illustrative sample",
  );
  await expect(page.locator(".print-heading")).toContainText(
    "© 2026 Divij Kulkarni",
  );
  await expect(page.locator(".print-heading")).toBeVisible();
  const missing = await page.goto("/missing-page");
  expect(missing?.status()).toBe(404);
  await expect(page).toHaveTitle(/VoiceBench AI/);
});

test("ambiguous dataset filenames cannot overwrite clip references", async ({
  page,
}) => {
  await page.goto("/");
  await page.locator(".brand").waitFor();
  await page.evaluate(() => {
    location.hash = "research";
  });
  await page.getByRole("heading", { name: "Research tools" }).waitFor();
  const clip = {
    name: "same.wav",
    mimeType: "audio/wav",
    buffer: sample.buffer,
  };
  await page.getByLabel("Add recordings").setInputFiles([clip, clip]);
  await expect(page.getByText(/2 clips/)).toBeVisible();
  const fields = page.locator("details").filter({ hasText: "same.wav" });
  for (const [i, label] of ["first", "second"].entries()) {
    await fields.nth(i).locator("summary").click();
    await fields.nth(i).getByLabel("reference").fill(label);
  }
  const manifest = page.locator('input[accept=".json"]');
  const entry = {
    name: "same.wav",
    reference: "replacement",
    critical: "",
    expected: "unknown",
  };
  const load = (entries: (typeof entry)[]) =>
    manifest.setInputFiles({
      name: "labels.json",
      mimeType: "application/json",
      buffer: Buffer.from(JSON.stringify(entries)),
    });
  await expect(page.getByText("Export labels JSON")).toHaveCount(0);
  await load([entry]);
  await expect(page.getByText(/Duplicate filename/)).toBeVisible();
  await expect(fields.nth(1).getByLabel("reference")).toHaveValue("second");
  await fields.nth(1).getByText("Remove").click();
  await expect(page.getByText("Export labels JSON")).toBeVisible();
  await load([entry, { ...entry, reference: "different" }]);
  await expect(page.getByText(/Duplicate filename/)).toBeVisible();
  await expect(fields.first().getByLabel("reference")).toHaveValue("first");
  await load([entry]);
  await expect(fields.first().getByLabel("reference")).toHaveValue(
    "replacement",
  );
  await expect(page.getByText(/Duplicate filename/)).toHaveCount(0);
});

test("script warnings, evaluation profiles and private replay", async ({
  page,
}) => {
  await studio(page);
  await page
    .locator("textarea")
    .fill(
      "कल मॉर्निंग मुझे पुणे से मुंबई की टिकट बुक करनी है बजट 1500 रुपये है और रिटर्न टिकट कैंसल मत करना",
    );
  if (await page.getByText("Remove", { exact: true }).first().isVisible())
    await page.getByText("Remove", { exact: true }).first().click();
  await page.getByText("Run sample").click();
  await expect(
    page.getByText(/Different writing systems/).first(),
  ).toBeVisible();
  await page.getByLabel("Evaluation metric").selectOption("enhanced");
  await expect(page.locator("tbody td").nth(1)).toHaveText("—");
  await expect(
    page.getByText("Experimental cross-script review"),
  ).toBeVisible();
  await expect(page.locator("tbody td").nth(6)).toHaveText("0");
  await expect(page.getByText(/Noise robustness has not/)).toBeVisible();
  const read = async (name: string) => {
    const d = page.waitForEvent("download");
    await page.getByText(name, { exact: true }).click();
    return fs.readFileSync(await (await d).path(), "utf8");
  };
  const j = JSON.parse(await read("JSON"));
  expect(j.selectedSummary.micro).toBeNull();
  const diag = j.rows[0].diagnostic;
  expect(diag.evidenceVersion).toBe("review-2");
  expect(diag.proposed).toBeGreaterThan(0);
  expect(diag.unresolved).toBe(diag.score.unresolvedWords);
  expect(diag.total).toBe(
    diag.literal +
      diag.proposed +
      diag.differences +
      diag.unresolved +
      diag.insertions +
      diag.deletions,
  );
  await expect(page.getByLabel("Cross-script review")).toContainText(
    diag.unresolved + " unresolved",
  );
  expect(j.profiles.enhanced.estimate.experimental).toBe(true);
  await expect(
    page.getByText("Enhanced · cross-script estimate"),
  ).toBeVisible();
  await expect(
    page.getByRole("columnheader", {
      name: "Experimental WER / projected CER",
    }),
  ).toBeVisible();
  expect(j.rows[0].strict.wer).toBeGreaterThan(0);
  expect(j.rows[0].entities[0][0].amount).toBe("1500");
  const csv = await read("CSV");
  expect(csv).toContain("wer_fraction,wer_percent,cer_fraction,cer_percent");
  expect(csv).toContain("enhanced,multilingual-9,unscored");
  expect(csv).toContain("experimental_wer,experimental_projected_cer");
  expect(csv.split("\n")[1].split(",")[15]).toBe("");
  const md = await read("Markdown");
  expect(md).toContain("Different writing systems");
  expect(md).toContain("Micro WER —");
  await page.getByLabel("Evaluation metric").selectOption("strict");
  await expect(page.locator("tbody td").nth(1)).not.toHaveText("0.0%");
  await page.emulateMedia({ media: "print" });
  await expect(
    page.locator("input:visible,button:visible,select:visible"),
  ).toHaveCount(0);
  await expect(page.locator(".print-only").first()).toBeVisible();
  await page.emulateMedia({ media: "screen" });
  await page.getByText("History", { exact: true }).click();
  await page.getByText("Replay", { exact: true }).first().click();
  await expect(page.getByText(/Retest unavailable/)).toBeVisible();
  await expect(page.getByText(/Metrics-only history/)).toBeVisible();
  await expect(
    page.getByText(/Different writing systems/).first(),
  ).toBeVisible();
});
test("review negation and amount differences", async ({ page }) => {
  await studio(page);
  await page
    .locator("textarea")
    .fill(
      reference
        .replace("fifteen hundred", "two thousand")
        .replace(" mat ", " "),
    );
  if (await page.getByText("Remove", { exact: true }).first().isVisible())
    await page.getByText("Remove", { exact: true }).first().click();
  await page.getByText("Run sample").click();
  await expect(page.getByText(/confirmed · amount/).first()).toBeVisible();
  await expect(page.getByText(/review · negation/)).toBeVisible();
});

test("comparisons require matching policies and complete paired scores", async ({
  page,
}) => {
  const demo = await (await page.request.get("/api/demo")).json();
  const base = {
    ...demo,
    state: "complete",
    pairing: "pair",
    id: "base",
    version: "1.1",
    created: 1,
  };
  const cases = [
    [{ summary: { ...base.summary, micro: 0 } }, "Observed improvement"],
    [{ summary: { ...base.summary, micro: 1 } }, "Observed regression"],
    [{}, "No WER change"],
    [{ summary: { ...base.summary, micro: null } }, "Unpaired or incomplete"],
    [{ state: "failed" }, "Unpaired or incomplete"],
    [{ pairing: "different-clip" }, "Unpaired or incomplete"],
    [{ pairing: "different-levels" }, "Unpaired or incomplete"],
    [
      { normalizationVersion: undefined, profiles: undefined },
      "Different normalization versions",
    ],
  ] as const;
  const runs = [
    base,
    ...cases.map(([change], i) => ({ ...base, ...change, id: "mock" + i })),
  ];
  await page.route("**/api/runs", (r) => r.fulfill({ json: runs }));
  await page.goto("/");
  for (const [i, [, message]] of cases.entries()) {
    await page.getByText("History", { exact: true }).click();
    if (i === 0) await page.getByText("Pin to compare").first().click();
    await page
      .getByText("Replay", { exact: true })
      .nth(i + 1)
      .click();
    await expect(page.getByText(new RegExp(message)).first()).toBeVisible();
  }
});

test("personal mode permits all conditions and keeps payment confirmation", async ({
  page,
}) => {
  let submitted = false;
  await page.route("**/api/runs", async (route) => {
    if (route.request().method() === "POST") {
      submitted = true;
      await route.abort();
      return;
    }
    await route.continue();
  });
  await page.route("**/api/config", async (route) => {
    const response = await route.fetch();
    const cfg = await response.json();
    expect(cfg.cap).toBeNull();
    expect(cfg.budget).toBeNull();
    await route.fulfill({ json: { ...cfg, configured: true, rate: 300 } });
  });
  await studio(page);
  await page.getByLabel("Run mode").selectOption("Live");
  await page.getByText("Stress Lab", { exact: true }).click();
  await page.getByRole("button", { name: "Reset", exact: true }).click();
  const config = await (await page.request.get("/api/config")).json();
  for (const level of config.levels)
    await page.getByRole("button", { name: level, exact: true }).click();
  await expect(page.getByText(/15 requests/)).toBeVisible();
  const button = page.getByText("Run paid benchmark");
  await expect(button).toBeEnabled();
  const prompt = page.waitForEvent("dialog");
  const click = button.click();
  const dialog = await prompt;
  expect(dialog.message()).toContain("Send 15 clips");
  await dialog.dismiss();
  await click;
  expect(submitted).toBe(false);
  await page.locator(".brand").waitFor();
  await page.evaluate(() => {
    location.hash = "research";
  });
  await page.getByRole("heading", { name: "Research tools" }).waitFor();
  await page.getByLabel("Add recordings").setInputFiles(sample);
  await expect(page.getByText("Run dataset", { exact: true })).toBeEnabled();
  await page.getByText("Settings", { exact: true }).click();
  await expect(page.getByText(/requests per run|₹ per run/)).toHaveCount(0);
});

test("INR variants keep original text and export a single canonical amount", async ({
  page,
}) => {
  await studio(page);
  const ref =
    "कल मॉर्निंग मुझे पुणे से मुंबई की टिकट बुक करनी है, बजट १५००.०० रूपया है और रिटर्न टिकट कैंसल मत करना।";
  await page.locator("textarea").fill(ref);
  if (await page.getByText("Remove", { exact: true }).first().isVisible())
    await page.getByText("Remove", { exact: true }).first().click();
  await page.getByText("Run sample").click();
  await page.getByLabel("Evaluation metric").selectOption("enhanced");
  await expect(page.locator("tbody td").nth(1)).toHaveText("—");
  await expect(
    page.getByText("Experimental cross-script review"),
  ).toBeVisible();
  await expect(page.locator("tbody td").nth(6)).toHaveText("0");
  const read = async (name: string) => {
    const dl = page.waitForEvent("download");
    await page.getByText(name, { exact: true }).click();
    return fs.readFileSync(await (await dl).path(), "utf8");
  };
  const j = JSON.parse(await read("JSON"));
  expect(j.config.reference).toBe(ref);
  expect(j.rows[0].risks).toEqual([]);
  for (const entities of j.rows[0].entities) {
    expect(entities).toHaveLength(1);
    expect(entities[0].canonical).toBe("inr 1500");
  }
  const [header, row] = (await read("CSV")).trim().split("\n");
  for (const key of [
    "wer_fraction",
    "wer_percent",
    "cer_fraction",
    "risk_count",
  ]) {
    expect(row.split(",")[header.split(",").indexOf(key)]).toBe(
      key === "risk_count" ? "0" : "",
    );
  }
  expect(await read("Markdown")).toContain("Micro WER —");
  await page.emulateMedia({ media: "print" });
  await expect(page.locator(".textgrid > div").first()).toContainText("रूपया");
  expect((await page.pdf()).length).toBeGreaterThan(5000);
});

test("unfamiliar script review keeps originals and abstains", async ({
  page,
}) => {
  await studio(page);
  await page.locator("textarea").fill("অচেনা নাম 42");
  if (await page.getByText("Remove", { exact: true }).first().isVisible())
    await page.getByText("Remove", { exact: true }).first().click();
  await page.getByText("Run sample").click();
  await page.getByLabel("Evaluation metric").selectOption("enhanced");
  const review = page.getByLabel("Cross-script review");
  await expect(review).toContainText("unresolved");
  await expect(page.getByText(/Semantic coverage · unsupported/)).toBeVisible();
  await expect(page.locator("tbody td").nth(6)).toHaveText("4 review cues");
  await review.locator("summary").click();
  await expect(review).toContainText("অচেনা");
  await expect(review.locator(".equal")).toHaveCount(0);
  await expect(page.getByText(/Enhanced results are incomplete/)).toBeVisible();
});

test("focused routes and audio isolation", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Results", exact: true }).click();
  await expect(page.getByText("No benchmark loaded")).toBeVisible();
  await page.getByRole("button", { name: "Evaluate Speech" }).click();
  const language = page.getByLabel("Input language");
  await expect(language.locator("option")).toHaveText([
    "Hindi · hi-IN",
    "Marathi · mr-IN",
    "Auto detect",
  ]);
  await language.selectOption("mr-IN");
  await page.locator("input[type=file]").first().setInputFiles(sample);
  await expect(
    page.getByText(/Audio is loaded for local preview/),
  ).toBeVisible();
  await expect(page.getByText("Run sample")).toBeDisabled();
  await page.locator(".brand").waitFor();
  await page.evaluate(() => {
    location.hash = "research";
  });
  await page.getByRole("heading", { name: "Research tools" }).waitFor();
  await page.getByLabel("Add recordings").setInputFiles(sample);
  await expect(page.getByText("Run dataset")).toBeDisabled();
});

test("existing out-of-scope reports remain readable", async ({ page }) => {
  const demo = await (await page.request.get("/api/demo")).json();
  demo.config.language = "bn-IN";
  demo.created = 1;
  demo.id = "legacy";
  delete demo.simulation;
  await page.route("**/api/runs", (r) => r.fulfill({ json: [demo] }));
  await page.goto("/");
  await page.getByText("History", { exact: true }).click();
  await page.getByText("Replay", { exact: true }).click();
  await expect(page.getByText(/bn-IN is outside/)).toBeVisible();
  await expect(page.getByText(/No provider measurements/)).toBeVisible();
});
