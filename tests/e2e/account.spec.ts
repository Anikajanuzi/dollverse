import { expect, test, type Page } from "@playwright/test";
test.skip(!process.env.BACKEND, "needs the local services: tests/backend/up.sh");

const openAccount = async (p: Page) => p.getByRole("button", { name: /Sign in|Your account/ }).first().click();
async function sign(p: Page, email: string, pass: string, fresh: boolean) {
  await openAccount(p); const d = p.getByRole("dialog"); if (fresh) await d.getByRole("button", { name: "I am new here" }).click();
  await d.getByLabel("Email").fill(email); await d.getByLabel("Password").fill(pass); await d.locator("button.gloss").first().click();
}
test("a guest's dolls move into the account and follow it to another device", async ({ browser, page }, info) => {
  test.skip(info.project.name !== "desktop"); const email = `t${Date.now()}@example.com`;
  await page.goto("/"); await page.getByRole("button", { name: "Play as guest" }).click(); await page.locator(".poster[data-world=enchanted]").click(); await expect(page.locator(".loading")).toHaveCount(0); await page.getByLabel("Name").fill("Juniper"); await page.getByRole("button", { name: "Bring to life" }).click(); await expect(page.locator(".tag small")).toHaveText("saved");
  await page.getByRole("button", { name: "Choose another world" }).click(); await sign(page, email, "sparkle-shoes-9", true); await expect(page.getByText(`Signed in as ${email}`)).toBeVisible(); await expect(page.locator(".poster[data-world=enchanted]")).toContainText("1 doll"); await page.waitForTimeout(2500);
  const second = await (await browser.newContext()).newPage(); await second.goto("/"); await second.getByRole("button", { name: "Play as guest" }).click(); await expect(second.locator(".poster[data-world=enchanted]")).toContainText("Step inside");
  await sign(second, email, "wrong-password", false); await expect(second.getByRole("alert")).toBeVisible();
  await second.getByLabel("Password").fill("sparkle-shoes-9"); await second.getByRole("dialog").locator("button.gloss").first().click(); await expect(second.locator(".poster[data-world=enchanted]")).toContainText("1 doll");
  await second.getByRole("button", { name: "Sign out" }).click(); await expect(second.locator(".poster[data-world=enchanted]")).toContainText("Step inside"); // nothing left behind for the next person
});
