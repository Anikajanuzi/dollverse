# What works and what does not

Last checked 28 December 2026.

## Works and is tested
- World selection, two playable worlds, themed loading screens
- Making, renaming, switching and deleting dolls; skin, face, eyes, make-up, hair, body shape, height, fairy ears, face paint
- 41 garments in 9 drawers, layering rules, recolouring, 10 fabric patterns, undo and redo
- Turn, zoom, poses, expressions, twirl, runway walk, transformation, backdrops
- Blinking, breathing, gaze, moving hair and skirts
- Saved outfits, photo album, two collections that unlock
- Saving in the browser; progress kept apart per world
- Accounts, syncing and privacy between players, **tested against local copies of the Supabase services, not yet connected to a live project**
- Mouse, touch and keyboard controls; layouts tested at 1100x700 and 390x780

## Known flaws
- Small gaps show at the armholes of the Rosewood gown when hair does not cover them
- Hair pulled back (prima bun, star ponytail) reads as a smooth cap from the front
- Hands are simple, and fingers do not grip every accessory
- The castle outside the ballroom windows is flat up close
- Tested only on a software renderer; speed on real phones has not been measured

## Not built yet
- Glamour World, Monster Academy, Ocean Kingdom, Galaxy World (shown locked)
- Uploading real clothes: only the database table exists
- Password reset and account deletion screens
- Photo downloads in the hosted preview (they work in the normal build)
