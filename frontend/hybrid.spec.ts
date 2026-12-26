import { test, expect } from "@playwright/test";
test("assisted review only sends explicitly selected text", async ({
  page,
}) => {
  const requests: any[] = [];
  await page.route("**/api/hybrid", async (route) => {
    const req = route.request();
    requests.push([req.postDataJSON(), req.headers()["x-confirm-text"]]);
    await route.fulfill({
      json: {
        assisted: {
          status: "unresolved",
          reviewRequired: true,
          support: [],
          agreement: [],
          conflicts: [],
          unavailable: [],
          reasons: [],
        },
        protected: { flags: [] },
      },
    });
  });
  await page.goto("/");
  await page.getByText("Explore Demo").click();
  await page.getByText(/Experimental assisted review/).click();
  await page.getByLabel("Review language").selectOption("hi-IN");
  expect(requests).toHaveLength(0);
  await page.getByText("Review locally").click();
  await expect(page.getByText(/Human review required/)).toBeVisible();
  expect(requests[0][0]).toMatchObject({ sarvam: false, groq: false });
  expect(requests[0][1]).toBeUndefined();
  await page.getByLabel(/Share with Groq/).check();
  await page.getByText("Send authorized text and review").click();
  await expect(page.getByText("Review locally")).toBeVisible();
  expect(requests[1][0]).toMatchObject({ sarvam: false, groq: true });
  expect(requests[1][1]).toBe("share");
});

test("cancel a pending assisted review", async ({ page }) => {
  await page.route("**/api/hybrid", async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 1200));
    await route.abort().catch(() => {});
  });
  await page.goto("/");
  await page.getByText("Explore Demo").click();
  await page.getByText(/Experimental assisted review/).click();
  await page.getByLabel("Review language").selectOption("mr-IN");
  await page.getByText("Review locally").click();
  await page.getByText("Cancel review").click();
  await expect(
    page.getByRole("alert").filter({ hasText: "Cancelled" }),
  ).toBeVisible();
});
