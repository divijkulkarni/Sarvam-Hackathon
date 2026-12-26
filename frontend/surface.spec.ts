import { test, expect } from "@playwright/test";
for (const old of [false, true])
  test(
    "Reference coverage " +
      (old ? "without old character counts" : "and extra words"),
    async ({ page }) => {
      await page.route("**/api/demo", async (route) => {
        const j = await (await route.fetch()).json();
        for (const row of j.rows) {
          if (old) delete row.matches;
          else {
            row.normalized = {
              ...row.normalized,
              correct: 2,
              words: 2,
              insert: 3,
              wer: 1.5,
            };
            row.matches.normalized = {
              matchedWords: 2,
              referenceWords: 2,
              matchedCharacters: 3,
              referenceCharacters: 4,
              characterRate: 0.75,
              wordRate: 1,
              insertions: 3,
            };
          }
        }
        await route.fulfill({ json: j });
      });
      await page.goto("/");
      await page.getByText("Explore Demo", { exact: true }).first().click();
      const s = page.getByRole("region", { name: "Performance summary" });
      await expect(s).toContainText("Word Match Rate");
      await expect(s).toContainText(old ? "Alignment unavailable" : "75.0%");
      if (!old) {
        await expect(s).toContainText("100.0%");
        await expect(s).toContainText("Extra output words · 3");
      }
      const advanced = page.getByText("Technical Metrics", {
        exact: true,
      });
      await advanced.focus();
      await page.keyboard.press("Enter");
      await expect(advanced.locator("..")).toHaveAttribute("open", "");
      await page.setViewportSize({ width: 375, height: 780 });
      await expect(s).toBeVisible();
      expect(
        await s.evaluate((el) => el.scrollWidth <= el.clientWidth + 1),
      ).toBeTruthy();
    },
  );

test("Precision warning survives review and stays absent on older rows", async ({
  page,
}) => {
  for (const flag of [true, undefined]) {
    await page.route("**/api/demo", async (route) => {
      const j = await (await route.fetch()).json();
      for (const row of j.rows)
        row.contextReview = {
          precisionChanged: flag,
          referenceWords: 1,
          counts: {
            literal: 0,
            deterministic: 1,
            proposed: 0,
            unresolved: 0,
            different: 0,
            deleted: 0,
          },
          insertions: 0,
          units: 1,
          errors: 0,
          wer: 0,
        };
      await route.fulfill({ json: j });
    });
    await page.goto("/");
    await page.getByText("Explore Demo", { exact: true }).first().click();
    const review = page.locator(".coverage");
    await expect(review).toBeVisible();
    await expect(
      review.getByText(/Reported decimal precision differs/),
    ).toHaveCount(flag ? 1 : 0);
    await page.unroute("**/api/demo");
  }
});
