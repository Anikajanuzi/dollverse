import { expect, test, type Page } from "@playwright/test";

const panel = (p: Page) => p.locator(".panel");
/** The first visit asks how to play. */
const guest = async (p: Page) => { await p.goto("/"); await p.getByRole("button", { name: "Play as guest" }).click(); };
async function enter(p: Page, world: string) { await p.locator(`.poster[data-world=${world}]`).click(); }
async function make(p: Page, name: string, starter = 0) {
  await expect(p.locator(".newdoll")).toBeVisible(); await expect(p.locator(".loading")).toHaveCount(0);
  await p.locator(".casting button").nth(starter).click(); await p.getByLabel("Name").fill(name); await p.getByRole("button", { name: "Bring to life" }).click(); await expect(p.locator(".tag strong")).toHaveText(name);
}
const dock = (p: Page, name: string) => p.getByRole("navigation").getByRole("button", { name }).click();
const saved = (p: Page) => expect(p.locator(".tag small")).toHaveText("saved");
const piece = (p: Page, name: string) => panel(p).locator(".piece", { hasText: name });

test("dress, undo, save, photograph, reload and continue", async ({ page }) => {
  const errors: string[] = []; page.on("pageerror", (e) => errors.push(e.message));
  await guest(page); await enter(page, "enchanted"); await make(page, "Ada");
  await dock(page, "Wardrobe");
  await piece(page, "Moonrise").click(); await expect(piece(page, "Moonrise")).toHaveAttribute("aria-pressed", "true"); await expect(piece(page, "Rosewood")).toHaveAttribute("aria-pressed", "false");
  await page.getByRole("button", { name: "Undo" }).click(); await expect(piece(page, "Rosewood")).toHaveAttribute("aria-pressed", "true");
  await page.getByRole("button", { name: "Redo" }).click(); await expect(piece(page, "Moonrise")).toHaveAttribute("aria-pressed", "true");
  await panel(page).getByRole("button", { name: "Satin #8a1f3a" }).click(); await panel(page).getByRole("button", { name: "Galaxy" }).click();
  await panel(page).getByRole("button", { name: "Magic", exact: true }).click(); await expect(piece(page, "Fairy wings")).toBeDisabled();
  await dock(page, "Outfits"); await panel(page).getByRole("button", { name: "Save this outfit" }).click(); await page.getByLabel("Give it a name").fill("Midnight"); await page.getByRole("dialog").getByRole("button", { name: "Save outfit" }).click(); await expect(panel(page).getByText("Midnight")).toBeVisible();
  await dock(page, "Album"); await panel(page).getByRole("button", { name: "Take a photo" }).click(); await page.getByLabel("Caption").fill("First ball"); await page.getByRole("button", { name: "Keep it" }).click(); await expect(panel(page).getByText("First ball")).toBeVisible();
  await expect(page.getByRole("status").filter({ hasText: "Fairy Midnight" })).toBeVisible();
  await dock(page, "Wardrobe"); await panel(page).getByRole("button", { name: "Magic", exact: true }).click(); await expect(piece(page, "Fairy wings")).toBeEnabled(); await piece(page, "Fairy wings").click();
  await saved(page); await page.reload();
  await expect(page.getByText("Continue your story")).toBeVisible(); await enter(page, "enchanted"); await expect(page.locator(".tag strong")).toHaveText("Ada"); await expect(page.locator(".loading")).toHaveCount(0);
  await dock(page, "Wardrobe"); await expect(piece(page, "Moonrise")).toHaveAttribute("aria-pressed", "true"); await expect(panel(page).getByRole("button", { name: "Satin #8a1f3a" })).toHaveAttribute("aria-pressed", "true"); await expect(panel(page).getByRole("button", { name: "Take off Fairy wings" })).toBeVisible();
  expect(errors).toEqual([]);
});

test("each world keeps its own progress", async ({ page }) => {
  await guest(page); await enter(page, "enchanted"); await make(page, "Ada", 1); await saved(page);
  await page.getByRole("button", { name: "Choose another world" }).click(); await enter(page, "district"); await make(page, "Bee", 2);
  await dock(page, "Wardrobe"); await panel(page).getByRole("button", { name: "Bottoms" }).click(); await piece(page, "Super flares").click();
  await page.locator(".tag").click(); await page.getByRole("dialog").getByRole("button", { name: /^Ada/ }).click(); await expect(page.locator(".tag strong")).toHaveText("Ada"); // visits the other world, borrows clothes
  await saved(page); await page.getByRole("button", { name: "Choose another world" }).click(); await enter(page, "enchanted"); await expect(page.locator(".tag strong")).toHaveText("Ada"); await expect(page.locator(".loading")).toHaveCount(0);
  await dock(page, "Wardrobe"); await expect(piece(page, "Moonrise")).toHaveAttribute("aria-pressed", "true");
});

test("creator, poses and turning the doll", async ({ page }, info) => {
  await guest(page); await enter(page, "district"); await make(page, "Cleo");
  await dock(page, "Look"); await piece(page, "Space buns").click(); await expect(piece(page, "Space buns")).toHaveAttribute("aria-pressed", "true");
  await panel(page).getByRole("button", { name: "Face", exact: true }).click(); await panel(page).getByLabel("Jaw").fill("0.6"); await panel(page).getByRole("button", { name: "Skin & shape" }).click(); await panel(page).getByRole("button", { name: "Skin #54301f" }).click();
  await dock(page, "Pose"); await panel(page).getByRole("button", { name: "Joyful" }).click(); await dock(page, "Rooms"); await panel(page).getByRole("button", { name: "Golden hour" }).click(); await dock(page, "Pose"); await panel(page).getByRole("button", { name: "Runway", exact: true }).click(); await panel(page).getByRole("button", { name: "Close" }).click();
  const v = page.locator(".world"), before = await v.screenshot(), box = (await v.boundingBox())!, x = box.width / 2, y = box.height * 0.4;
  if (info.project.name === "phone") {
    const c = await page.context().newCDPSession(page), send = (type: "touchStart" | "touchMove" | "touchEnd", pts: number[][]) => c.send("Input.dispatchTouchEvent", { type, touchPoints: pts.map(([px, py], id) => ({ x: px, y: py, id })) });
    await send("touchStart", [[x, y]]); for (let i = 1; i < 8; i++) await send("touchMove", [[x - i * 18, y]]); await send("touchEnd", []);
    await send("touchStart", [[x - 30, y], [x + 30, y]]); for (let i = 1; i < 6; i++) await send("touchMove", [[x - 30 - i * 14, y], [x + 30 + i * 14, y]]); await send("touchEnd", []);
  } else { await page.mouse.move(x, y); await page.mouse.down(); await page.mouse.move(x - 150, y, { steps: 6 }); await page.mouse.up(); await page.mouse.wheel(0, -500); }
  await page.waitForTimeout(2500); expect(Buffer.compare(before, await v.screenshot())).not.toBe(0);
  await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});

test("things in the room answer when touched", async ({ page }) => {
  await guest(page); await enter(page, "enchanted"); await make(page, "Wren");
  const v = page.locator(".world"), box = (await v.boundingBox())!;
  // find the kitten beside the doll the way a player would: by pointing until the hand appears
  await expect.poll(async () => {
    for (let y = 0.62; y < 0.97; y += 0.05) for (let x = 0.52; x < 0.98; x += 0.04) {
      const hit = await page.evaluate(([px, py]) => document.elementFromPoint(px, py)?.closest(".world") != null, [box.x + box.width * x, box.y + box.height * y]);
      if (!hit) continue;
      await page.mouse.click(box.x + box.width * x, box.y + box.height * y);
      if ((await v.getAttribute("data-touched"))?.startsWith("kitten")) return true;
    }
    return false;
  }, { timeout: 90_000 }).toBe(true);
  await dock(page, "Rooms"); await panel(page).getByRole("button", { name: "Wind the music box" }).click(); await expect(v).toHaveAttribute("data-touched", /^musicbox/);
});

const room = (p: Page, id: string) => expect(p.locator(".world")).toHaveAttribute("data-room", id);

test("walking between rooms, and coming back to the one you left", async ({ page }) => {
  const errors: string[] = []; page.on("pageerror", (e) => errors.push(e.message));
  await guest(page); await enter(page, "enchanted"); await make(page, "Fern"); await room(page, "ballroom");
  await dock(page, "Rooms"); await panel(page).getByRole("button", { name: "Fairy forest" }).click(); await room(page, "forest"); await expect(page.locator(".travel[data-shut=true]")).toHaveCount(0);
  await expect(panel(page).getByRole("button", { name: "Wind the music box" })).toHaveCount(0); await panel(page).getByRole("button", { name: "Play the singing toadstools" }).click(); await expect(page.locator(".world")).toHaveAttribute("data-touched", /^toadstools/);
  // changing one's mind: the last door pressed is where the doll ends up
  await panel(page).getByRole("button", { name: "Rose garden" }).click(); await panel(page).getByRole("button", { name: "Princess tower" }).click(); await room(page, "tower"); await expect(page.locator(".travel[data-shut=true]")).toHaveCount(0);
  await panel(page).getByRole("button", { name: "Bedtime stars" }).click();
  await saved(page); await page.reload(); await enter(page, "enchanted"); await expect(page.locator(".loading")).toHaveCount(0); await room(page, "tower");
  await dock(page, "Rooms"); await expect(panel(page).getByRole("button", { name: "Bedtime stars" })).toHaveAttribute("aria-pressed", "true");
  expect(errors).toEqual([]);
});
