import type { Page } from "@playwright/test";

// Exercise real batch controls and polling without ever submitting a provider request.
export async function mockDataset(page: Page) {
  await page.route("**/api/config", async (route) => {
    const cfg = await (await route.fetch()).json();
    await route.fulfill({ json: { ...cfg, configured: true } });
  });
  await page.route("**/api/runs", async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    await route.fulfill({ json: { id: "mock-live" } });
  });
  await page.route("**/api/runs/mock-live", (route) =>
    route.fulfill({
      json: {
        state: "complete",
        config: { source: "Live", model: "saaras:v4", mode: "transcribe" },
        rows: [{ language: "hi-IN" }],
        summary: { success: 1, failed: 0 },
      },
    }),
  );
  page.once("dialog", (d) => d.accept());
  await page.goto("/");
  await page.getByText("Run a Benchmark").click();
  await page.getByLabel("Run mode").selectOption("Live");
}
