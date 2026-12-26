import { sample } from "./syntheticWav";
import { mockDataset } from "./mockDataset";
import { test, expect } from "@playwright/test";
test("desktop workflow", async ({ page }) => {
  await page.goto("/");
  await page.screenshot({ path: "qa-home.png" });
  await page.getByText("Explore Demo").click();
  await expect(page.getByText("Transcript comparison")).toBeVisible();
  await page.getByRole("button", { name: "Evaluate Speech" }).click();
  await expect(page.getByText("Run sample")).toBeEnabled();
  await page.evaluate(() => {
    navigator.mediaDevices.getUserMedia = async () => {
      throw Error();
    };
  });
  await page.getByText("Record", { exact: true }).click();
  await expect(page.getByRole("alert")).toBeVisible();
  await page.locator("input[type=file]").first().setInputFiles(sample);
  await page
    .locator("textarea")
    .fill(
      "Kal morning mujhe Pune se Mumbai ki ticket book karni hai budget fifteen hundred rupees hai aur return ticket cancel mat karna",
    );
  await expect(page.getByText("Run sample")).toBeDisabled();
  await page.getByText("Remove", { exact: true }).first().click();
  await page.getByLabel("Input language").selectOption("hi-IN");
  await page.getByText("Run sample").click();
  await expect(page.getByText("Transcript comparison")).toBeVisible();
  await page.getByText("Stress Lab", { exact: true }).click();
  await page.getByText("Run sample").click();
  await expect(page.locator("tbody tr")).toHaveCount(4);
  await page.getByRole("button", { name: "10 dB", exact: true }).click();
  await expect(page.getByLabel("Audio condition")).toHaveValue("2");
  await page.getByText("Technical Metrics", { exact: true }).click();
  await expect(page.locator(".diff .replace").first()).toBeVisible();
  await expect(page.locator(".chart svg")).toBeVisible();
  const dl = page.waitForEvent("download");
  await page.getByText("CSV", { exact: true }).click();
  expect((await dl).suggestedFilename()).toContain(".csv");
  await page.getByText("History", { exact: true }).click();
  await page.getByText("Pin to compare").last().click();
  await page.getByText("Replay", { exact: true }).first().click();
  await expect(page.getByText(/configuration comparison ·/)).toBeVisible();
});
test("mobile", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page.getByText("Run a Benchmark").click();
  await expect(page.getByText("Upload audio")).toBeVisible();
  expect(
    await page.evaluate(() => document.body.scrollWidth),
  ).toBeLessThanOrEqual(390);
  await page.screenshot({ path: "qa-mobile.png" });
});
test("dataset and trim", async ({ page }) => {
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
  await page.locator("input[type=file]").first().setInputFiles(sample);
  await page.getByText("Trim recording").click();
  await page.getByLabel("To (s)").fill("1");
  await page.getByText("Apply trim").click();
  await expect(page.getByText("Trimmed.wav")).toBeVisible();
});

test("offline validation manifest and export", async ({ page }) => {
  await page.goto("/");
  await page.locator(".brand").waitFor();
  await page.evaluate(() => {
    location.hash = "research";
  });
  await page.getByRole("heading", { name: "Research tools" }).waitFor();
  await page.getByText("Text validation and synthetic speech").click();
  await page
    .getByLabel("Validation manifest")
    .setInputFiles("../docs/v8-smoke.json");
  await page.getByText("Validate text", { exact: true }).click();
  await expect(page.getByText(/1\/1 processed/)).toBeVisible();
  await page.getByText(/speech-0 ·/).click();
  await expect(
    page.getByText(/Strict WER 100.00% · Strict CER 100.00%/),
  ).toBeVisible();
  const download = page.waitForEvent("download");
  await page.getByText("Export validation JSON").click();
  expect((await download).suggestedFilename()).toBe(
    "voicebench-validation.json",
  );
});

test("study integrity, pending annotations and separate evaluator export", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page.locator(".brand").waitFor();
  await page.evaluate(() => {
    location.hash = "research";
  });
  await page.getByRole("heading", { name: "Research tools" }).waitFor();
  await page.getByText("Evaluator validation and annotations").click();
  const picker = page.getByLabel("Study manifest");
  await picker.setInputFiles({
    name: "blank.json",
    mimeType: "application/json",
    buffer: Buffer.from('{"schema":2,"cases":[]}'),
  });
  await expect(page.getByText(/Import failed. Check schema 2/)).toBeVisible();
  await expect(page.getByText("Evaluate policy", { exact: true })).toHaveCount(
    0,
  );
  await picker.setInputFiles("../docs/v9-development.json");
  await expect(page.getByText(/8 samples · 1 pending/)).toBeVisible();
  const annotation = page.waitForEvent("download");
  await page.getByText("Export annotations with transcripts").click();
  await picker.setInputFiles(await (await annotation).path());
  await expect(page.getByText(/Manifest checked/)).toBeVisible();
  await page.getByText("Evaluate policy", { exact: true }).click();
  await expect(page.getByText(/No provider requests/)).toBeVisible();
  await expect(page.getByText(/Dataset SHA-256 [a-f0-9]{64}/)).toBeVisible();
  await page.getByLabel("Group within partition").selectOption("language");
  await expect(page.getByText(/development · hi-IN/)).toBeVisible();
  await page.getByText(/dev-4 · abstain/).click();
  await expect(
    page.getByText(/Flags quantity/).filter({ visible: true }),
  ).toBeVisible();
  const download = page.waitForEvent("download");
  await page.getByText("Export study JSON").click();
  expect((await download).suggestedFilename()).toBe("voicebench-study.json");
  await expect(page.locator("body")).toBeVisible();
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(391);
});

test("nonpersonal configuration hides annotation uploads", async ({ page }) => {
  await page.route("**/api/config", async (route) => {
    const response = await route.fetch();
    const config = await response.json();
    await route.fulfill({ response, json: { ...config, localStudy: false } });
  });
  await page.goto("/");
  await page.locator(".brand").waitFor();
  await page.evaluate(() => {
    location.hash = "research";
  });
  await page.getByRole("heading", { name: "Research tools" }).waitFor();
  await expect(
    page.getByText("Annotation imports require the local VoiceBench server."),
  ).toBeVisible();
  await expect(page.getByLabel("Study manifest")).toHaveCount(0);
});
