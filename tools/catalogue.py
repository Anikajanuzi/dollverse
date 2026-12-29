"""Turns the hand-written lists in tools/catalogue/*.txt into src/wardrobe/stories/*.json.
A list starts with  # id | Name | Story  and then has one garment per line:
id | Name | slot | category | blurb | zone, zone, zone | #colour #colour #colour | options   (options: plain, pattern=plaid, tags=a+b, needs=...)"""
import glob, json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
for f in sorted(glob.glob(f"{R}/tools/catalogue/*.txt")):
    out = None
    def save():
        if out: json.dump(out, open(f"{R}/src/wardrobe/stories/{out['id']}.json", "w"), ensure_ascii=False, indent=1); print(out["id"], len(out["items"]))
    for ln in open(f, encoding="utf8"):
        ln = ln.strip()
        if not ln: continue
        c = [x.strip() for x in ln.lstrip("# ").split("|")] if ln[0] == "#" else [x.strip() for x in ln.split("|")]
        if ln[0] == "#": save(); out = {"id": c[0], "name": c[1], "story": c[2], "items": []}; continue
        g = {"id": c[0], "name": c[1], "slot": c[2], "category": c[3], "blurb": c[4], "zones": [z.strip() for z in c[5].split(",")], "colors": c[6].split()}
        assert len(g["zones"]) == len(g["colors"]), ln
        for o in (c[7].split(",") if len(c) > 7 and c[7] else []):
            k, _, v = o.strip().partition("="); g.update({"plain": {"patternable": False}, "pattern": {"pattern": v}, "tags": {"tags": v.split("+")}, "needs": {"needs": v}}[k])
        out["items"].append(g)
    save()
