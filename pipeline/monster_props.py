"""Pets and toys for Monster Academy's six rooms, built like the ones in props.py.
  python3 pipeline/monster_props.py [hall lab crypt yard cafe ball]"""
import sys

import numpy as np

import props
from props import limb, part, pet_eyes, put, ringy, soft, solid, tb, tint
from sets import heart2d, inside_out, lathe, star2d
from shapes import grid_tris, rbox, sphere
from spooky import bat2d, coffin2d, cut, ghost2d, moon2d

VIO, LIL, DARK, MINT, PINK, BONE, ORANGE, SIL = "#6a48b8", "#b49af0", "#2e1f52", "#7dffb8", "#ff6fc0", "#f8f0e2", "#ff9434", "#dcd6f0"
pill = lambda c, h, e=.4: inside_out(rbox(np.array(c, float), h, exp=e))
turn = lambda m: (np.asarray(m[0])[:, [0, 2, 1]], np.asarray(m[1])[:, ::-1])  # a lathe lying along z
ghosty = lambda r: np.array(ghost2d(r))


def plate(o, depth, col, cls="shiny", at=(0, 0, 0)):
    """A flat shape of any outline, centred on its own thickness."""
    p, t = cut(o, depth); p = p - [0, 0, (p[:, 2].min() + p[:, 2].max()) / 2]; put((p, t), col, cls, at)


def hollow(prof, col, cls="shiny", at=(0, 0, 0), n=40):
    put(lathe(prof, n), col, cls, at)


def face(c, r, k=1.0, col="#1a1028", smile=True, cheeks=PINK):
    """Two shining button eyes, blush and a small smile on the front of a ball of radius r."""
    c = np.array(c, float)
    for s in (1, -1):
        e = c + [s * r * .36, r * .10, r * .90]; put(sphere(e, r * .17 * k, 14, 10, (1, 1.25, .5)), col); put(sphere(e + [-r * .05, r * .09, r * .07], r * .055, 8, 6), "#ffffff", "glow")
        if cheeks: put(sphere(c + [s * r * .62, -r * .16, r * .74], r * .12, 10, 7, (1.2, .7, .4)), cheeks)
    if smile:
        a = np.linspace(.25, np.pi - .25, 10); put(tb(np.stack([-r * .17 * np.cos(a), -.10 * r - r * .13 * np.sin(a), r * (.985 - .03 * np.sin(a)) + 0 * a], 1) + c, r * .024, 6), col)


# ---------------------------------------------------------------- hall
def batty():
    T, FUR = "batty", "#8a62d8"; part(T); p, t = soft([sphere((0, .36, 0), .085, 20, 14, (1, 1.05, .9)), sphere((.030, .285, .02), .020, 10, 7), sphere((-.030, .285, .02), .020, 10, 7)]); put((p, t), tint(p, FUR, ((0, .35, .09), (.060, .07, .06), "#f0dcff")), "soft")
    for s in (1, -1):
        for j in (-1, 0, 1): put(limb((s * .030 + j * .009, .275, .034), (s * .030 + j * .010, .258, .044), .0045, .002), "#ffb0d8")
    part(T, "tail", (0, .30, -.07)); put(limb((0, .31, -.07), (0, .285, -.105), .014, .004), FUR, "soft")
    for s, nm in ((1, "wingL"), (-1, "wingR")):
        part(T, nm, (s * .070, .38, -.02)); o = np.array([[0, .05], [.10, .13], [.20, .15], [.30, .10], [.285, .01], [.235, -.055], [.205, .00], [.150, -.075], [.115, -.015], [.055, -.075], [0, -.04]]) * [s, 1]; plate(o, .010, "#ff8fd0", "soft", (s * .060, .385, -.02))
        for e in ([.30, .10], [.235, -.055], [.150, -.075], [.055, -.075]): put(tb([[s * .060, .43, -.02], [s * (.060 + e[0]), .385 + e[1], -.02]], np.array([.0085, .004]), 7), FUR, "soft")
    part(T, "head", (0, .42, .01)); h = np.array([0, .475, .02]); p, t = soft([sphere(h, .088, 22, 15, (1.10, .95, .95)), sphere(h + [0, -.030, .070], .030, 12, 9, (1.2, .8, 1))], .006, 4); put((p, t), tint(p, FUR, (h + [0, -.03, .09], (.045, .035, .05), "#f0dcff")), "soft"); put(sphere(h + [0, -.018, .100], .0095, 12, 8, (1.4, .9, .7)), "#ff7fb8")
    for s in (1, -1): put(limb(h + [s * .013, -.045, .092], h + [s * .013, -.062, .092], .0045, .0008), "#ffffff")
    for s in (1, -1): put(sphere(h + [s * .022, .088, .040], .024, 12, 8, (1.2, .8, .5)), PINK)
    put(sphere(h + [0, .088, .048], .011, 9, 7), MINT, "glow"); pet_eyes(T, .038, h[1] + .012, h[2] + .078, .0205, MINT)
    for s, nm in ((1, "earL"), (-1, "earR")):
        r0 = h + [s * .055, .055, -.005]; part(T, nm, tuple(r0)); k = np.linspace(0, 1, 9); put(tb(r0 + np.array([s * .050, .120, 0]) * k[:, None], .038 * (1 - k) ** .6 + .003, 14, flat=.5), FUR, "soft"); put(tb(r0 + [0, .012, .016] + np.array([s * .040, .085, 0]) * k[:, None], .024 * (1 - k) ** .6 + .002, 12, flat=.3), "#ff9ad0", "soft")


def cofflocker():
    T, w, h = "locker", .62, 1.42; part(T); o = coffin2d(w, h); plate(o, .30, DARK, "shiny", (0, 0, -.02)); plate(o * [.84, .92] + [0, h * .04], .02, "#8f6fe0", "soft", (0, 0, .131)); q = o * [.94, .97] + [0, h * .015]; put(tb(np.c_[q, 0 * q[:, 0] + .135], .018, 7, True), SIL, "mirror")
    for y in (.55, .92): put(pill((0, y, .150), (.20, .012, .025), .2), SIL, "gold")
    for k, c in enumerate((PINK, MINT, "#ffe08a", LIL)): put(pill((-.14 + .075 * k, .62 + .01 * (k % 2), .155), (.026, .062 + .008 * (k % 2), .020), .2), c)
    put(sphere((.13, .98, .155), .045, 14, 10), BONE); [put(sphere((.13 + s * .017, .985, .195), .011, 8, 6), DARK) for s in (1, -1)]; plate(star2d(.05)[:, :2], .015, "#ffe08a", "glow", (-.05, 1.16, .15)); plate(heart2d(.045)[::2, :2], .015, PINK, "glow", (.07, 1.20, .15))
    part(T, "ghost", (0, .35, .10)); g = np.linspace(0, 1, 18); a = np.linspace(0, 2 * np.pi, 36, endpoint=False); prof = [(0, .56), (.05, .55), (.088, .52), (.108, .47), (.114, .41), (.118, .35), (.132, .28), (.12, .275), (0, .33)]; p, t = lathe(prof[::-1], 40, 7, .05); put((p * [1, 1, .8] + [0, 0, .17], t), "#ffffff", "glow"); face((0, .455, .165), .104, 1.2, DARK)
    part(T, "door", (-w * .5, .7, .16)); plate(o * [.90, .95] + [0, h * .022], .035, "#ff62b8", "shiny", (0, 0, .165)); q = o * [.80, .86] + [0, h * .065]; put(tb(np.c_[q, 0 * q[:, 0] + .184], .009, 6, True), "#ffc0e4")
    for j in range(4): put(pill((0, h * .87 - .045 * j, .186), (.095, .008, .006), .3), "#a02a78")
    plate(bat2d(.13), .022, DARK, "shiny", (0, h * .60, .192)); put(sphere((w * .27, h * .50, .20), .026, 12, 8), SIL, "mirror"); a = np.linspace(0, 2 * np.pi, 20, endpoint=False); put(tb(np.stack([w * .27 + .030 * np.sin(a), h * .465 + .030 * np.cos(a), 0 * a + .212], 1), .0065, 6, True), SIL, "mirror")
    plate(ghosty(.050), .014, "#ffffff", "shiny", (-.09, h * .36, .19)); plate(star2d(.045)[:, :2], .014, "#ffe08a", "shiny", (.06, h * .31, .19)); plate(heart2d(.04)[::2, :2], .014, MINT, "shiny", (-.02, h * .22, .19))


def skull():
    T, r = "skull", .115; part(T); y = 0
    for k, (c, w) in enumerate(((VIO, .155), (MINT, .140), (PINK, .148))): put(pill((.008 * (k - 1), y + .022, 0), (w, .022, .112), .15), c); put(pill((.012 + .008 * (k - 1), y + .022, .004), (w - .008, .016, .112), .15), "#fff6e8"); y += .044
    part(T, "jaw", (0, y + .055, -.02)); put(pill((0, y + .025, .035), (.062, .025, .070), .6), BONE); [put(pill(((k - 1.5) * .024, y + .055, .092), (.0095, .012, .008), .4), "#ffffff") for k in range(4)]
    part(T, "head", (0, y + .07, -.02)); c = np.array([0, y + .070 + r, 0]); p, t = soft([sphere(c, r, 24, 16, (1, .95, 1.05)), pill(c + [0, -.075, .045], (.066, .035, .065), .6)], .007, 4); put((p, t), BONE)
    for s in (1, -1): put(sphere(c + [s * .045, -.008, .094], .033, 16, 11, (1, 1.15, .55)), DARK); plate(heart2d(.017)[::2, :2], .010, PINK, "glow", c + [s * .045, -.010, .116])
    plate(np.array([[0, .016], [.012, -.010], [-.012, -.010]]), .012, DARK, "shiny", c + [0, -.050, .112]); [put(pill(c + [(k - 2) * .022, -.100, .100], (.009, .013, .008), .4), "#ffffff") for k in range(5)]
    for s in (1, -1): put(sphere(c + [s * .044, .110, .03], .042, 14, 9, (1.1, .8, .5)), VIO)
    put(sphere(c + [0, .110, .045], .017, 10, 7), MINT)


def bell():
    T = "bell"; part(T); put(tb([[0, .30, 0], [0, 2.2, 0]], .008, 6), SIL, "gold"); plate(bat2d(.26), .035, DARK, "shiny", (0, .32, 0)); part(T, "swing", (0, .26, 0)); hollow([(0, .24), (.045, .235), (.075, .18), (.090, .08), (.120, .0), (.155, -.045), (.145, -.050), (.10, .0), (.07, .08), (0, .20)], "#ffcf6a", "gold"); put(ringy(.112, .02, .008), "#ff8ad0"); plate(heart2d(.032)[::2, :2], .02, PINK, "glow", (0, .10, .090))
    part(T, "clap", (0, .20, 0)); put(limb((0, .20, 0), (0, -.06, 0), .006, .006), SIL, "gold"); put(sphere((0, -.075, 0), .030, 14, 9), SIL, "mirror")


# ---------------------------------------------------------------- lab
def cauldron():
    T = "cauldron"; part(T); hollow([(0, .10), (.12, .105), (.215, .17), (.255, .28), (.240, .39), (.205, .45), (.235, .475), (.225, .495), (.190, .46), (.19, .43), (0, .43)], "#46327c", n=48); put(ringy(.232, .478, .016), LIL, "gold")
    for k in range(3):
        a = k * 2.094 + .5; put(limb((np.sin(a) * .15, .14, np.cos(a) * .15), (np.sin(a) * .19, .02, np.cos(a) * .19), .024, .017), DARK)
    for s in (1, -1):
        a = np.linspace(0, 2 * np.pi, 22, endpoint=False); put(tb(np.stack([s * (.262 + .008 * np.sin(a)), .33 + .045 * np.cos(a), .045 * np.sin(a)], 1), .010, 7, True), SIL, "mirror")
    plate(bat2d(.13), .02, PINK, "glow", (0, .28, .256)); hollow([(0, .452), (.12, .455), (.198, .450), (.198, .440), (0, .43)], "#58f0a0", "glow")
    for k, a in enumerate((.3, 1.0, 5.6)):
        e = np.array([np.sin(a) * .222, .49, np.cos(a) * .222]); L = (.09, .13, .06)[k]; put(limb(e, e * [1.08, 1, 1.08] - [0, L, 0], .016, .020), "#58f0a0", "glow")
    for k in range(9): part(T, f"bubble{k}", (0, .47, 0)); put(sphere((0, .47, 0), .026 + .010 * (k % 4), 18, 12), [MINT, "#ffb0e4", "#e8d0ff"][k % 3], "glass" if k % 3 else "glow")
    part(T, "spoon", (0, .45, 0)); put(limb((.02, .42, 0), (.15, .82, -.05), .013, .016), "#c88a5a"); put(sphere((.153, .84, -.05), .026, 12, 8), PINK)


def plant():
    T = "plant"; part(T); hollow([(0, 0), (.13, 0), (.165, .20), (.185, .205), (.185, .25), (.155, .25), (.15, .22), (0, .22)], "#ff7ac4"); hollow([(0, .225), (.15, .222), (0, .235)], "#4a2a4c", "soft"); face((0, .115, .0), .150, .9, DARK); 
    for k in range(5):
        a = k * 1.2566 + .4; e = np.array([np.sin(a), 0, np.cos(a)]); put(sphere(np.array([0, .27, 0]) + e * .13, .062, 12, 8, (1, .30, 1)), ["#58d890", "#3cb878"][k % 2])
    part(T, "stem", (0, .24, 0)); s = np.linspace(0, 1, 22); c = np.stack([.06 * np.sin(s * 5.5), .24 + .38 * s, .05 * s ** 2], 1); put(tb(c, .023 - .006 * s, 11), "#4cc884")
    for k in (6, 11, 15): put(limb(c[k], c[k] + [(-1) ** k * .045, .012, .01], .008, .001), PINK)
    for q in (5, 12): d = (-1) ** q; put(sphere(c[q] + [d * .070, .012, 0], .055, 12, 8, (1.2, .22, .6)), "#58d890")
    h = np.array([.06 * np.sin(5.5), .68, .06]); n, m = 28, 12
    for nm, up in (("top", 1), ("low", -1)):  # two halves of a mouth, hinged behind
        part(T, nm, tuple(h + [0, 0, -.10])); a, b = np.meshgrid(np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(0, np.pi / 2, m), indexing="ij"); P = np.stack([np.sin(a) * np.cos(b) * .125, up * np.sin(b) * (.098 if up > 0 else .062), np.cos(a) * np.cos(b) * .135], -1).reshape(-1, 3) + h; put(inside_out((P, grid_tris(n, m, True))), "#58d890" if up > 0 else "#7af0a8")
        k = np.linspace(0, 2 * np.pi, 40, endpoint=False); put(tb(np.stack([np.sin(k) * .118, 0 * k + up * .004, np.cos(k) * .128], 1) + h, .013, 8, True), PINK); put(lathe([(0, 0), (.112, 0), (0, .004)], 30), "#b02a78", "soft", h + [0, up * .006, 0])
        for j in range(9): a_ = -1.45 + j * .3625; e = h + np.array([np.sin(a_) * .118, 0, np.cos(a_) * .128]); put(limb(e, e - [0, up * .036, 0], .0095, .001), "#ffffff")
        if up > 0:
            for x, y, r in ((.05, .082, .020), (-.045, .086, .024), (.0, .100, .016)): put(sphere(h + [x, y, .02], r, 12, 7, (1, .4, 1)), "#ff9ad8")
            for s in (1, -1): put(sphere(h + [s * .045, .088, .078], .030, 14, 10), "#ffffff"); put(sphere(h + [s * .043, .094, .101], .015, 12, 8), VIO); put(sphere(h + [s * .043 - .005, .101, .112], .005, 8, 6), "#ffffff", "glow")
        else: put(sphere(h + [0, .004, .055], .050, 14, 8, (.8, .18, 1.3)), "#ff8ac8")


def plasma():
    T = "plasma"; part(T); hollow([(0, 0), (.12, 0), (.125, .02), (.085, .06), (.070, .12), (.082, .14), (0, .14)], "#5a3ab0"); put(ringy(.10, .045, .008), SIL, "gold"); put(ringy(.078, .138, .008), SIL, "gold"); plate(star2d(.026)[:, :2], .014, MINT, "glow", (0, .090, .076)); c = np.array([0, .285, 0]); put(sphere(c, .030, 16, 11), "#ffd0ff", "glow"); put(limb((0, .14, 0), c, .008, .008), SIL, "gold")
    g = np.random.default_rng(3); 
    for k in range(8):
        part(T, f"arc{k}", tuple(c)); a, y = k * 2.4, 1 - 2 * (k + .5) / 8; d = np.array([np.cos(a) * np.sqrt(1 - y * y), y, np.sin(a) * np.sqrt(1 - y * y)]); s = np.linspace(.2, 1, 9); z = c + d * (s * .150)[:, None] + g.normal(0, .010, (9, 3)) * np.sin(s * np.pi)[:, None]; put(tb(z, .0048 * (1.25 - s), 5), ["#ff8af0", "#a8b8ff", MINT][k % 3], "glow")
    part(T, "globe", tuple(c)); put(sphere(c, .160, 36, 24), "#e0c0ff", "glass")


def slime():
    T = "slimeling"; part(T); p, t = soft([sphere((0, .075, 0), .125, 24, 16, (1.1, .72, 1.05)), sphere((0, .145, 0), .092, 20, 14), sphere((.10, .020, .06), .040, 12, 8, (1.3, .5, 1)), sphere((-.11, .018, .03), .045, 12, 8, (1.3, .5, 1)), sphere((.02, .018, .12), .042, 12, 8, (1.3, .5, 1))], .008, 6); p[:, 1] = np.maximum(p[:, 1], .001); put((p, t), tint(p, "#58e8a0", ((0, .03, .10), (.13, .035, .08), "#a8ffc8"))); part(T, "tail", (0, .03, -.10)); put(sphere((0, .025, -.125), .040, 14, 9, (1, .6, 1.3)), "#58e8a0")
    part(T, "head", (0, .15, 0)); p, t = soft([sphere((0, .185, .004), .088, 22, 15, (1.08, .86, 1)), limb((0, .25, 0), (.022, .295, -.01), .022, .006)], .006, 4); put((p, t), "#58e8a0"); a = np.linspace(.2, np.pi - .2, 10); put(tb(np.stack([-.024 * np.cos(a), .163 - .018 * np.sin(a), .0915 + 0 * a], 1), .0032, 6), DARK); [put(sphere((s * .062, .170, .070), .012, 10, 7, (1.2, .7, .5)), PINK) for s in (1, -1)]
    pet_eyes(T, .036, .198, .078, .0200, PINK); part(T, "earL", (.0, .29, 0)); put(sphere((.022, .305, -.01), .012, 9, 7), PINK, "glow"); part(T, "earR", (0, .1, 0)); put(sphere((0, .10, 0), .02, 6, 5), "#58e8a0")


# ---------------------------------------------------------------- crypt
def musicbox():
    T = "musicbox"; part(T); hollow([(0, 0), (.135, 0), (.135, .02), (.115, .035), (.115, .105), (.135, .12), (.135, .135), (0, .135)], VIO, n=8); put(ringy(.128, .128, .008), SIL, "gold"); [plate(heart2d(.026)[::2, :2], .014, PINK, "glow", (0, .068, .112))]
    part(T, "key", (.12, .07, 0)); put(limb((.11, .07, 0), (.165, .07, 0), .006, .006), "#ffcf6a", "gold"); a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    for s in (1, -1): put(tb(np.stack([0 * a + .175, .07 + s * .022 + .020 * np.sin(a), .018 * np.cos(a)], 1), .005, 6, True), "#ffcf6a", "gold")
    part(T, "spin", (0, .135, 0)); y = .135; put(lathe([(0, y), (.075, y), (.070, y + .012), (0, y + .014)], 32), "#ff9ad8"); 
    put(limb((0, y + .012, 0), (0, y + .115, 0), .0062, .0062), BONE); put(limb((.012, y + .12, 0), (.055, y + .165, -.01), .0055, .005), BONE); put(limb((.055, y + .165, -.01), (.010, y + .085, .0), .005, .004), BONE)  # one leg down, one drawn up
    k = np.linspace(0, 2 * np.pi, 60, endpoint=False); 
    for j in range(3): r = .035 + .062 * np.linspace(0, 1, 6); P = np.stack([np.sin(k)[:, None] * r, y + .145 - .010 * j - .10 * (r - .035) + .006 * np.sin(k * 11 + j)[:, None] * (r / .1), np.cos(k)[:, None] * r], -1).reshape(-1, 3); t = grid_tris(60, 6, True); put((np.r_[P, P - [0, .001, 0]], np.r_[t, t[:, ::-1] + len(P)]), [PINK, "#ffb0dc", LIL][j], "soft")
    put(limb((0, y + .14, 0), (0, y + .245, 0), .007, .006), BONE)
    for j in range(3): a = np.linspace(0, 2 * np.pi, 20, endpoint=False); put(tb(np.stack([(.028 - .002 * j) * np.sin(a), 0 * a + y + .185 + .018 * j, .019 * np.cos(a)], 1), .0042, 6, True), BONE)
    for s in (1, -1): b = np.array([[s * .028, y + .232, 0], [s * .070, y + .275, .01], [s * .030, y + .345, .01]]); put(limb(b[0], b[1], .005, .0045), BONE); put(limb(b[1], b[2], .0045, .004), BONE)
    c = np.array([0, y + .282, .004]); put(sphere(c, .036, 18, 12, (1, .95, 1)), BONE); [put(sphere(c + [s * .013, .002, .031], .0095, 9, 7, (1, 1.2, .5)), DARK) for s in (1, -1)]; put(sphere(c + [0, .040, -.01], .016, 10, 7), PINK); [put(sphere(c + [s * .020, .040, -.006], .014, 10, 7, (1.2, .8, .5)), "#ffb0dc") for s in (1, -1)]


def spider():
    T = "spider"; part(T); part(T, "drop", (0, 1.2, 0)); put(tb([[0, .06, 0], [0, 2.4, 0]], .0032, 4), "#f4f0ff"); p, t = soft([sphere((0, 0, -.01), .088, 20, 14), sphere((0, -.075, .03), .062, 16, 11)], .006, 3); put((p, t), tint(p, "#7a52d0", ((0, .03, .08), (.030, .03, .05), PINK)), "soft"); c = np.array([0, -.075, .03])
    for s in (1, -1): put(sphere(c + [s * .024, .012, .050], .023, 14, 10), "#ffffff"); put(sphere(c + [s * .022, .010, .068], .012, 10, 7), DARK); put(sphere(c + [s * .050, .034, .034], .010, 9, 7), MINT, "glow"); put(limb(c + [s * .010, -.034, .050], c + [s * .008, -.052, .054], .005, .001), "#ffffff")
    put(lathe([(0, .0), (.050, 0), (.050, .006), (.030, .006), (.027, .055), (0, .055)], 26), DARK, "shiny", (0, -.018, .032)); put(ringy(.030, -.006, .005, 26), PINK, at=(0, 0, .032))
    for s, nm in ((1, "legsL"), (-1, "legsR")):
        part(T, nm, (s * .05, -.03, 0))
        for j in range(4): z = (j - 1.5) * .045; put(tb([[s * .05, -.03, z * .5], [s * .125, .045 - .01 * j, z], [s * .185, -.045 - .012 * j, z * 1.5], [s * .200, -.115 - .01 * j, z * 1.7]], np.array([.011, .010, .008, .006]), 8), "#5a3ab0", "soft"); put(sphere((s * .200, -.118 - .01 * j, z * 1.7), .013, 10, 7), PINK)


def jack():
    T = "jackbox"; part(T); hollow([(.155, 0), (.195, .015), (.195, .30), (.170, .30), (.170, .02), (0, .02)], "#ff62b8", n=6); a = np.linspace(0, 2 * np.pi, 6, endpoint=False); put(ringy(.192, .30, .012, 6), SIL, "gold"); plate(moon2d(.06), .02, "#ffe08a", "glow", (0, .16, .186))
    part(T, "crank", (.18, .15, 0)); put(limb((.17, .15, 0), (.225, .15, 0), .008, .008), SIL, "gold"); put(limb((.225, .15, 0), (.225, .085, 0), .008, .008), SIL, "gold"); put(limb((.225, .085, 0), (.262, .085, 0), .013, .013), MINT)
    part(T, "lid", (0, .31, -.165)); put(lathe([(0, .312), (.195, .312), (.200, .325), (.15, .350), (0, .355)], 6), VIO); plate(bat2d(.10) @ np.array([[1, 0], [0, 1]]), .012, "#ffb0dc", "shiny", (0, .33, .172))
    part(T, "doll", (0, .05, 0)); s = np.linspace(0, 1, 90); put(tb(np.stack([.052 * np.sin(s * 44), .04 + .21 * s, .052 * np.cos(s * 44)], 1), .0055, 6), SIL, "mirror"); c = np.array([0, .335, 0]); put(sphere(c, .090, 24, 16), "#b8f0c8"); face(c, .090, 1.15, DARK)
    k = np.linspace(0, 1, 9); put(tb(np.stack([c[0] - .055 + .02 * k, c[1] + .052 - .03 * k, .070 + .012 * k], 1), .0026, 5), DARK); [put(tb([[c[0] - .055 + .02 * u - .010, c[1] + .052 - .03 * u - .006, .074 + .012 * u], [c[0] - .055 + .02 * u + .010, c[1] + .052 - .03 * u + .006, .076 + .012 * u]], .0022, 5), DARK) for u in (.15, .5, .85)]
    for sg in (1, -1): q = np.linspace(0, 1, 14); put(tb(np.stack([sg * (.045 + .10 * q), c[1] + .055 + .075 * np.sin(q * 2.4), 0 * q], 1), .040 * (1 - q) ** .6 + .004, 12), PINK if sg > 0 else VIO, "soft"); put(sphere((sg * .150, c[1] + .055 + .075 * np.sin(2.4), 0), .020, 12, 8), "#ffcf6a", "gold"); put(limb((sg * .088, c[1] - .03, 0), (sg * .112, c[1] - .03, 0), .012, .016), SIL, "mirror")
    for j in range(9): b = j * .698; put(sphere((np.sin(b) * .062, c[1] - .092, np.cos(b) * .062), .030, 10, 7, (1, .5, 1)), [PINK, "#fff0fa", MINT][j % 3], "soft")


# ---------------------------------------------------------------- yard
def raven():
    T, F = "raven", "#4a3a8c"; part(T); put(pill((0, .27, 0), (.16, .27, .065), .35), "#a79fd0"); put(pill((0, .03, 0), (.20, .03, .10), .3), "#8c84b8"); plate(heart2d(.055)[::2, :2], .02, PINK, "glow", (0, .36, .066)); [put(pill((0, .25 - .04 * k, .064), (.075 - .015 * k, .006, .006), .4), "#6a629c") for k in range(3)]
    y = .54; p, t = soft([sphere((0, y + .105, 0), .070, 18, 13, (.95, 1.0, 1.25)), sphere((0, y + .13, .045), .050, 14, 10)], .006, 4); put((p, t), tint(p, F, ((0, y + .09, .09), (.05, .06, .05), "#8a72d8")), "soft")
    for s in (1, -1):
        put(limb((s * .026, y + .05, .01), (s * .026, y + .006, .018), .007, .006), "#ffb84c"); [put(limb((s * .026, y + .006, .018), (s * .026 + j * .014, y + .003, .048), .0055, .003), "#ffb84c") for j in (-1, 0, 1)]
    for s, nm in ((1, "wingL"), (-1, "wingR")):
        part(T, nm, (s * .058, y + .15, .02)); [put(sphere((s * (.070 + .002 * j), y + .125 - .020 * j, .0 - .035 * j), .058 - .004 * j, 14, 9, (.24, .62, 1.2)), [F, "#5f4cae", F, "#3a2c70"][j], "soft") for j in range(4)]
    part(T, "tail", (0, y + .10, -.08)); [put(limb((0, y + .10, -.075), (.026 * j, y + .065, -.185), .017, .010), F, "soft") for j in (-1, 0, 1)]
    part(T, "head", (0, y + .165, .05)); h = np.array([0, y + .215, .060]); put(soft([sphere(h, .058, 18, 13), sphere(h + [0, -.04, -.01], .042, 12, 9)], .0055, 4), F, "soft"); k = np.linspace(0, 1, 9); put(tb(h + np.stack([0 * k, -.006 - .022 * k ** 2, .046 + .066 * k], 1), .021 * (1 - k) ** .7 + .002, 11), "#ffb84c")
    [put(limb(h + [0, .050, -.01 - .014 * j], h + [0, .088 - .012 * j, -.035 - .022 * j], .011, .002), "#7a5ed0", "soft") for j in range(3)]; put(lathe([(0, 0), (.050, 0), (.050, .006), (.030, .006), (.028, .056), (0, .056)], 26), "#ff62b8", "shiny", h + [0, .048, .008]); put(ringy(.031, .012, .005, 26), MINT, at=h + [0, .048, .008]); pet_eyes(T, .030, h[1] + .010, h[2] + .044, .0145, "#ffd050")


def hand():
    T, S = "hand", "#8fe0a8"; part(T); put(sphere((0, 0, 0), .15, 26, 12, (1.15, .42, .9)), "#5a4070", "soft"); g = np.random.default_rng(2)
    for k in range(14): a = k * .4488; put(sphere((np.sin(a) * .165, .012, np.cos(a) * .125), g.uniform(.018, .032), 9, 7, (1, .7, 1)), ["#5a4070", "#6e5088"][k % 2], "soft")
    for x, c in ((.13, PINK), (-.14, "#ffe08a")): put(limb((x, .02, .05), (x * 1.05, .10, .06), .004, .004), "#58d890"); [put(sphere((x * 1.05 + .018 * np.sin(b), .108 + .018 * np.cos(b), .064), .012, 9, 6), c) for b in np.arange(5) * 1.2566]; put(sphere((x * 1.05, .108, .072), .009, 8, 6), "#ffffff")
    part(T, "arm", (0, .03, 0)); hollow([(.050, .0), (.056, .16), (.066, .165), (.066, .195), (.045, .195), (0, .16)], VIO, "soft"); put(limb((0, .10, 0), (0, .26, 0), .036, .032), S)
    p, t = soft([pill((0, .315, 0), (.055, .055, .026), .7), limb((0, .25, 0), (0, .30, 0), .032, .04)] + [limb(((j - 1.5) * .029, .345, 0), ((j - 1.5) * .044, .345 + (.085, .105, .10, .075)[j], .006), .0165, .0145) for j in range(4)] + [limb((.045, .295, .005), (.105, .345, .018), .0175, .0145)], .0055, 3); put((p, t), S)
    for j in range(4): put(sphere(((j - 1.5) * .044, .350 + (.085, .105, .10, .075)[j], .020), .0105, 10, 7, (.9, 1.2, .5)), PINK)
    put(sphere((.106, .350, .032), .0105, 10, 7, (.9, 1.2, .5)), PINK); k = np.linspace(-1, 1, 8); put(tb(np.stack([.032 * k, .285 + .008 * k, .031 - .006 * k ** 2], 1), .0024, 5), DARK); [put(tb([[x, .274, .032], [x + .002, .298, .032]], .0022, 5), DARK) for x in (-.02, 0, .02)]; put(ringy(.040, .245, .009, 28), PINK); a = np.linspace(0, 2 * np.pi, 18, endpoint=False); put(tb(np.stack([-.0145 + .0165 * np.sin(a), 0 * a + .385, .004 + .0165 * np.cos(a)], 1), .004, 6, True), "#ffcf6a", "gold"); put(sphere((-.0145, .385, .024), .009, 8, 6), MINT, "glow")


def pumpkin():
    T, r = "jackolantern", .26; part(T); a = np.linspace(-np.pi / 2, .92, 16); p, t = lathe([*np.c_[np.cos(a) ** .8 * r, r * .80 + np.sin(a) * r * .80], (.10, .30), (0, .25)], 60, 9, .13); put((p, t), ORANGE)
    z = lambda x, y: np.sqrt(max(1 - (x / r) ** 2 - ((y - .80 * r) / (.84 * r)) ** 2, .05)) * r * 1.03
    for s in (1, -1): o = np.array([[s * .15, 1.0], [s * .50, 1.02], [s * .34, 1.32]]) * r; c = o.mean(0); plate(o - c, .05, "#ffe680", "glow", (*c, z(*c)))
    x = np.linspace(-.58, .58, 11); up = np.c_[x, .60 + .7 * x ** 2 + .07 * (np.arange(11) % 2)]; dn = np.c_[x[::-1] * .9, .36 + .95 * x[::-1] ** 2 + .06 * (np.arange(11) % 2)]; m = np.r_[up, dn] * r; p, t = cut(m, .04); p[:, 2] += [z(u, v) - .025 for u, v in p[:, :2]]; put((p, t), "#ffe680", "glow")
    s = np.linspace(0, 1, 40); put(tb(np.stack([.20 + .13 * s, .02 + 0 * s + .03 * np.sin(s * 9) ** 2, .05 + .10 * np.sin(s * 6)], 1), .007, 6), "#58b870"); put(sphere((.32, .035, .06), .055, 12, 8, (1, .25, .8)), "#58d890")
    part(T, "lid", (0, .375, -.10)); a = np.linspace(.78, np.pi / 2, 8); p, t = lathe([(0, .36), *np.c_[np.cos(a) ** .8 * r, r * .80 + np.sin(a) * r * .80 + .006]], 60, 9, .10); put((p, t), "#ffa94c"); put(tb([[0, .40, 0], [.02, .47, 0], [.07, .51, .01]], np.array([.034, .024, .022]), 9), "#4c9a58")
    part(T, "sprite", (0, .25, 0)); c = np.array([0, .27, 0]); put(sphere(c, .062, 18, 12), "#fff0b0", "glow"); k = np.linspace(0, 1, 10); put(tb(c + np.stack([.018 * np.sin(k * 5), .03 + .10 * k, 0 * k], 1), .048 * (1 - k) ** .8 + .001, 12), "#ffc860", "glow"); face(c, .062, 1.1, "#8a3a1c")


def ghost():
    T = "ghosty"; part(T); part(T, "body", (0, 0, 0)); p, t = lathe([(0, -.10), (.13, -.17), (.150, -.165), (.135, -.06), (.125, .03), (.110, .10), (.075, .155), (.03, .178), (0, .18)], 48, 8, .06); put((p, t), "#fbf6ff"); face((0, .055, .002), .120, 1.25, DARK)
    put(sphere((0, -.005, .127), .020, 12, 9, (1, 1.2, .5)), DARK)
    for s in (1, -1): put(sphere((s * .030, .185, .03), .034, 14, 9, (1.2, .8, .5)), PINK); 
    put(sphere((0, .185, .042), .014, 10, 7), MINT, "glow")
    for s, nm in ((1, "armL"), (-1, "armR")): part(T, nm, (s * .115, .0, .03)); put(limb((s * .105, .0, .03), (s * .180, .035, .055), .032, .020), "#fbf6ff")


# ---------------------------------------------------------------- café
def jukebox():
    T, w, h = "jukebox", .60, 1.20; part(T); o = coffin2d(w, h); plate(o, .28, "#4a2c8c"); q = o * [.93, .965] + [0, h * .018]; put(tb(np.c_[q, 0 * q[:, 0] + .142], .022, 9, True), SIL, "mirror"); q = o * [.78, .86] + [0, h * .07]; put(tb(np.c_[q, 0 * q[:, 0] + .148], .016, 8, True), PINK, "glow"); q = o * [.66, .78] + [0, h * .11]; put(tb(np.c_[q, 0 * q[:, 0] + .148], .011, 8, True), MINT, "glow")
    plate(np.array([[-.16, .66], [.16, .66], [.14, .98], [-.14, .98]]), .02, DARK, "shiny", (0, 0, .142)); [put(pill((-.12 + .06 * k, .60, .165), (.022, .016, .018), .4), [PINK, MINT, "#ffe08a", LIL, "#ffffff"][k]) for k in range(5)]; plate(bat2d(.16), .03, "#ffe08a", "glow", (0, 1.08, .165))
    for y in (.24, .31, .38, .45): put(pill((0, y, .152), (.095 + .06 * y, .010, .010), .4), SIL, "gold")
    part(T, "disc", (0, .82, .165)); p, t = turn(lathe([(0, 0), (.115, 0), (.115, .010), (0, .012)], 40)); put((p + [0, .82, .160], t), "#1c1238"); p, t = turn(lathe([(0, 0), (.044, 0), (.044, .004), (0, .005)], 28)); put((p + [0, .82, .172], t), PINK); plate(star2d(.026)[:, :2], .006, "#ffffff", "shiny", (.0, .82, .180)); [put(limb((.075 * np.cos(b), .82 + .075 * np.sin(b), .173), (.100 * np.cos(b), .82 + .100 * np.sin(b), .173), .0022, .0022), LIL) for b in (.4, 1.2, 3.5, 4.3)]
    for k in range(5): part(T, f"bar{k}", (-.10 + .05 * k, .665, .19)); put(pill((-.10 + .05 * k, .69, .19), (.016, .025, .010), .3), [PINK, MINT, "#ffe08a", MINT, PINK][k], "glow")


def cupcake():
    T = "cupcake"; part(T); hollow([(0, 0), (.13, 0), (.13, .012), (.022, .03), (.018, .12), (.13, .14), (.135, .155), (0, .155)], SIL, "mirror"); p, t = lathe([(0, .155), (.072, .155), (.098, .245), (0, .245)], 60, 15, .05); put((p, t), VIO)
    s = np.linspace(0, 1, 90); put(tb(np.stack([.066 * (1 - s) ** .8 * np.sin(s * 17), .262 + .095 * s, .066 * (1 - s) ** .8 * np.cos(s * 17)], 1), .038 * (1 - s * .55), 12), "#8affc0"); g = np.random.default_rng(8); [put(sphere((np.sin(a) * .098 * k, .252 + .075 * (1 - k), np.cos(a) * .098 * k), .0065, 8, 6), [PINK, "#ffe08a", VIO, "#ffffff"][i % 4]) for i, (a, k) in enumerate(zip(g.uniform(0, 6.28, 26), g.uniform(.6, 1, 26)))]
    part(T, "eye", (0, .395, .005)); c = np.array([0, .395, .005]); put(sphere(c, .046, 20, 14), "#ffffff"); put(sphere(c + [0, 0, .022], .030, 16, 11, (1, 1, .9)), PINK); put(sphere(c + [0, 0, .036], .0165, 14, 10), DARK); put(sphere(c + [-.012, .014, .048], .006, 8, 6), "#ffffff", "glow")
    part(T, "shut", (0, .395, .005)); a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 28, endpoint=False), np.linspace(0, np.pi / 2, 9), indexing="ij"); put(inside_out((np.stack([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)], -1).reshape(-1, 3) * .0495 + c, grid_tris(28, 9, True))), "#5ed89c")
    for k in range(5): x = (k - 2) * .36; put(limb(c + np.array([np.sin(x), 0, np.cos(x)]) * .049, c + np.array([np.sin(x) * 1.25, .012, np.cos(x) * 1.25]) * [.05, 1, .05], .0026, .001), DARK)


def shake():
    T, y = "shake", .52; part(T); hollow([(0, 0), (.15, 0), (.15, .015), (.035, .04), (.028, y - .06), (.16, y - .035), (.17, y), (0, y)], SIL, "mirror"); put(ringy(.168, y - .018, .014), PINK); hollow([(0, y), (.075, y), (.078, y + .012), (.025, y + .035), (.03, y + .06), (.090, y + .16), (.118, y + .36), (.108, y + .36), (0, y + .33)], "#ff9ad8", n=44); face((0, y + .225, 0), .102, 1.2, DARK); put(ringy(.114, y + .358, .010), "#fff0fa")
    s = np.linspace(0, 1, 80); put(tb(np.stack([.070 * (1 - s) ** .7 * np.sin(s * 15), y + .375 + .085 * s, .070 * (1 - s) ** .7 * np.cos(s * 15)], 1), .042 * (1 - .5 * s), 12), "#fffaff", "soft"); [put(limb((x, y + .36, .100), (x * 1.1, y + .30 - .03 * k, .116), .015, .018), "#7a3ab0") for k, x in enumerate((-.045, .01, .055))]
    part(T, "straw", (.03, y + .36, -.02)); put(tb([[.03, y + .34, -.02], [.065, y + .60, -.03], [.125, y + .625, -.03]], .012, 9), MINT); part(T, "cherry", (-.01, y + .485, 0)); put(sphere((-.01, y + .490, 0), .032, 16, 11), "#ff2a6c"); [put(sphere((-.01 + s_ * .011, y + .494, .029), .006, 8, 6), "#ffffff") for s_ in (1, -1)]; put(tb([[-.01, y + .515, 0], [.0, y + .55, 0], [.02, y + .57, 0]], .003, 5), "#58b870")


# ---------------------------------------------------------------- ball
def crystal():
    T, y = "crystalball", .60; part(T); hollow([(0, 0), (.15, 0), (.15, .02), (.05, .05), (.032, .12), (.028, .36), (.05, .44), (.115, y - .02), (.105, y), (0, y - .02)], "#5a3ab0"); put(ringy(.112, y - .015, .012), SIL, "mirror"); [put(limb((np.sin(a) * .10, y - .03, np.cos(a) * .10), (np.sin(a) * .135, y + .05, np.cos(a) * .135), .013, .005), SIL, "mirror") for a in np.arange(4) * 1.5708 + .785]
    c = np.array([0, y + .13, 0]); part(T, "mist", tuple(c)); [put(tb(np.stack([np.sin(u) * r, .035 * np.sin(u * 2 + k) + .03 * (k - 1), np.cos(u) * r], 1) + c, .013 * np.sin(np.linspace(.1, 3.04, 26)), 8), [PINK, MINT, LIL][k], "glow") for k, r in enumerate((.095, .075, .10)) for u in [np.linspace(k * 2, k * 2 + 3.6, 26)]]
    for k, (o, col) in enumerate(((heart2d(.055)[::2, :2], PINK), (star2d(.062)[:, :2], "#ffe08a"), (bat2d(.085), MINT))): part(T, f"sign{k}", tuple(c)); plate(o, .024, col, "glow", c)
    part(T, "globe", tuple(c)); put(sphere(c, .150, 40, 26), "#d8c8ff", "glass")


def candles():
    T = "candelabra"; part(T); hollow([(0, 0), (.16, 0), (.15, .025), (.045, .06), (.022, .14), (.020, .62), (.035, .66), (.02, .70), (0, .72)], SIL, "mirror"); X = (-.26, -.13, 0, .13, .26)
    for k, x in enumerate(X):
        y = .90 - .9 * abs(x) * .55 + (.06 if k == 2 else 0); u = np.linspace(0, 1, 16); put(tb(np.stack([x * np.sin(u * np.pi / 2), .66 + (y - .66) * (1 - np.cos(u * np.pi / 2)) - .05 * np.sin(u * np.pi), 0 * u], 1), .012, 8), SIL, "mirror"); put(lathe([(0, y), (.04, y + .01), (.045, y + .025), (0, y + .02)], 24), SIL, "mirror", (x, 0, 0)); put(limb((x, y + .02, 0), (x, y + .15, 0), .019, .017), [PINK, "#f4eaff", LIL, "#f4eaff", PINK][k])
        part(T, f"flame{k}", (x, y + .165, 0)); q = np.linspace(0, 1, 12); put(tb(np.stack([x + 0 * q, y + .165 + .085 * q, 0 * q], 1), .020 * np.sin(np.pi * (q * .92 + .06)) ** .8 * (1.15 - .6 * q), 12), "#ffd880" if k % 2 else MINT, "glow"); part(T)
    plate(bat2d(.13), .02, PINK, "glow", (0, .66, .035))


ROOMS = {"hall": (batty, cofflocker, skull, bell), "lab": (cauldron, plant, plasma, slime), "crypt": (musicbox, spider, jack), "yard": (raven, hand, pumpkin, ghost), "cafe": (jukebox, cupcake, shake), "ball": (crystal, candles)}
if __name__ == "__main__":
    for w in sys.argv[1:] or ROOMS:
        props.THINGS.clear()
        for f in ROOMS[w]:
            f()
        props.export(f"monster-{w}")
