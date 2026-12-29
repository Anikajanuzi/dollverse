import { expect, test, type Page } from "@playwright/test";

const dock = (p: Page, name: string) => p.getByRole("navigation").getByRole("button", { name }).click();
async function start(p: Page, world: string) {
  await p.goto("/"); await p.getByRole("button", { name: "Play as guest" }).click(); await p.locator(`.poster[data-world=${world}]`).click();
  await expect(p.locator(".newdoll")).toBeVisible(); await expect(p.locator(".loading")).toHaveCount(0);
}
const create = async (p: Page) => { await p.getByRole("button", { name: "Bring to life" }).click(); await expect(p.locator(".tag strong")).toBeVisible(); };
/** Presses every button in the open drawer that is not already chosen, inside the page. Each one has to change something. */
async function pressAll(p: Page, where: string, dead: string[]) {
  const r = await p.evaluate(async (toggles) => {
    const wait = (ms: number) => new Promise((ok) => setTimeout(ok, ms)), seen = new Set<string>(), dead: string[] = [];
    const state = () => { const c = document.body.cloneNode(true) as HTMLElement; c.querySelectorAll("script, .tag small, .busy, .flash, .unlocked").forEach((e) => e.remove()); c.querySelector(".world")?.removeAttribute("data-act"); return c.innerHTML; };
    const name = (e: Element) => (e.getAttribute("aria-label") ?? e.textContent ?? "").trim();
    for (;;) {
      const next = [...document.querySelectorAll<HTMLButtonElement>(".panel .scroll button:not(:disabled)")].find((e) => !seen.has(name(e)) && !e.classList.contains("chip") && !(e.getAttribute("aria-pressed") === "true" && !(toggles && e.classList.contains("piece"))) && !/^(Twirl|Runway|Transform|Photo|Take a photo|Save this outfit)$/.test(name(e)));
      if (!next) return { n: seen.size, dead };
      const n = name(next), before = state(); seen.add(n); next.click();
      let ok = false; for (let i = 0; i < 400 && !ok; i++) { await wait(25); ok = state() !== before; } if (!ok) dead.push(n);
    }
  }, where.startsWith("wardrobe")); // pressing a worn garment takes it off; a chosen hairstyle simply stays
  dead.push(...r.dead.map((d) => `${where}: ${d}`)); return r.n;
}

for (const world of ["enchanted", "district", "glamour"]) test(`every button does something: ${world}`, async ({ page }, info) => {
  test.skip(info.project.name === "phone", "same buttons as on the desktop"); test.setTimeout(900_000);
  const dead: string[] = []; let n = 0; await page.setViewportSize({ width: 900, height: 520 });
  await page.goto("/"); await page.getByRole("button", { name: "Play as guest" }).click(); await page.getByRole("button", { name: "Settings" }).click(); await page.getByRole("button", { name: "Fastest" }).click(); await page.getByRole("dialog").getByRole("button", { name: "Close" }).click(); await page.locator(`.poster[data-world=${world}]`).click();
  await expect(page.locator(".newdoll")).toBeVisible(); await expect(page.locator(".loading")).toHaveCount(0); await create(page); await expect(page.locator(".busy")).toHaveCount(0);
  await dock(page, "Wardrobe"); const drawers = page.locator(".panel .tabs button");
  for (let i = 0; i < await drawers.count(); i++) { await drawers.nth(i).click(); n += await pressAll(page, `wardrobe ${await drawers.nth(i).innerText()}`, dead); }
  await dock(page, "Look"); for (let i = 0; i < await drawers.count(); i++) { await drawers.nth(i).click(); n += await pressAll(page, `look ${await drawers.nth(i).innerText()}`, dead); }
  await dock(page, "Pose"); n += await pressAll(page, "pose", dead);
  await dock(page, "Rooms"); const doors = page.locator(".panel .doors button");
  for (let i = 0; i < await doors.count(); i++) { // every light and every plaything, in every room
    await doors.nth(i).click(); await expect(doors.nth(i)).toHaveAttribute("aria-pressed", "true"); await expect(page.locator(".travel[data-shut=true]")).toHaveCount(0);
    for (const b of await page.locator(".panel .fabrics").first().getByRole("button").all()) { await b.click(); await expect(b).toHaveAttribute("aria-pressed", "true"); n++; }
    for (const b of await page.locator(".panel .fabrics").last().getByRole("button").all()) { const was = await page.locator(".world").getAttribute("data-touched"); await b.click(); await expect(page.locator(".world")).not.toHaveAttribute("data-touched", was ?? ""); n++; }
  }
  await dock(page, "Pose");
  for (const a of ["Runway", "Twirl", "Transform"]) { await page.locator(".panel").getByRole("button", { name: a, exact: true }).click(); await expect(page.locator(".world")).toHaveAttribute("data-act", { Twirl: "twirl", Runway: "walk", Transform: "transform" }[a]!); n++; }
  await page.locator(".panel").getByRole("button", { name: "Photo", exact: true }).click(); await page.getByRole("button", { name: "Throw away" }).click(); await expect(page.getByRole("dialog")).toHaveCount(0);
  await page.getByRole("button", { name: "Take a photo" }).first().click(); await page.getByLabel("Caption").press("Enter"); await expect(page.getByRole("dialog")).toHaveCount(0);
  await dock(page, "Album"); await expect(page.locator(".polaroid")).toHaveCount(1); await page.getByRole("button", { name: "Delete photo" }).click(); await expect(page.locator(".polaroid")).toHaveCount(0);
  await dock(page, "Outfits"); await page.getByRole("button", { name: "Save this outfit" }).click(); await page.getByLabel("Give it a name").fill("Quartz"); await page.getByLabel("Give it a name").press("Enter"); await expect(page.locator(".panel").getByText("Quartz")).toBeVisible();
  await page.getByRole("button", { name: "Delete Quartz" }).click(); await expect(page.locator(".panel").getByText("Quartz")).toHaveCount(0);
  await page.getByRole("button", { name: "Mute sound" }).click(); await page.getByRole("button", { name: "Turn sound on" }).click();
  await page.getByRole("button", { name: "Account and settings" }).click(); await page.getByRole("button", { name: "Sound and picture settings" }).click(); await page.getByRole("button", { name: "Your account" }).click(); await page.getByRole("dialog").getByRole("button", { name: "Close" }).click();
  await page.locator(".tag").click(); await page.getByRole("button", { name: "Make a new doll" }).click(); await page.getByRole("button", { name: "Not now" }).click();
  await page.locator(".tag").click(); await page.getByRole("button", { name: /^Delete / }).click(); await page.getByRole("button", { name: "Delete forever" }).click(); await expect(page.locator(".newdoll")).toBeVisible();
  console.log(`${world}: pressed ${n} drawer buttons`); expect(dead).toEqual([]); expect(n).toBeGreaterThan(100);
});

test("a doll can be made where form submission is blocked", async ({ page }) => {
  await page.route("**/embed.html", (r) => r.fulfill({ contentType: "text/html", body: `<iframe sandbox="allow-scripts allow-same-origin" src="/" style="border:0;width:100%;height:95vh"></iframe>` }));
  await page.goto("/embed.html"); const f = page.frameLocator("iframe");
  await f.getByRole("button", { name: "Play as guest" }).click(); await f.locator(".poster[data-world=enchanted]").click(); await expect(f.locator(".loading")).toHaveCount(0); await f.getByRole("button", { name: "Bring to life" }).click();
  await expect(f.locator(".tag strong")).toBeVisible(); await f.getByRole("navigation").getByRole("button", { name: "Wardrobe" }).click(); await expect(f.locator(".piece").first()).toBeVisible();
});

test("a piece that will not load is named, and can be tried again", async ({ page }) => {
  let broken = true; await page.route("**/garments/*.glb", (r) => (broken ? r.abort() : r.continue()));
  await start(page, "enchanted"); await create(page);
  await expect(page.locator(".toast")).toContainText("Could not load: Rosewood gown"); await expect(page.locator(".world")).toHaveAttribute("data-doll", "shown");
  broken = false; await page.getByRole("button", { name: "Try again" }).click(); await expect(page.locator(".toast")).toHaveCount(0); await expect(page.locator(".busy")).toHaveCount(0); await page.waitForTimeout(1500); await expect(page.locator(".toast")).toHaveCount(0);
});

test("a room that will not load leaves the doll where they are", async ({ page }) => {
  let broken = true; await page.route("**/sets/garden.glb", (r) => (broken ? r.abort() : r.continue()));
  await start(page, "enchanted"); await create(page); await dock(page, "Rooms");
  await page.locator(".panel").getByRole("button", { name: "Rose garden" }).click(); await expect(page.locator(".toast")).toBeVisible(); await expect(page.locator(".travel[data-shut=true]")).toHaveCount(0); await expect(page.locator(".world")).toHaveAttribute("data-room", "ballroom");
  broken = false; await page.getByRole("button", { name: "Try again" }).click(); await expect(page.locator(".world")).toHaveAttribute("data-room", "garden"); await expect(page.locator(".toast")).toHaveCount(0);
});

test("slow downloads and a graphics failure are announced", async ({ page }) => {
  await page.route("**/garments/*.glb", async (r) => { await new Promise((ok) => setTimeout(ok, 6000)); await r.continue(); });
  await start(page, "enchanted"); await create(page); await expect(page.locator(".busy")).toContainText("dressed"); await expect(page.locator(".busy")).toHaveCount(0);
  await page.evaluate(() => document.querySelector<HTMLCanvasElement>(".world canvas")!.getContext("webgl2")!.getExtension("WEBGL_lose_context")!.loseContext());
  await expect(page.locator(".toast")).toContainText("stopped drawing"); await page.getByRole("button", { name: "Restart in Fastest mode" }).click(); await expect(page.locator(".loading")).toHaveCount(0); await expect(page.locator(".world")).toHaveAttribute("data-doll", "shown");
});

test("a browser without 3D is told why", async ({ page }) => {
  await page.addInitScript(() => { const real = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (this: HTMLCanvasElement, kind: string, ...rest: unknown[]) { return kind.startsWith("webgl") ? null : (real as (...a: unknown[]) => unknown).call(this, kind, ...rest); } as typeof real; });
  await page.goto("/"); await page.getByRole("button", { name: "Play as guest" }).click(); await page.locator(".poster[data-world=enchanted]").click();
  await expect(page.locator(".loading")).toContainText("not letting the game use 3D"); await page.getByRole("button", { name: "Back to the worlds" }).click(); await expect(page.locator(".posters")).toBeVisible();
});

test("a world that is not built yet answers, and never lets anyone in", async ({ page }) => {
  await page.goto("/"); await page.getByRole("button", { name: "Play as guest" }).click(); await expect(page.locator(".poster")).toHaveCount(6);
  for (const w of ["monster", "ocean", "galaxy"]) { const card = page.locator(`.poster[data-world=${w}]`); await expect(card).toContainText("Not built yet"); await card.click(); await expect(card).toContainText("You can\u2019t go in yet"); await expect(page.locator(".hush")).toContainText("is not built yet"); await expect(page.locator(".posters")).toBeVisible(); }
  expect(await page.evaluate(() => document.querySelector(".select")!.scrollWidth <= innerWidth)).toBe(true);
});

test("Glamour World: walk through every room, and find it again after a reload", async ({ page }) => {
  const errors: string[] = []; page.on("pageerror", (e) => errors.push(e.message)); page.on("console", (m) => { if (m.type() === "error" && /missing thing/.test(m.text())) errors.push(m.text()); });
  await start(page, "glamour"); await create(page); await dock(page, "Rooms");
  for (const room of ["Walk-in closet", "Pool terrace", "Premiere night"]) { const b = page.locator(".panel").getByRole("button", { name: room }); await b.click(); await expect(b).toHaveAttribute("aria-pressed", "true"); await expect(page.locator(".travel")).toHaveAttribute("data-shut", "false", { timeout: 60_000 }); }
  await expect(page.locator(".tag small")).toHaveText("saved"); await page.reload(); await page.locator(".poster[data-world=glamour]").click(); await expect(page.locator(".loading")).toHaveCount(0);
  await dock(page, "Rooms"); await expect(page.locator(".panel").getByRole("button", { name: "Premiere night" })).toHaveAttribute("aria-pressed", "true"); expect(errors).toEqual([]);
});
