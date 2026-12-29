"""Pets and toys for Galaxy World's six rooms, built like the ones in props.py.
  python3 pipeline/galaxy_props.py [deck moon disco pod diner observatory]"""
import sys

import numpy as np

import props
from monster_props import face, hollow, pill, plate, turn
from props import limb, part, pet_eyes, put, ringy, soft, solid, tb, tint
from sets import heart2d, lathe, star2d
from shapes import sphere
from spooky import moon2d

PEARL, ICE, LILAC, CORAL, LEMON, AQUA, PINK, BLUE, INK, SIL, GOLD = "#f6f2ff", "#bfe6ff", "#cbb8ff", "#ff8fa0", "#ffe98a", "#7df0e8", "#ff9ae0", "#8fb8ff", "#1c1440", "#dfe4f6", "#f2c870"
CANDY = (CORAL, AQUA, LEMON, LILAC, PINK, BLUE); PI2 = 2 * np.pi
star = lambda r, k=.42, n=5: star2d(r, k, n)[::2, :2]
heart = lambda r: heart2d(r)[::2, :2]
hoop = lambda r, n=36, z=0.0, cy=0.0: np.c_[np.cos(np.linspace(0, PI2, n, endpoint=False)) * r, cy + np.sin(np.linspace(0, PI2, n, endpoint=False)) * r, np.full(n, z)]


def tilted(r, dip=.3, n=44, at=(0, 0, 0)):
    a = np.linspace(0, PI2, n, endpoint=False); return np.stack([np.sin(a) * r, np.sin(a) * r * np.sin(dip) * .6 + np.cos(a) * r * -np.sin(dip) * .5, np.cos(a) * r], 1) + np.array(at, float)


def little_rocket(y, s, body=PEARL, fin=CORAL, x=0.0, z=0.0):
    u = np.linspace(0, 1, 20); prof = np.c_[.085 * np.sin(np.pi * np.clip(.16 + .84 * u, 0, 1)) ** .8 * s, (.07 + .42 * u) * s]; hollow(np.r_[[[0, .07 * s]], prof], body, "shiny", (x, y, z), 28); k = u > .72; hollow(prof[k] * [1.03, 1], fin, "shiny", (x, y, z), 28)
    for j in range(3):
        a = j * PI2 / 3 + .4; o = np.array([[.055, .20], [.135, .07], [.145, 0], [.11, .01], [.05, .09]]) * s; from_, t = __import__("spooky").cut(o, .014 * s); p = np.stack([from_[:, 0] * np.sin(a) - from_[:, 2] * np.cos(a), from_[:, 1], from_[:, 0] * np.cos(a) + from_[:, 2] * np.sin(a)], 1); put((p, t), fin, "shiny", (x, y, z))
    put(tb(hoop(.030 * s, 24, .084 * s, .33 * s) + [x, y, z], .007 * s, 7, True), GOLD, "gold"); put(sphere((x, y + .33 * s, z + .078 * s), .029 * s, 14, 9, (1, 1, .4)), AQUA, "glow")


def robo_head(h, r, col, screen="#2a2468", eye=AQUA):
    """A rounded television head with a glowing face."""
    put(pill(h, (r * 1.15, r * .92, r * .85), .5), col); put(pill(h + [0, 0, r * .62], (r * .92, r * .66, r * .30), .45), screen)


# ---------------------------------------------------------------- deck
def beep():
    T = "beep"; part(T); put(pill((0, .20, -.02), (.105, .080, .135), .6), PEARL); put(pill((0, .20, .10), (.060, .045, .030), .5), CORAL); plate(heart(.026), .012, "#ffffff", "glow", (0, .20, .134))
    for s in (1, -1):
        for z in (.065, -.10): put(limb((s * .070, .16, z), (s * .078, .055, z), .022, .020), LILAC); put(pill((s * .078, .028, z + .012), (.036, .028, .046), .5), CORAL)
        put(sphere((s * .106, .205, -.02), .030, 14, 9, (.4, 1, 1)), AQUA, "glow")
    part(T, "tail", (0, .24, -.14)); put(tb([[0, .24, -.145], [0, .30, -.19], [0, .36, -.195]], .008, 7), SIL, "mirror"); put(sphere((0, .375, -.195), .024, 12, 8), LEMON, "glow")
    part(T, "head", (0, .28, .06)); h = np.array([0, .375, .085]); put(limb((0, .26, .06), (0, .31, .07), .030, .030), SIL, "mirror"); robo_head(h, .098, PEARL); a = np.linspace(.25, np.pi - .25, 9); put(tb(np.stack([-.020 * np.cos(a), h[1] - .030 - .014 * np.sin(a), 0 * a + h[2] + .092], 1), .0036, 6), AQUA, "glow"); [put(sphere(h + [s * .062, -.026, .080], .012, 9, 6, (1.3, .7, .4)), PINK, "glow") for s in (1, -1)]
    pet_eyes(T, .036, h[1] + .008, h[2] + .092, .0205, AQUA)
    for s, nm in ((1, "earL"), (-1, "earR")):
        r0 = h + [s * .080, .070, 0]; part(T, nm, tuple(r0)); put(limb(r0, r0 + [s * .040, .075, -.005], .012, .010), SIL, "mirror"); put(sphere(r0 + [s * .048, .092, -.005], .034, 16, 10, (.7, 1.25, .6)), CORAL)


def launcher():
    T = "launcher"; part(T); hollow([(0, 0), (.25, 0), (.25, .03), (.20, .07), (.17, .13), (0, .13)], LILAC); put(ringy(.235, .035, .012), GOLD, "gold"); [put(sphere((np.sin(a) * .212, .062, np.cos(a) * .212), .016, 10, 7), CANDY[k % 3], "glow") for k, a in enumerate(np.arange(12) * PI2 / 12)]; put(ringy(.12, .135, .014), AQUA, "glow")
    for x, dz in ((.19, .03), (.19, -.05)): put(limb((x, .10, dz - .06), (x, .92, dz - .06), .011, .011), SIL, "gold")
    for y in np.arange(.18, .90, .10): put(limb((.19, y, -.03), (.19, y + .05, -.11), .007, .007), SIL, "gold")
    put(pill((.19, .94, -.07), (.045, .020, .065), .3), CORAL); put(sphere((.19, .985, -.07), .024, 12, 8), LEMON, "glow"); [put(limb((.19, y, -.06), (.085, y, -.01), .009, .007), SIL, "gold") for y in (.36, .58)]
    part(T, "rocket", (0, .14, 0)); little_rocket(.11, 1.45)
    part(T, "fire", (0, .20, 0)); put(lathe([(0, .22), (.040, .20), (.052, .13), (.026, .04), (0, -.04)], 20), LEMON, "glow"); put(lathe([(0, .20), (.066, .17), (.050, .09), (0, .03)], 20), CORAL, "glow")
    for k in range(6): a = k * PI2 / 6; part(T, f"puff{k}", (0, .15, 0)); put(sphere((0, .15, 0), .055, 16, 11), ("#ffffff", "#ffe0f0", "#e0e8ff")[k % 3], "soft")


def holomap():
    T, y = "holomap", .62; part(T); hollow([(0, 0), (.17, 0), (.16, .025), (.05, .06), (.036, .14), (.040, .46), (.15, y - .04), (.17, y), (0, y - .01)], PEARL); put(ringy(.166, y, .012), GOLD, "gold"); put(ringy(.10, y + .002, .010), AQUA, "glow"); put(ringy(.045, .30, .008), CORAL, "glow"); [put(sphere((np.sin(a) * .135, y + .004, np.cos(a) * .135), .013, 9, 6), CANDY[k % 6], "glow") for k, a in enumerate(np.linspace(-1.1, 1.1, 6))]
    put(lathe([(.09, y), (.19, y + .36)], 34), AQUA, "glass"); c = (0, y + .27, 0)
    part(T, "sign0", c); put(sphere(c, .085, 24, 16), PINK, "glow"); [put(tb(tilted(r, .35, at=c), .009, 6, True), q, "glow") for r, q in ((.125, LEMON), (.150, LILAC))]
    part(T, "sign1", c); put(sphere(c, .045, 18, 12), LEMON, "glow"); [(put(tb(tilted(r, .2, at=c), .0035, 5, True), AQUA, "glow"), put(sphere(np.array(c) + [np.sin(b) * r, np.sin(b) * r * .12, np.cos(b) * r], s, 12, 8), q, "glow")) for r, b, s, q in ((.080, .5, .014, CORAL), (.120, 2.5, .020, AQUA), (.160, 4.4, .016, PINK))]
    part(T, "sign2", c); g = np.random.default_rng(4); [put(sphere(np.array(c) + [np.cos(a) * u * .16, np.sin(a) * u * .10, np.sin(a) * u * .09], .005 + .008 * (1 - u), 7, 5), CANDY[k % 6], "glow") for k in range(70) for u in [g.uniform(.04, 1)] for a in [(k % 2) * np.pi + u * 5 + g.normal(0, .14)]]


def drifter():
    """A little astronaut on a tether."""
    T = "drifter"; part(T); put(tb(np.stack([.05 * np.sin(np.linspace(0, 7, 40)) * np.linspace(1, 0, 40), np.linspace(.06, 2.2, 40), np.full(40, -.08)], 1), .006, 6), LEMON); part(T, "body", (0, 0, 0)); p, t = soft([pill((0, -.02, 0), (.072, .080, .055), .6), sphere((0, .10, 0), .080, 18, 13)], .007, 5); put((p, t), PEARL); put(ringy(.066, .042, .013), CORAL); put(pill((0, -.01, .055), (.034, .024, .012), .4), LILAC); [put(sphere((-.018 + .018 * k, -.01, .068), .0065, 8, 6), CANDY[k], "glow") for k in range(3)]; put(pill((0, 0, -.070), (.058, .070, .026), .5), LILAC); put(sphere((0, .105, .034), .062, 22, 14, (1.02, .92, .80)), "#ffe0cc"); face((0, .100, .030), .056, 1.15, INK, True, PINK); put(sphere((0, .105, .030), .072, 22, 15), "#d0ecff", "glass"); plate(star(.022), .012, LEMON, "glow", (0, .188, .030))
    for s, a, l in ((1, "armL", "legL"), (-1, "armR", "legR")):
        part(T, a, (s * .066, .025, 0)); put(limb((s * .064, .022, 0), (s * .128, .010, .020), .027, .025), PEARL); put(sphere((s * .140, .010, .024), .028, 12, 8), CORAL); part(T, l, (s * .034, -.085, 0)); put(limb((s * .034, -.080, 0), (s * .044, -.140, .008), .030, .028), PEARL); put(pill((s * .046, -.165, .018), (.030, .022, .040), .5), CORAL)


# ---------------------------------------------------------------- moon garden
def mooncalf():
    T, S = "mooncalf", "#a8f0d0"; part(T); p, t = soft([sphere((0, .150, -.03), .100, 20, 14, (1, .88, 1.22)), sphere((0, .19, .06), .062, 14, 10)] + [limb((s * .055, .12, z), (s * .060, .030, z + .005), .032, .030) for s in (1, -1) for z in (.045, -.100)], .007, 5); put((p, t), tint(p, S, ((0, .12, .08), (.06, .06, .06), "#e8fff4"), ((.06, .22, -.06), .035, PINK), ((-.05, .235, -.02), .026, PINK), ((.0, .235, -.11), .030, PINK), ((-.085, .16, -.09), .028, PINK)), "soft"); [put(pill((s * .060, .012, z + .012), (.030, .013, .034), .5), LILAC) for s in (1, -1) for z in (.045, -.100)]
    part(T, "tail", (0, .19, -.14)); put(tb([[0, .19, -.14], [0, .245, -.19], [.03, .29, -.18]], np.array([.018, .013, .010]), 9), S, "soft"); plate(star(.036), .020, LEMON, "glow", (.03, .305, -.18))
    part(T, "head", (0, .22, .07)); h = np.array([0, .305, .100]); p, t = soft([sphere(h, .092, 22, 15, (1.10, .92, .95)), sphere(h + [0, -.030, .060], .042, 14, 10, (1.35, .85, 1))], .006, 5); put((p, t), tint(p, S, (h + [0, -.03, .09], (.062, .038, .05), "#ffd8ec")), "soft"); [put(sphere(h + [s * .018, -.026, .104], .006, 8, 6), INK) for s in (1, -1)]; a = np.linspace(.3, np.pi - .3, 9); put(tb(np.stack([-.018 * np.cos(a), h[1] - .046 - .010 * np.sin(a), 0 * a + h[2] + .096], 1), .003, 6), INK)
    pet_eyes(T, .046, h[1] + .018, h[2] + .070, .0245, PINK)
    for s in (1, -1): put(sphere(h + [s * .108, .018, -.01], .032, 12, 8, (1.3, .55, .5)), S, "soft")
    for s, nm in ((1, "earL"), (-1, "earR")): r0 = h + [s * .040, .078, 0]; part(T, nm, tuple(r0)); put(tb([r0, r0 + [s * .018, .060, .005], r0 + [s * .044, .102, .012]], np.array([.010, .008, .007]), 8), S, "soft"); put(sphere(r0 + [s * .048, .115, .014], .021, 12, 8), LEMON, "glow")


def geode():
    T, r = "geode", .17; part(T); put(sphere((0, .012, 0), .16, 22, 9, (1.2, .14, .9)), "#a89ad8", "soft"); g = np.random.default_rng(8)
    part(T, "core", (0, .16, 0)); put(sphere((0, .16, 0), .070, 16, 11), PINK, "glow"); face((0, .16, .0), .074, 1.1, INK)
    for s, nm in ((1, "right"), (-1, "left")):
        part(T, nm, (s * .02, .02, -.02)); a, b = np.meshgrid(np.linspace(-np.pi / 2, np.pi / 2, 18), np.linspace(-np.pi / 2, np.pi / 2, 14), indexing="ij"); d = np.stack([s * np.cos(a) * np.cos(b), np.sin(b), np.sin(a) * np.cos(b)], -1).reshape(-1, 3); n = 1 + .06 * np.sin(d[:, 1] * 7 + s) * np.cos(d[:, 2] * 6); from shapes import grid_tris
        t = grid_tris(18, 14); q0 = d * r * n[:, None] * [1, .95, .95]; e = q0[t]; t = t if (np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]) * e.mean(1)).sum() > 0 else t[:, ::-1]; put((q0 + [0, .16, 0], t), "#8f80d0", "soft"); put((q0 * .90 + [0, .16, 0], t[:, ::-1]), "#ff9ad8", "shiny"); put(tb(np.stack([0 * np.arange(34.) + s * .002, .16 + np.sin(np.linspace(0, PI2, 34, endpoint=False)) * r * .90, np.cos(np.linspace(0, PI2, 34, endpoint=False)) * r * .90], 1), .013, 7, True), LILAC)
        for _ in range(15): b_, a_ = g.uniform(-1.1, 1.1), g.uniform(-1.1, 1.1); q = np.array([s * np.cos(a_) * np.cos(b_), np.sin(b_), np.sin(a_) * np.cos(b_)]); put(limb(q * r * .88 + [0, .16, 0], q * r * .55 + [0, .16, 0], .016, .001), CANDY[g.integers(6)], "glow" if g.uniform() > .6 else "shiny")


def rover():
    T = "rover"; part(T); [put(limb((s * .06, .10, z), (s * .155, .085, z), .012, .012), SIL, "gold") for s in (1, -1) for z in (.14, 0, -.14)]
    part(T, "body", (0, .15, 0)); put(pill((0, .165, 0), (.115, .045, .195), .5), PEARL); put(pill((0, .215, -.055), (.095, .024, .115), .4), BLUE); [put(pill((x, .242, -.055), (.003, .003, .11), .3), SIL) for x in (-.045, 0, .045)]; put(pill((0, .155, .196), (.075, .022, .012), .5), CORAL); [put(sphere((s * .055, .19, .190), .020, 12, 8), LEMON, "glow") for s in (1, -1)]
    put(limb((.055, .21, .08), (.055, .40, .08), .010, .009), SIL, "gold"); put(pill((.055, .425, .09), (.048, .034, .036), .5), PEARL); [put(sphere((.055 + s * .021, .428, .124), .017, 12, 8), INK) for s in (1, -1)]; [put(sphere((.055 + s * .021 - .005, .434, .139), .005, 7, 5), "#ffffff", "glow") for s in (1, -1)]
    part(T, "dish", (-.05, .24, -.05)); put(limb((-.05, .22, -.05), (-.05, .33, -.05), .009, .009), SIL, "gold"); p, t = turn(lathe([(0, 0), (.055, .012), (.095, .045), (.090, .048), (.050, .018), (0, .008)], 30)); put((p + [-.05, .365, -.05], t), CORAL); put(limb((-.05, .365, -.04), (-.05, .365, .025), .004, .004), SIL, "gold"); put(sphere((-.05, .365, .028), .013, 9, 7), AQUA, "glow")
    for i, (s, z) in enumerate((s, z) for s in (1, -1) for z in (.14, 0, -.14)): part(T, f"wheel{i}", (s * .165, .075, z)); a = np.linspace(0, PI2, 24, endpoint=False); put(tb(np.stack([0 * a + s * .165, .075 + .050 * np.sin(a), z + .050 * np.cos(a)], 1), .025, 9, True), LILAC); [put(limb((s * .165, .075, z), (s * .165, .075 + .045 * np.sin(b), z + .045 * np.cos(b)), .006, .006), SIL, "gold") for b in np.arange(5) * PI2 / 5]; put(sphere((s * .180, .075, z), .016, 10, 7), CORAL)


def singers():
    """Three star flowers with faces that sing in harmony."""
    T = "singers"; part(T); hollow([(0, 0), (.20, 0), (.24, .05), (.225, .11), (0, .12)], LILAC, "soft"); [put(sphere((np.sin(a) * .20, .10, np.cos(a) * .20), .035, 12, 8, (1, .7, 1)), ("#a89ad8", "#cabcf0")[k % 2], "soft") for k, a in enumerate(np.arange(12) * PI2 / 12)]
    for k, (x, z, h, c) in enumerate(((-.13, .03, .56, CORAL), (.0, -.05, .80, LEMON), (.13, .04, .46, AQUA))):
        part(T, f"stem{k}", (x, .10, z)); put(tb([[x, .08, z], [x * 1.2, .10 + h * .5, z], [x * 1.3, h, z]], np.array([.019, .015, .013]), 9), "#5cd0b0"); [put(sphere((x * 1.2 + s * .05, .12 + h * .38 + .05 * s, z), .055, 12, 7, (1, .22, .55)), "#7ff0cc") for s in (1, -1)]
        c0 = np.array([x * 1.3, h + .03, z + .03])
        for j in range(8): a = j * PI2 / 8; put(sphere(c0 + [np.sin(a) * .088, np.cos(a) * .088, -.012], .042, 12, 8, (1 if abs(np.cos(a)) > .4 else 1.2, 1, .35)), c if j % 2 else PEARL, "soft")
        put(sphere(c0, .070, 20, 14, (1, 1, .6)), PEARL); e = [0, 0, .042]
        for s in (1, -1): put(sphere(c0 + e + [s * .024, .012, 0], .0115, 10, 7, (1, 1.3, .5)), INK); put(sphere(c0 + e + [s * .042, -.010, -.004], .010, 9, 6, (1.2, .8, .4)), PINK)
        part(T, f"mouth{k}", tuple(c0 + [0, -.020, .040])); put(sphere(c0 + [0, -.020, .038], .013, 12, 8, (1, 1, .6)), "#b02a68")


# ---------------------------------------------------------------- disco
def dancebot():
    T = "dancebot"; part(T); hollow([(0, 0), (.17, 0), (.17, .035), (.15, .05), (0, .05)], "#5a48c0"); put(ringy(.165, .040, .010), LEMON, "glow"); [put(pill((s * .062, .078, .02), (.045, .030, .065), .5), CORAL) for s in (1, -1)]; [put(limb((s * .058, .09, 0), (s * .052, .30, 0), .021, .021), SIL, "mirror") for s in (1, -1)]
    part(T, "body", (0, .32, 0)); put(pill((0, .44, 0), (.120, .125, .080), .5), PINK); put(pill((0, .45, .072), (.078, .066, .018), .35), "#2a2468"); [put(pill((-.05 + .025 * k, .43 + .012 * (k % 2), .090), (.008, .020 + .012 * (k % 3), .005), .3), CANDY[k], "glow") for k in range(5)]; put(ringy(.082, .305, .016), SIL, "mirror")
    for s, nm in ((1, "armL"), (-1, "armR")): part(T, nm, (s * .13, .52, 0)); put(sphere((s * .13, .52, 0), .034, 14, 10), SIL, "mirror"); put(limb((s * .13, .52, 0), (s * .215, .43, .02), .018, .018), LILAC); put(limb((s * .215, .43, .02), (s * .265, .54, .05), .017, .016), LILAC); put(sphere((s * .272, .565, .055), .032, 14, 10), CORAL)
    part(T, "head", (0, .58, 0)); put(limb((0, .55, 0), (0, .61, 0), .026, .026), SIL, "mirror"); h = np.array([0, .705, 0]); robo_head(h, .105, PEARL); [plate(star(.030), .012, AQUA, "glow", h + [s * .042, .012, .098]) for s in (1, -1)]; a = np.linspace(.2, np.pi - .2, 10); put(tb(np.stack([-.026 * np.cos(a), h[1] - .034 - .016 * np.sin(a), 0 * a + .101], 1), .0045, 6), CORAL, "glow"); [put(sphere(h + [s * .125, 0, 0], .034, 14, 9, (.5, 1, 1)), LEMON) for s in (1, -1)]; put(limb(h + [0, .09, 0], h + [0, .15, 0], .007, .006), SIL, "mirror"); put(sphere(h + [0, .165, 0], .023, 12, 8), CORAL, "glow")


def lava():
    T = "lavalamp"; part(T); hollow([(0, 0), (.13, 0), (.10, .10), (.075, .22), (0, .22)], GOLD, "gold"); hollow([(.082, .84), (.050, .97), (0, .98)], GOLD, "gold"); plate(star(.045), .014, CORAL, "glow", (0, .10, .108)); put(sphere((0, .245, 0), .068, 18, 10, (1, .4, 1)), CORAL, "glow")
    for k in range(5): part(T, f"blob{k}", (0, .5, 0)); put(sphere((0, .5, 0), .034 + .008 * (k % 3), 20, 14, (1, 1.1, 1)), (CORAL, PINK, LEMON)[k % 3], "glow")
    part(T, "glass", (0, .5, 0)); put(lathe([(.075, .22), (.118, .42), (.110, .60), (.082, .84)], 36), "#c8b0ff", "glass")


def keytar():
    T = "synth"; part(T); [put(limb((s * .17, 0, .06), (-s * .15, .33, -.03), .012, .012), SIL, "mirror") for s in (1, -1)]; put(pill((0, .36, 0), (.24, .030, .095), .3), "#6a58e0"); put(pill((0, .388, -.050), (.225, .010, .036), .3), "#2a2468"); [put(sphere((-.17 + .05 * k, .402, -.050), .012, 9, 6), CANDY[k % 6], "glow") for k in range(5)]; put(pill((.13, .402, -.050), (.06, .006, .020), .3), AQUA, "glow"); plate(star(.028), .010, LEMON, "glow", (0, .360, .100))
    for k in range(8): x = -.189 + .054 * k; part(T, f"key{k}", (x, .394, -.015)); put(pill((x, .396, .036), (.0245, .009, .050), .2), "#ffffff" if k % 2 else "#ffe4f4")


# ---------------------------------------------------------------- pod
def starjar():
    T = "starjar"; part(T); hollow([(0, 0), (.095, 0), (.105, .02), (.105, .20), (.08, .24), (0, .012)], "#d8f0ff", "glass"); put(ringy(.084, .24, .010), GOLD, "gold"); put(tb(hoop(.108, 30)[:, [0, 2, 1]] + [0, .20, 0], .008, 6, True), PINK); [put(sphere((s * .026, .20, .112), .022, 12, 8, (1.2, .8, .4)), PINK) for s in (1, -1)]; [plate(star(.026), .014, CANDY[k % 6], "glow", (np.sin(k * 2.4) * .055, .035 + .012 * k, np.cos(k * 2.4) * .05)) for k in range(7)]
    part(T, "lid", (0, .245, -.08)); put(lathe([(0, .245), (.092, .245), (.092, .275), (.06, .290), (0, .292)], 30), GOLD, "gold"); put(sphere((0, .305, 0), .020, 12, 8), CORAL)
    for k in range(6): part(T, f"star{k}", (0, .12, 0)); plate(star(.036 + .006 * (k % 2)), .018, (LEMON, PINK, AQUA)[k % 3], "glow", (0, .12, 0))


def sleepymoon():
    T, r = "sleepymoon", .19; part(T); put(tb([[0, .19, 0], [0, 2.2, 0]], .005, 5), GOLD, "gold"); part(T, "moon", (0, .1, 0)); o = np.array(moon2d(r)); p, t = __import__("spooky").cut(o, .10); p[:, 2] -= .05; put((p, t), "#ffe8a0"); c = np.array([-.082, .01, .058])
    put(sphere(c + [.0, -.055, .004], .018, 10, 7, (1.3, .8, .4)), PINK); a = np.linspace(.3, np.pi - .3, 8); put(tb(np.stack([c[0] + .042 - .018 * np.cos(a), c[1] - .068 - .009 * np.sin(a), 0 * a + c[2]], 1), .0036, 6), INK)
    cap = np.linspace(0, 1, 14); put(tb(np.stack([-.10 + .02 * cap + .13 * cap ** 2, .15 + .13 * np.sin(cap * 2.2), 0 * cap], 1), .068 * (1 - cap) ** .7 + .006, 14), LILAC, "soft"); put(sphere((.055, .255, 0), .028, 12, 8), PEARL, "soft"); put(tb(hoop(.066, 28)[:, [0, 2, 1]] * [1, 1, .9] + [-.105, .140, 0], .019, 8, True), PEARL, "soft")
    part(T, "shut", tuple(c)); a = np.linspace(.2, np.pi - .2, 9); put(tb(np.stack([c[0] - .026 * np.cos(a), c[1] - .013 * np.sin(a), 0 * a + c[2]], 1), .0048, 7), INK); [put(limb((c[0] - .026 * np.cos(q), c[1] - .013 * np.sin(q), c[2]), (c[0] - .036 * np.cos(q), c[1] - .028 * np.sin(q), c[2] + .004), .0028, .001), INK) for q in (.6, 1.57, 2.5)]
    part(T, "open", tuple(c)); put(sphere(c, .024, 14, 10, (1, 1.25, .4)), INK); put(sphere(c + [-.007, .012, .009], .008, 8, 6), "#ffffff", "glow")
    for k in range(3): part(T, f"z{k}", (.12, .2, 0)); s_ = .030 + .008 * k; put(tb(np.array([[-1, 1, 0], [1, 1, 0], [-1, -1, 0], [1, -1, 0]]) * s_ * .8 + [.12, .2, 0], .0065, 6), "#ffffff", "glow")


def mobile():
    T = "mobile"; part(T); hollow([(0, 0), (.18, 0), (.17, .03), (.04, .07), (.025, .14), (.022, .95), (0, .97)], PEARL); put(ringy(.165, .030, .011), GOLD, "gold"); u = np.linspace(0, 1, 18); put(tb(np.stack([0 * u, .94 + .22 * np.sin(u * np.pi * .62), .24 * u], 1), .017, 9), PEARL); part(T, "spin", (0, 1.10, .24)); y = 1.14; put(sphere((0, y, .24), .036, 16, 11), LEMON, "glow"); put(tb(hoop(.21, 40)[:, [0, 2, 1]] + [0, y - .02, .24], .011, 7, True), GOLD, "gold"); [put(limb((0, y - .01, .24), (np.sin(a) * .21, y - .02, .24 + np.cos(a) * .21), .005, .005), GOLD, "gold") for a in np.arange(3) * PI2 / 3]
    for k in range(6):
        a = k * PI2 / 6; x, z, d = np.sin(a) * .21, .24 + np.cos(a) * .21, (.16, .24, .20)[k % 3]; put(limb((x, y - .02, z), (x, y - d, z), .0025, .0025), GOLD, "gold"); q = (x, y - d - .04, z)
        if k % 3 == 0: put(sphere(q, .042, 18, 12), CANDY[k], "shiny"); put(tb(tilted(.066, .3, 30, q), .007, 6, True), LEMON, "glow")
        elif k % 3 == 1: plate(star(.050), .024, LEMON, "glow", q)
        else: little_rocket(q[1] - .06, .28, PEARL, CORAL, x, z)


# ---------------------------------------------------------------- diner
def ufo():
    T = "ufo"; part(T); part(T, "ship", (0, 0, 0)); hollow([(0, -.060), (.10, -.055), (.24, -.012), (.27, .005), (.24, .025), (.12, .055), (0, .06)], LILAC, "shiny", n=44); put(ringy(.268, .005, .011), SIL, "mirror"); [put(sphere((np.sin(a) * .20, -.026, np.cos(a) * .20), .016, 9, 7), CANDY[k % 3], "glow") for k, a in enumerate(np.arange(12) * PI2 / 12)]; put(sphere((0, .095, 0), .062, 18, 12, (1, 1.05, .95)), "#a8f0b8"); face((0, .098, 0), .060, 1.4, INK); a = np.linspace(0, np.pi / 2, 9); put(lathe(np.c_[np.cos(a) * .118, .050 + np.sin(a) * .135], 30), ICE, "glass"); put(sphere((0, .20, 0), .018, 10, 7), CORAL, "glow"); put(tb([[0, .20, 0], [0, 2.0, 0]], .003, 4), "#ffffff")
    part(T, "beam", (0, -.06, 0)); put(lathe([(.075, -.06), (.20, -.62)], 34), LEMON, "glass"); part(T, "snack", (0, -.50, 0)); a = np.linspace(0, PI2, 32, endpoint=False); put(tb(np.stack([np.sin(a) * .060, 0 * a - .50, np.cos(a) * .060], 1), .034, 12, True), "#e0a468"); put(tb(np.stack([np.sin(a) * .060, 0 * a - .490, np.cos(a) * .060], 1), .0345, 12, True, flat=.9), PINK); g = np.random.default_rng(2); [put(sphere((np.sin(q) * .060 * w, -.456, np.cos(q) * .060 * w), .0055, 7, 5), CANDY[k % 6], "glow") for k, (q, w) in enumerate(zip(g.uniform(0, PI2, 16), g.uniform(.75, 1.3, 16)))]


def gumball():
    T, y = "gumball", .58; part(T); hollow([(0, 0), (.16, 0), (.16, .02), (.05, .05), (.04, .30), (.11, .34), (.135, .48), (.12, y - .02), (0, y - .02)], CORAL); put(ringy(.122, y - .02, .013), SIL, "mirror"); put(pill((0, .40, .115), (.045, .035, .030), .4), SIL, "mirror"); c = np.array([0, y + .16, 0]); g = np.random.default_rng(5); n = 0
    while n < 60:
        q = g.uniform(-1, 1, 3) * .135
        if np.linalg.norm(q) < .135 and q[1] < .05: put(sphere(c + q, .029, 12, 8), CANDY[n % 6]); n += 1
    put(sphere(c, .178, 34, 22), "#e0f0ff", "glass"); put(tb(tilted(.27, .4, 50, c), .017, 8, True), GOLD, "gold"); put(tb(tilted(.232, .4, 50, c), .009, 7, True), LEMON, "glow"); put(sphere(c + [0, .185, 0], .032, 14, 9, (1, .7, 1)), CORAL)
    part(T, "knob", (0, .40, .145)); p, t = turn(lathe([(0, 0), (.026, 0), (.026, .014), (0, .016)], 22)); put((p + [0, .40, .145], t), GOLD, "gold"); put(pill((0, .40, .166), (.030, .008, .007), .4), PEARL); part(T, "ball", (0, .30, .15)); put(sphere((0, .30, .15), .036, 16, 11), AQUA, "shiny"); put(tb(tilted(.056, .3, 26, (0, .30, .15)), .005, 6, True), LEMON, "glow")


def moonburger():
    """A burger under a glass dome with something friendly living in it."""
    T = "moonburger"; part(T); hollow([(0, 0), (.15, 0), (.15, .012), (.03, .03), (.025, .08), (.15, .10), (.17, .115), (0, .118)], SIL, "mirror"); hollow([(0, .118), (.110, .118), (.122, .140), (.115, .160), (0, .160)], "#f0b070", "soft"); k = np.linspace(0, PI2, 60, endpoint=False); put(tb(np.stack([np.sin(k) * .118, .166 + .008 * np.sin(k * 9), np.cos(k) * .118], 1), .013, 8, True), "#7ff0a0", "soft"); hollow([(0, .165), (.115, .165), (.120, .185), (.112, .200), (0, .200)], "#8a5a8c", "soft"); o = np.array([[-.11, -.11], [.11, -.11], [.11, .11], [-.11, .11]]); from spooky import cut; p, t = cut(o, .010); put((p[:, [0, 2, 1]] + [0, .204, 0], t[:, ::-1]), LEMON)
    part(T, "pal", (0, .21, 0)); put(sphere((0, .235, 0), .072, 20, 14, (1.1, .85, 1)), "#a8f0b8"); face((0, .240, .002), .068, 1.4, INK); [(put(limb((s * .03, .28, 0), (s * .05, .335, 0), .006, .005), "#a8f0b8"), put(sphere((s * .052, .345, 0), .015, 10, 7), PINK, "glow")) for s in (1, -1)]
    part(T, "bun", (0, .22, -.10)); a = np.linspace(0, np.pi / 2, 10); put(lathe(np.r_[[[0, .213]], np.c_[np.cos(a) * .122, .213 + np.sin(a) * .100]], 40), "#f0b070", "soft"); g = np.random.default_rng(3); [plate(star(.011), .006, "#fff4d0", "shiny", (np.sin(q) * w * .1, .213 + .102 * np.sqrt(max(1 - (w * .82) ** 2, 0)), np.cos(q) * w * .1)) for q, w in zip(g.uniform(0, PI2, 16), g.uniform(.1, .85, 16))]


# ---------------------------------------------------------------- observatory
def cometcat():
    T, F = "cometcat", "#5a68e0"; part(T); p, t = soft([sphere((0, .125, -.01), .090, 20, 14, (.95, 1.15, .95)), sphere((0, .22, .02), .055, 14, 10)] + [limb((s * .036, .13, .055), (s * .040, .026, .085), .025, .024) for s in (1, -1)] + [sphere((s * .062, .050, .02), .050, 14, 10, (.8, .8, 1.2)) for s in (1, -1)], .0065, 5); put((p, t), tint(p, F, ((0, .15, .08), (.042, .07, .05), "#c8d8ff")), "soft"); g = np.random.default_rng(6)
    for k in range(16): a, b = g.uniform(1.0, 5.3), g.uniform(-.6, .9); put(sphere((np.sin(a) * np.cos(b) * .088, .125 + np.sin(b) * .104, np.cos(a) * np.cos(b) * .088 - .01), .0055 + .003 * (k % 2), 7, 5), "#fff4c0", "glow")
    part(T, "tail", (0, .07, -.08)); u = np.linspace(0, 1, 18); c = np.stack([.13 * u + .03 * np.sin(u * 5), .06 + .27 * u ** 1.3, -.09 - .07 * np.sin(u * 2.6)], 1); put(tb(c, .022 + .026 * u, 12), F, "soft"); put(sphere(c[-1], .050, 14, 10), "#fff0b8", "glow"); [put(tb([c[-1], c[-1] + np.array(d) * .5, c[-1] + d], np.array([.030, .018, .002]), 8), q, "glow") for d, q in (((.05, .10, 0), LEMON), ((-.03, .11, .01), PINK), ((.11, .05, 0), AQUA))]
    part(T, "head", (0, .24, .03)); h = np.array([0, .315, .035]); p, t = soft([sphere(h, .086, 22, 15, (1.12, .92, .95)), sphere(h + [.020, -.030, .066], .026, 12, 8), sphere(h + [-.020, -.030, .066], .026, 12, 8)], .006, 4); put((p, t), tint(p, F, (h + [0, -.03, .09], (.048, .032, .05), "#c8d8ff")), "soft"); put(sphere(h + [0, -.016, .092], .0095, 10, 7, (1.3, .8, .7)), PINK); plate(star(.020), .008, LEMON, "glow", h + [0, .052, .070]); [put(limb(h + [s * .034, -.026 - .008 * j, .080], h + [s * .098, -.020 - .018 * j, .070], .0016, .0008), "#ffffff") for s in (1, -1) for j in (0, 1)]; pet_eyes(T, .038, h[1] + .012, h[2] + .070, .0205, LEMON)
    for s, nm in ((1, "earL"), (-1, "earR")): r0 = h + [s * .056, .058, 0]; part(T, nm, tuple(r0)); k = np.linspace(0, 1, 8); put(tb(r0 + np.array([s * .022, .082, 0]) * k[:, None], .036 * (1 - k) ** .7 + .003, 12, flat=.5), F, "soft"); put(tb(r0 + [0, .006, .014] + np.array([s * .017, .058, 0]) * k[:, None], .022 * (1 - k) ** .7 + .002, 10, flat=.3), PINK, "soft")


def orrery():
    T, y = "orrery", .92; part(T); hollow([(0, 0), (.20, 0), (.19, .03), (.06, .08), (.035, .18), (.030, .60), (.07, .66), (.03, .72), (.020, y - .06), (0, y - .06)], GOLD, "gold"); put(ringy(.185, .030, .012), CORAL); put(sphere((0, .40, 0), .055, 18, 12), "#5a68e0"); put(sphere((0, y, 0), .095, 26, 18), LEMON, "glow"); [put(limb(np.array([np.sin(a), np.cos(a), 0]) * .10 + [0, y, 0], np.array([np.sin(a), np.cos(a), 0]) * .135 + [0, y, 0], .012, .001), GOLD, "gold") for a in np.arange(12) * PI2 / 12]
    for k, (r, s, c) in enumerate(((.19, .034, CORAL), (.27, .046, AQUA), (.36, .040, PINK), (.44, .056, LILAC))):
        part(T, f"arm{k}", (0, y - .06, 0)); put(limb((0, y - .055 - .016 * k, 0), (r, y - .055 - .016 * k, 0), .007, .006), GOLD, "gold"); put(limb((r, y - .055 - .016 * k, 0), (r, y - .02, 0), .006, .005), GOLD, "gold"); put(sphere((r, y + s * .8, 0), s, 20, 14), c); (put(tb(tilted(s * 1.6, .35, 34, (r, y + s * .8, 0)), .007, 6, True), LEMON, "gold") if k in (1, 3) else put(sphere((r + s * 1.4, y + s * 1.6, 0), .012, 9, 7), PEARL))


def harp():
    T = "lightharp"; part(T); hollow([(0, 0), (.17, 0), (.16, .04), (.12, .08), (0, .09)], "#3a4cc0"); put(ringy(.165, .035, .012), GOLD, "gold"); o = np.array([[-.10, .08], [-.17, .40], [-.20, .80], [-.12, 1.08], [.02, 1.10], [.14, 1.00], [.24, 1.04], [.30, 1.12]]); from scipy.interpolate import make_interp_spline as sp; f = sp(np.linspace(0, 1, 8), o); q = f(np.linspace(0, 1, 44)); put(tb(np.c_[q, 0 * q[:, 0]], np.linspace(.034, .020, 44), 11), GOLD, "gold"); put(tb([[-.06, .08, 0], [.12, .50, 0], [.24, 1.02, 0]], np.array([.040, .034, .024]), 11), GOLD, "gold"); plate(star(.075), .035, LEMON, "glow", (.315, 1.15, 0)); put(sphere((-.14, 1.08, 0), .045, 16, 11), CORAL); put(tb(tilted(.070, .3, 30, (-.14, 1.08, 0)), .007, 6, True), LEMON, "gold")
    for k in range(7): u = .22 + .105 * k; top = f(.56 + .062 * k); lo = np.array([-.06 + .18 * min(u / .5, 1) if u < .5 else .12 + .12 * (u - .5) / .5, .08 + .42 * u / .5 if u < .5 else .5 + .52 * (u - .5) / .5]); part(T, f"string{k}", (*((top + lo) / 2), 0)); put(limb((*top, 0), (*lo, 0), .0055, .0055), CANDY[k % 6], "glow")


ROOMS = {"deck": (beep, launcher, holomap, drifter), "moon": (mooncalf, geode, rover, singers), "disco": (dancebot, lava, keytar), "pod": (starjar, sleepymoon, mobile), "diner": (ufo, gumball, moonburger), "observatory": (cometcat, orrery, harp)}
if __name__ == "__main__":
    for w in sys.argv[1:] or ROOMS:
        props.THINGS.clear()
        for f in ROOMS[w]:
            f()
        props.export(f"galaxy-{w}")
