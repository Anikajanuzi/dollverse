"""Regenerates every model and mask:  python3 pipeline/build.py [character] [hair] [garments] [garment-id ...]
Needs numpy, scipy, pillow and the CC0 MakeHuman data folder (see docs/ASSET_PIPELINE.md)."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "assets")


def one(name):
    import garments
    return garments.build(f"{OUT}/garments", [name])


def character():
    import character as c
    return c.build(OUT)


def hair():
    import hair as h
    return h.build(f"{OUT}/hair")


if __name__ == "__main__":
    picked = [a for a in sys.argv[1:] if a not in ("character", "hair", "garments")]
    what = [a for a in sys.argv[1:] if a not in picked] + (["garments"] if picked else []) or ["character", "hair", "garments"]
    for d in ("garments", "hair"):
        os.makedirs(f"{OUT}/{d}", exist_ok=True)
    with ProcessPoolExecutor() as ex:
        jobs = []
        if "character" in what:
            jobs.append(ex.submit(character))
        if "hair" in what:
            jobs.append(ex.submit(hair))
        if "garments" in what:
            import garments
            jobs += [ex.submit(one, n) for n in (picked or garments.G)]
        for j in jobs:
            print(j.result())
