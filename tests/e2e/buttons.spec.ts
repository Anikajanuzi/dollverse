import { readdirSync, readFileSync } from "node:fs";
import { expect, test, type Page } from "@playwright/test";

/** The story collections hang in every world. They are pressed once, in tests of their own, instead of once per world. */
const STORIES = readdirSync("src/wardrobe/stories").filter((f) => f.endsWith(".json")).map((f) => JSON.parse(readFileSync(`src/wardrobe/stories/${f}`, "utf8")) as { name: string; items: { name: string; category: string }[] }).sort((a, b) => (a.name < b.name ? -1 : 1));
const STORY_PIECES = STORIES.flatMap((s) => s.items.map((i) => i.name));

const dock = (p: Page, name: string) => p.getByRole("navigation").getByRole("button", { name }).click();
async function start(p: Page, world: string) {
  await p.goto("/"); await p.getByRole("button", { name: "Play as guest" }).click(); await p.locator(`.poster[data-world=${world}]`).click();
  await expect(p.locator(".newdoll")).toBeVisible(); await expect(p.locator(".loading")).toHaveCount(0);
}
/** The storybooks and colour dots start open on a wide screen and closed on a phone. */
const openBooks = async (p: Page) => { if (!(await p.locator(".panel .books").count())) await p.getByRole("button", { name: "Collections and colours" }).click(); await expect(p.locator(".panel .books")).toBeVisible(); };
const create = async (p: Page) => { await p.getByRole("button", { name: "Bring to life" }).click(); await expect(p.locator(".tag strong")).toBeVisible(); };
/** Presses every button in the open drawer that is not already chosen, inside the page. Each one has to change something. */
async function pressAll(p: Page, where: string, dead: string[], skip: string[] = []) {
  const r = await p.evaluate(async ({ toggles, skip }) => {
    const wait = (ms: number) => new Promise((ok) => setTimeout(ok, ms)), seen = new Set<string>(skip.flatMap((n) => [n, `Love ${n}`])), had = seen.size, dead: string[] = [];
    const state = () => { const c = document.body.cloneNode(true) as HTMLElement; c.querySelectorAll("script, .tag small, .busy, .flash, .unlocked").forEach((e) => e.remove()); c.querySelector(".world")?.removeAttribute("data-act"); return c.innerHTML; };
    const name = (e: Element) => (e.getAttribute("aria-label") ?? e.textContent ?? "").trim();
    for (;;) {
      const next = [...document.querySelectorAll<HTMLButtonElement>(".panel .scroll button:not(:disabled)")].find((e) => !seen.has(name(e)) && !e.classList.contains("chip") && !e.classList.contains("love") && !e.closest(".books, .hues") && !(e.getAttribute("aria-pressed") === "true" && !(toggles && e.classList.contains("piece"))) && !/^(Twirl|Runway|Transform|Photo|Take a photo|Save this outfit)$/.test(name(e)));
      if (!next) return { n: seen.size - had, dead };
      const n = name(next), before = state(); seen.add(n); next.click();
      let ok = false; for (let i = 0; i < 400 && !ok; i++) { await wait(25); ok = state() !== before; } if (!ok) dead.push(n);
    }
  }, { toggles: where.startsWith("wardrobe"), skip }); // pressing a worn garment takes it off; a chosen hairstyle simply stays
  dead.push(...r.dead.map((d) => `${where}: ${d}`)); return r.n;
}

// Hearts, storybooks and colour dots have tests of their own below; each world presses its own clothes.
for (const world of ["enchanted", "district", "glamour", "monster", "galaxy"]) for (const half of ["wardrobe and look", "rooms and the rest"]) test(`every button does something: ${world}, ${half}`, async ({ page }, info) => {
  test.skip(info.project.name === "phone", "same buttons as on the desktop"); test.setTimeout(900_000);
  const dead: string[] = []; let n = 0; await page.setViewportSize({ width: 900, height: 520 });
  await page.goto("/"); await page.getByRole("button", { name: "Play as guest" }).click(); await page.getByRole("button", { name: "Settings" }).click(); await page.getByRole("button", { name: "Fastest" }).click(); await page.getByRole("dialog").getByRole("button", { name: "Close" }).click(); await page.locator(`.poster[data-world=${world}]`).click();
  await expect(page.locator(".newdoll")).toBeVisible(); await expect(page.locator(".loading")).toHaveCount(0); await create(page); await expect(page.locator(".busy")).toHaveCount(0);
  const drawers = page.locator(".panel .tabs button");
  if (half === "wardrobe and look") {
  await dock(page, "Wardrobe");
  for (let i = 1; /* the first shows every drawer at once */ i < await drawers.count(); i++) { await drawers.nth(i).click(); n += await pressAll(page, `wardrobe ${await drawers.nth(i).innerText()}`, dead, [...STORY_PIECES, "All worlds"]); }
  await dock(page, "Look"); for (let i = 0; i < await drawers.count(); i++) { await drawers.nth(i).click(); n += await pressAll(page, `look ${await drawers.nth(i).innerText()}`, dead); }
  } else {
  await dock(page, "Pose"); n += await pressAll(page, "pose", dead);
  await dock(page, "Rooms"); const doors = page.locator(".panel .doors button");
  for (let i = 0; i < await doors.count(); i++) { // every light and every plaything, in every room
    await doors.nth(i).click(); await expect(doors.nth(i)).toHaveAttribute("aria-pressed", "true"); await expect(page.locator(".travel[data-shut=true]")).toHaveCount(0);
    for (const b of await page.locator(".panel .fabrics").first().getByRole("button").all()) { await b.click(); await expect(b).toHaveAttribute("aria-pressed", "true"); n++; }
    if (await page.locator(".panel .fabrics").count() > 1) for (const b of await page.locator(".panel .fabrics").last().getByRole("button").all()) { const was = await page.locator(".world").getAttribute("data-touched"); await b.click(); await expect(page.locator(".world")).not.toHaveAttribute("data-touched", was ?? ""); n++; }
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
  }
  console.log(`${world}, ${half}: pressed ${n} drawer buttons`); expect(dead).toEqual([]); expect(n).toBeGreaterThan(half === "wardrobe and look" ? 100 : 40);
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
  for (const w of ["ocean"]) { const card = page.locator(`.poster[data-world=${w}]`); await expect(card).toContainText("Not built yet"); await card.click(); await expect(card).toContainText("You can\u2019t go in yet"); await expect(page.locator(".hush")).toContainText("is not built yet"); await expect(page.locator(".posters")).toBeVisible(); }
  expect(await page.evaluate(() => document.querySelector(".select")!.scrollWidth <= innerWidth)).toBe(true);
});

for (const [id, title, rooms] of [["glamour", "Glamour World", ["Walk-in closet", "Pool terrace", "Paris street", "Sunny beach", "Hollywood dressing room", "Premiere night"]], ["monster", "Monster Academy", ["Potions lab", "Crypt dorm", "Graveyard courtyard", "Creepy café", "Full moon ball"]], ["galaxy", "Galaxy World", ["Crystal moon garden", "Zero gravity disco", "Dream pod", "Milky Way diner", "Constellation hall"]]] as const) test(`${title}: walk through every room, and find it again after a reload`, async ({ page }) => {
  const errors: string[] = []; page.on("pageerror", (e) => errors.push(e.message)); page.on("console", (m) => { if (m.type() === "error" && /missing thing/.test(m.text())) errors.push(m.text()); });
  await start(page, id); await create(page); await dock(page, "Rooms");
  for (const room of rooms) { const b = page.locator(".panel").getByRole("button", { name: room }); await b.click(); await expect(b).toHaveAttribute("aria-pressed", "true"); await expect(page.locator(".travel")).toHaveAttribute("data-shut", "false", { timeout: 60_000 }); }
  await expect(page.locator(".tag small")).toHaveText("saved"); await page.reload(); await page.locator(`.poster[data-world=${id}]`).click(); await expect(page.locator(".loading")).toHaveCount(0);
  await dock(page, "Rooms"); await expect(page.locator(".panel").getByRole("button", { name: rooms[rooms.length - 1] })).toHaveAttribute("aria-pressed", "true"); expect(errors).toEqual([]);
});

for (let part = 0; part < 4; part++) test(`every story piece can be worn: ${part + 1} of 4`, async ({ page }, info) => {
  test.skip(info.project.name === "phone", "same buttons as on the desktop"); test.setTimeout(900_000);
  const errors: string[] = [], failed: string[] = []; page.on("pageerror", (e) => errors.push(e.message)); await page.setViewportSize({ width: 900, height: 520 });
  await page.goto("/"); await page.getByRole("button", { name: "Play as guest" }).click(); await page.getByRole("button", { name: "Settings" }).click(); await page.getByRole("button", { name: "Fastest" }).click(); await page.getByRole("dialog").getByRole("button", { name: "Close" }).click();
  await page.locator(`.poster[data-world=${["enchanted", "district", "glamour", "monster"][part]}]`).click(); await expect(page.locator(".newdoll")).toBeVisible(); await expect(page.locator(".loading")).toHaveCount(0); await create(page); await dock(page, "Wardrobe");
  await openBooks(page); const panel = page.locator(".panel");
  for (const s of STORIES.filter((_, i) => i % 4 === part)) {
    const book = panel.locator(".books").getByRole("button", { name: s.name, exact: true }); await book.click(); await expect(book).toHaveAttribute("aria-pressed", "true"); await expect(panel.locator(".piece")).toHaveCount(s.items.length);
    for (const i of s.items) { const b = panel.locator(".piece").filter({ has: page.getByText(i.name, { exact: true }) }); if ((await b.getAttribute("aria-pressed")) === "true") continue; await b.click(); await expect(b).toHaveAttribute("aria-pressed", "true"); await expect(page.locator(".busy")).toHaveCount(0); if (await page.locator(".toast").count()) failed.push(i.name); }
  }
  expect(failed).toEqual([]); expect(errors).toEqual([]);
});

test("search, hearts, colours, surprise and starting over", async ({ page }) => {
  await start(page, "enchanted"); await create(page); await dock(page, "Wardrobe"); const panel = page.locator(".panel"), pieces = panel.locator(".piece"), wearing = panel.locator(".wearing li");
  await page.getByLabel("Search the wardrobe").fill("tiara"); await expect(panel.locator(".found")).toBeVisible(); expect(await pieces.count()).toBeGreaterThan(0);
  await page.getByLabel("Search the wardrobe").fill("spaghetti monster"); await expect(panel.locator(".empty")).toBeVisible(); await panel.getByRole("button", { name: "Show everything again" }).click(); await expect(panel.locator(".empty")).toHaveCount(0);
  await page.getByRole("button", { name: "Pieces you love" }).click(); await expect(panel.locator(".empty")).toContainText("Tap the heart"); await page.getByRole("button", { name: "Pieces you love" }).click();
  await page.getByLabel("Search the wardrobe").fill("coral reef"); await panel.getByRole("button", { name: "Love Coral reef gown" }).click(); await pieces.first().click(); await expect(pieces.first()).toHaveAttribute("aria-pressed", "true"); await panel.getByRole("button", { name: "Show everything again" }).click();
  await page.getByRole("button", { name: "Pieces you love" }).click(); await expect(pieces).toHaveCount(1); await page.getByRole("button", { name: "Worn lately" }).click(); await expect(pieces.filter({ hasText: "Coral reef gown" })).toHaveCount(1); await page.getByRole("button", { name: "Worn lately" }).click();
  await openBooks(page); const total = await panel.locator(".collection").count(); await panel.getByRole("button", { name: "Only green" }).click(); await expect(panel.locator(".found")).toBeVisible(); expect(total).toBeGreaterThan(0); await panel.getByRole("button", { name: "Show everything again" }).click();
  await page.getByRole("button", { name: "Surprise outfit" }).click(); await expect.poll(() => wearing.count()).toBeGreaterThan(1); await page.getByRole("button", { name: "Start over" }).click(); await expect(wearing).toHaveCount(0); await page.getByRole("button", { name: "Undo" }).click(); await expect.poll(() => wearing.count()).toBeGreaterThan(1);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});

test("a pet is chosen, named, dressed, saved with the outfit and still there after a reload", async ({ page }) => {
  const errors: string[] = []; page.on("pageerror", (e) => errors.push(e.message)); await start(page, "glamour"); await create(page); await dock(page, "Pets"); const panel = page.locator(".panel"), world = page.locator(".world");
  await expect(panel.locator(".rail .piece")).toHaveCount(25); await panel.getByRole("button", { name: "Ponies", exact: true }).click(); await panel.getByRole("button", { name: "Unicorn" }).click(); await expect(world).toHaveAttribute("data-pet", /unicorn/);
  await panel.getByLabel(/is called/).fill("Comet"); await panel.getByRole("button", { name: "Tiny crown", exact: true }).click(); await panel.getByRole("button", { name: "Cuddle" }).click();
  await dock(page, "Outfits"); await panel.getByRole("button", { name: "Save this outfit" }).click(); await page.getByLabel("Give it a name").fill("Parade"); await page.getByLabel("Give it a name").press("Enter"); await expect(panel.getByText("Parade")).toBeVisible();
  await dock(page, "Pets"); await panel.getByRole("button", { name: "Send home" }).click(); await expect(panel.locator(".petcard")).toHaveCount(0); await dock(page, "Outfits"); await panel.getByText("Parade").click(); await expect(world).toHaveAttribute("data-pet", /unicorn/);
  await expect(page.locator(".tag small")).toHaveText("saved"); await page.reload(); await page.locator(".poster[data-world=glamour]").click(); await expect(page.locator(".loading")).toHaveCount(0); await expect(world).toHaveAttribute("data-pet", /unicorn/);
  await dock(page, "Pets"); await expect(panel.getByLabel(/is called/)).toHaveValue("Comet"); await expect(panel.getByRole("button", { name: "Tiny crown", exact: true })).toHaveAttribute("aria-pressed", "true"); expect(errors).toEqual([]);
});
