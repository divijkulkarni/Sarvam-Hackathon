import { test, expect, type Page } from "@playwright/test";
import { sample } from "./syntheticWav";

async function openStudio(page: Page) {
  await page.goto("/");
  await page
    .getByRole("button", { name: "Evaluate Speech", exact: true })
    .click();
  await page.getByLabel("Run mode").selectOption("Live");
}
test("five destinations, script hints and keyboard mode selection", async ({
  page,
}) => {
  await openStudio(page);
  await expect(page.locator("nav button:not(.brand)")).toHaveText([
    "Evaluate Speech",
    "Stress Lab",
    "Results",
    "History",
    "Settings",
  ]);
  await expect(page.getByText("Research tools")).not.toBeVisible();
  await expect(page.locator(".modeOptions button")).toHaveCount(4);
  await expect(page.locator(".modeOptions button").first()).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  const ref = page.locator("textarea");
  await ref.fill("Mala udya office la jayche aahe.");
  await expect(page.locator(".guide")).toContainText("inflate strict WER");
  for (const [name, hint] of [
    ["Translit", "Latin letters"],
    ["Codemix", "English words"],
    ["Translate", "English reference"],
    ["Transcribe", "Devanagari"],
  ]) {
    const button = page
      .locator(".modeOptions button")
      .filter({ hasText: name });
    await button.focus();
    await page.keyboard.press("Space");
    await expect(button).toHaveAttribute("aria-pressed", "true");
    await expect(page.locator(".guide")).toContainText(hint);
    await expect(ref).toHaveValue("Mala udya office la jayche aahe.");
    if (name === "Translit")
      await expect(page.locator(".guide .caution")).toHaveCount(0);
  }
  await ref.fill("मला office ला जायचे आहे.");
  await expect(page.locator(".guide .caution")).toContainText("codemix");
  await page.getByText("Advanced transcription", { exact: true }).click();
  await page
    .getByLabel("Output mode including Verbatim")
    .selectOption("verbatim");
  await expect(page.getByText(/Verbatim selected/)).toBeVisible();
  await page.getByRole("button", { name: "Stress Lab" }).click();
  await expect(page.getByText(/Verbatim selected/)).toBeVisible();
  await page.getByText("Advanced conditions").click();
  await expect(page.getByLabel("Random seed")).toHaveValue("42");
});
test("settings govern the session without enabling sharing", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Settings", exact: true }).click();
  await page.getByLabel("Default language").selectOption("mr-IN");
  await page.getByLabel("Default output mode").selectOption("codemix");
  await page.getByLabel("Sarvam model").selectOption("saaras:v3");
  await expect(page.getByLabel("Save transcript")).not.toBeChecked();
  await page.getByLabel("Save transcript").check();
  await page.getByLabel("Offer Sarvam").uncheck();
  await page.getByRole("button", { name: "Evaluate Speech" }).click();
  await page.getByLabel("Run mode").selectOption("Live");
  await expect(page.getByLabel("Input language")).toHaveValue("mr-IN");
  await expect(page.locator(".runCard")).toContainText("Save text");
  await expect(page.locator(".runCard")).toContainText("saaras:v3");
  await expect(page.locator(".modeOptions [aria-pressed=true]")).toContainText(
    "Codemix",
  );
  await page.locator(".brand").click();
  await page.getByText("Explore Demo").click();
  await page.getByText("Experimental assisted review").click();
  await expect(page.getByText("Review locally")).toBeVisible();
  await expect(page.getByLabel(/Share with/)).toHaveCount(0);
});
test("warnings follow quality boundaries and raw diagnostics stay collapsed", async ({
  page,
}) => {
  await openStudio(page);
  let poor = false;
  await page.route("**/api/inspect", (route) =>
    route.fulfill({
      json: poor
        ? { seconds: 0.4, peak: 1, rms: 0.009, silence: 0.81, clip: 0.006 }
        : { seconds: 0.5, peak: 1, rms: 0.01, silence: 0.8, clip: 0.005 },
    }),
  );
  const file = page.locator("input[type=file]").first();
  await file.setInputFiles(sample);
  await expect(page.getByText("Trim recording")).toBeVisible();
  await expect(page.getByLabel("From (s)")).not.toBeVisible();
  await expect(page.getByText("Waveform zoom")).toHaveCount(0);
  await expect(page.locator(".caution")).toHaveCount(0);
  await expect(page.locator(".workspace")).not.toHaveText(/undefined/);
  poor = true;
  await file.setInputFiles(sample);
  for (const text of [
    "too short",
    "Excessive silence",
    "volume is too low",
    "clipping detected",
  ])
    await expect(page.locator(".caution")).toContainText(text);
  await expect(page.locator(".workspace audio")).toHaveCount(1);
  await page.getByText("Audio details").click();
  await expect(page.getByText(/RMS 0.009/)).toBeVisible();
});
for (const translation of [true, false])
  test(
    translation
      ? "translation has no transcription scores"
      : "blank reference preserves output and timing",
    async ({ page }) => {
      const demo = await (await page.request.get("/api/demo")).json();
      await page.route("**/api/config", async (route) =>
        route.fulfill({
          json: { ...(await (await route.fetch()).json()), configured: true },
        }),
      );
      const text = translation ? "I am going home." : "मैं घर जा रहा हूँ।";
      const j = {
        ...demo,
        id: "mock-run",
        config: {
          ...demo.config,
          source: "Live",
          mode: translation ? "translate" : "transcribe",
          reference: translation ? "मुझे घर जाना है।" : "",
          levels: [],
        },
        rows: [
          {
            label: "Clean",
            language: "hi-IN",
            text,
            latency: 1.25,
            normalized: null,
            strict: null,
            enhanced: null,
            semanticCoverage: "unsupported",
            risks: [],
          },
        ],
        profiles: undefined,
        summary: { success: 1, failed: 0, skipped: 0, unscored: 1 },
        boundary: { first: null, last: null },
      };
      let body = "";
      await page.route("**/api/runs", (r) => {
        body = r.request().postDataBuffer()?.toString() ?? "";
        return r.fulfill({ json: { id: j.id } });
      });
      await page.route("**/api/runs/mock-run", (r) => r.fulfill({ json: j }));
      await openStudio(page);
      await page.locator("input[type=file]").first().setInputFiles(sample);
      if (translation) {
        await page
          .locator(".modeOptions button")
          .filter({ hasText: "Translate" })
          .click();
        await page.locator("textarea").fill(j.config.reference);
        await expect(page.locator(".guide .caution")).toBeVisible();
      }
      page.once("dialog", (d) => d.accept());
      await page.getByText("Run paid benchmark").click();
      await expect(page.locator(".textgrid")).toContainText(text);
      expect(body).toContain('"mode":"' + j.config.mode + '"');
      if (translation) expect(body).toContain(j.config.reference);
      await expect(page.locator(".overview .stats")).toContainText("1.25 s");
      await expect(page.locator(".overview .stats")).not.toContainText("%");
      await expect(page.locator(".chart,.measures,.coverage")).toHaveCount(0);
      await expect(page.locator(".transcript audio")).toHaveCount(1);
      await expect(page.locator(".transcript")).toContainText(
        translation
          ? "Translation quality is unscored"
          : "No reference provided",
      );
      await page.evaluate(() =>
        Object.defineProperty(navigator, "clipboard", {
          value: {
            writeText: async (v: string) => {
              (window as any).copiedText = v;
            },
          },
        }),
      );
      await page.getByText("Copy transcript").click();
      await expect(page.getByText("Copied", { exact: true })).toBeVisible();
      expect(await page.evaluate(() => (window as any).copiedText)).toEqual(
        text,
      );
    },
  );

test("Condition points support keyboard selection and single rows omit graphs", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByText("Explore Demo").click();
  const point = page.locator(".chart circle").nth(1);
  await point.focus();
  await page.keyboard.press("Enter");
  await expect(point).toHaveAttribute("aria-pressed", "true");
  await expect(page.getByLabel("Audio condition")).toHaveValue("1");
  await page.getByRole("button", { name: "CER", exact: true }).click();
  await expect(page.locator(".chart circle").nth(1)).toHaveAttribute(
    "aria-label",
    /CER/,
  );
  await page
    .getByRole("button", { name: "Evaluate Speech", exact: true })
    .click();
  await page.getByText("Run sample").click();
  await expect(
    page.getByRole("heading", { name: "Transcript comparison" }),
  ).toBeVisible();
  for (const mode of ["normalized", "strict", "enhanced"]) {
    await page.getByLabel("Evaluation metric").selectOption(mode);
    await expect(page.locator(".chart")).toHaveCount(0);
  }
});
