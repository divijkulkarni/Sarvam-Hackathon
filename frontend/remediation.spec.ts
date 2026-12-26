import { test, expect } from "@playwright/test";

test("keyboard demo, local defaults and partial history notice", async ({
  page,
}) => {
  await page.goto("/");
  const demo = page.getByText("Explore Demo").first();
  await demo.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByText(/CSV and Markdown are summaries/)).toBeVisible();
  await expect(page.getByText(/Check names, medical terms/)).toBeVisible();
  await page.getByText(/Experimental assisted review/).click();
  await expect(page.getByLabel(/Share with Groq/)).not.toBeChecked();
  await expect(page.getByLabel(/Share with Sarvam/)).not.toBeChecked();
  await page.route("**/api/runs", (r) =>
    r.fulfill({ json: [], headers: { "x-history-skipped": "2" } }),
  );
  await page.getByText("History", { exact: true }).click();
  await expect(page.getByRole("alert")).toContainText("Skipped 2 unreadable");
});

test("a delayed cloud failure keeps the previous local review", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByText("Explore Demo").first().click();
  await page.getByText(/Experimental assisted review/).click();
  await page.getByLabel("Review language").selectOption("hi-IN");
  await page.getByText("Review locally").click();
  await expect(page.getByRole("heading", { name: /Exact text/ })).toBeVisible();
  await page.route("**/api/hybrid", async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 500));
    await route.abort();
  });
  await page.getByLabel(/Share with Groq/).check();
  await page.getByText("Send authorized text and review").click();
  await expect(page.getByText(/Previous review shown/)).toBeVisible();
  await expect(page.getByRole("alert")).toContainText("could not complete");
  await expect(page.getByRole("heading", { name: /Exact text/ })).toBeVisible();
});
