import { test, expect } from "@playwright/test";
test("desktop workflow", async ({ page }) => {
  await page.goto("/");
  await page.screenshot({ path: "qa-home.png" });
  await page.getByText("Explore Demo").click();
  await expect(page.getByText("Failure fingerprint")).toBeVisible();
  await page.getByRole("button", { name: "Studio" }).click();
  await expect(page.getByText("Run sample")).toBeDisabled();
  await page.evaluate(() => {
    navigator.mediaDevices.getUserMedia = async () => {
      throw Error();
    };
  });
  await page.getByText("Record", { exact: true }).click();
  await expect(page.getByRole("alert")).toBeVisible();
  await page.locator("input[type=file]").first().setInputFiles("../sample.wav");
  await page
    .locator("textarea")
    .fill(
      "Kal morning mujhe Pune se Mumbai ki ticket book karni hai budget fifteen hundred rupees hai aur return ticket cancel mat karna",
    );
  await page.getByLabel("Input language").selectOption("hi-IN");
  await page.getByText("Run sample").click();
  await expect(page.getByText("Failure fingerprint")).toBeVisible();
  await page.getByText("Stress Lab", { exact: true }).click();
  await page.getByText("Run sample").click();
  await expect(page.locator("tbody tr")).toHaveCount(4);
  await page.getByRole("button", { name: "10 dB" }).click();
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
  await page.goto("/");
  await page.getByText("Datasets", { exact: true }).click();
  await page.getByLabel("Add recordings").setInputFiles("../sample.wav");
  await page.getByText("Run dataset").click();
  await expect(page.getByText(/1 succeeded/)).toBeVisible();
  await page.getByRole("button", { name: "Studio" }).click();
  await page.locator("input[type=file]").first().setInputFiles("../sample.wav");
  await page.getByText("Trim recording").click();
  await page.getByLabel("To (s)").fill("1");
  await page.getByText("Apply trim").click();
  await expect(page.getByText("Trimmed.wav")).toBeVisible();
});
