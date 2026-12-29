# Adding clothes, pets and places

Everything a player can pick is described by data. The wardrobe, search, colour filter, saving and surprise outfit read that data, so none of them need changing.

You need Python with `bpy`, `numpy`, `scipy`, `Pillow` and `fonttools`, plus the CC0 MakeHuman data folder for clothes: `export MAKEHUMAN_DATA=<path>/makehuman/data`. Pictures need `npx next dev -p 3100` running in another window.

## A garment
1. **Model it** in one of `pipeline/story_*.py`, as a function under `@garment("your-id")`. Return the list of meshes and a settings dictionary. The helpers are in `pipeline/atelier.py`: `body` for anything that hugs the doll, `skirt`, `hanging` sleeves, `ruffle`, `piping`, `slung` for bags, `sewn` for ornaments. Every part names a fabric (`satin`, `velvet`, `lace`, `sequin`, `denim`, `knit`, `gem`, `gold` and others) and a `zone`, which is the number of the colour it takes.
   - Shapes are cut from the doll's own body, in metres, with the ground at 0 and the waist near 1.09. They follow every pose and body shape without extra work.
   - `clear` keeps a layer off the one below. `hide` lists what the garment covers, so skin and inner layers cannot poke through. The game trims it by itself where the back is cut lower than the front, if there are more than 3.5 cm between the back's edge and any strap above it.
   - The base layer painted on the doll turns into the lining of a dress and copies its colour, so give the chest and the hips at least one opaque part. To check a new piece, `window.lab.probe(shot)` in `/lab` counts base-layer pixels from eight sides; every number should be 0.
   - Hats: set `hat` in the settings to the height above which hair is hidden.
2. **Build it**: `python3 pipeline/build.py your-id`, then `node pipeline/compress.mjs`.
3. **Describe it** in the collection's file, `src/wardrobe/stories/<collection>.json`:

| Field | Meaning |
|---|---|
| `id` | Unique, and never changed afterwards. Saved outfits remember only this |
| `name`, `blurb`, `tags` | Shown to the player and searched |
| `slot` | Where it is worn. It also sets the layer, from `LAYER` in `src/wardrobe/rules.ts` |
| `category` | The drawer it hangs in |
| `zones`, `colors` | A name and a starting colour for each dyeable part, in the order of the zone numbers |
| `patternable` | `false` when fabric patterns would spoil it |
| `needs` | A hint when it wants something under it. What may be layered over what is decided in `src/wardrobe/rules.ts` |

   The model is always `garments/<id>.glb` and the picture `ui/<id>.webp`.
4. **Photograph it**: `node tools/thumbs.mjs your-id`.
5. **Look at it on the doll** at `/lab`, or in the game, in three poses, with long hair and with a coat. Then run `npm test`, which fails when a file, picture or colour is missing.

A new **collection** is a new JSON file with `id`, `name`, `story` and `items`, imported in `src/wardrobe/stories/index.ts`.

Do not add a piece that only changes colours: players can already dye every part.

## A pet
1. Model it in `pipeline/pets.py` as a function in `PETS`. Name the parts that move (`head`, `tail`, `earL`, `wingL` and so on), and set the `neck` and `top` anchors where collars and crowns sit.
2. `python3 pipeline/pets.py your-id`, `node pipeline/compress.mjs`, then `node tools/petthumbs.mjs your-id`.
3. Add it to `src/pets/pets.json`: `id`, `name`, `family`, `called` (its first name), `zones`, `colors`, `about`.

Something for pets to wear goes in `CHARMS`, in both `pipeline/pets.py` and `src/pets/index.ts`.

## A place
See "Adding a room" in [PLAN.md](PLAN.md). `pipeline/places.py` has eight full examples. A room can borrow playthings from another one with `from`.
