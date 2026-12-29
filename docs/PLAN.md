# Dollverse: technical plan

## Visual direction
The mood board is early-2000s CGI film and fashion-game art: big expressive eyes, glossy hair, saturated sets, soft haze. Every character, garment, set, icon and tune in the game is original.

| World | Doll style | Interface | Lettering | Music |
|---|---|---|---|---|
| Enchanted Kingdom | Soft princess face | Gold scroll frames, satin pink | Cinzel Decorative | Music-box waltz |
| Fashion District | Bigger head, almond eyes, full lips | Chrome frames, glassy blue | Bungee | Bouncy pop |
| Glamour World | A softer half-step towards the District doll: big eyes, big hair | Pink enamel frames, polka dots | Pacifico | Shimmering light pop |
| Monster Academy | Halfway to the District doll, in every skin colour a monster can have | Violet frames, cobwebs, bats and moons | Griffy | Creeping music box |
| Ocean Kingdom | Halfway between the princess and the District doll | Turquoise frames, scallop scales, shells and pearls | Spirax | Slow barcarolle, like a swell |
| Galaxy World | A third of the way to the District doll, with human and starlight skins | Periwinkle frames, orbits and ringed planets | Righteous | Drifting synth |

## Structure
```
pipeline/            Python + Blender: makes every .glb (dolls, hair, clothes, sets)
public/assets/       The generated files the game loads
src/core/            Saved data model and colour palettes
src/engine/          Three.js, no React: doll, animation, fabric, hair, set, film grade
src/universes/       One folder per world, plus registry.ts
src/wardrobe/        Layering rules, search, surprise outfits, and stories/ with the twenty shared collections
src/pets/            The companions and what they can wear
src/view/            Camera and touch/mouse controls (Director), React Three Fiber mount
src/state/           Game store with undo/redo; autosave and sign-in
src/persistence/     Browser storage, Supabase storage, and the merge between them
src/audio/           Synthesised music and effects
src/ui/              Screens and panels
supabase/migrations/ Database schema and privacy rules
tests/               unit, e2e (browser), backend (real Supabase services)
```

## Adding a world
1. Build its rooms (`pipeline/glamour_rooms.py` is the fullest example), its pets and toys (`glamour_props.py`) and garments (`glamour.py`, `glitz.py`). Monster Academy's files start with `monster`, Ocean Kingdom's with `ocean`, Galaxy World's with `galaxy`; `ocean_kit.py` holds the shells and spirals its rooms, toys and clothes share.
   Its pictures come from `node tools/worldart.mjs <world>`: clothes, hair, rooms and the portraits on its card.
2. Create `src/universes/<id>/` exporting a `Universe`: doll style, theme colours, set, backdrops, collections, garments, starter dolls, poses, music.
3. Add it to `UNIVERSES` in `registry.ts`. The engine, wardrobe, saving and interface need no changes. `tests/unit/game.test.ts` checks that no file is missing.

## Adding a room
A world lists its `rooms`; the first is where a doll starts. The Rooms panel, the curtains and saving need no changes.
1. Write a builder in `pipeline/places.py`, add it to `PLACES`, and run `python3 pipeline/places.py <room> 40` (a few minutes, on its own set of files; 6 instead of 40 gives a quick draft). A plaything goes in `pipeline/room_props.py`.
2. Run `node pipeline/compress.mjs`.
3. Describe it in the world's `rooms.ts`: name, floor, things to touch, and one or more lights. Every light needs an id no other room in that world uses, because the saved game remembers only that id.
4. Add its picture, `public/assets/ui/mood-<world>-<first light>.webp`. The unit tests fail while a file is missing.

A room is downloaded only when somebody walks into it.

## Saving
Every change is saved in the browser within half a second, then sent to the account if signed in. Each doll, outfit, photo and world is stored separately with its own time stamp, so two devices merge instead of overwriting each other. Clothes are stored per world on each doll. Deletions are remembered so they are not undone by an old device.

## Database
See `supabase/migrations/0001_dollverse.sql`.

| Table | Holds |
|---|---|
| `profiles` | Settings, last world |
| `characters` | Dolls: look, pose, last outfit in each world |
| `saved_outfits` | Named outfits |
| `universe_progress` | Per world: last doll, backdrop, unlocked collections |
| `photos` + private `photos` bucket | Album |
| `closet_uploads` + private `closet` bucket | Reserved for real-life clothes, unused today |

Row-level security limits every row and file to its owner. Players without an account have no database access.

## Real-life clothes (not started)
Planned path: upload, cut out background, detect category, extract colours and pattern, map onto a garment template, adjust, save. `closet_uploads` has a status for each step and a `geometry_path`, so generated 3D shapes can be added later without changing the table.
