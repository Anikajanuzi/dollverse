# What works and what does not

Last checked 29 December 2026.

## Works and is tested
- World selection, all six worlds playable, themed loading screens. Every world has a large card that leans towards the pointer
- Making, renaming, switching and deleting dolls; skin, face, eyes, make-up, hair, body shape, height, fairy ears, face paint
- **724 things to wear: 689 garments and accessories and 35 hairstyles.** 225 of them belong to the twenty story collections, which hang in every world; none of those is a recolour of another. By drawer: dresses 77, bottoms 56, tops 48, outerwear 51, shoes 54, accessories 160, jewellery 101, bags 47, magic 30, creature 37, glasses 15, piercings 12
- The wardrobe has a drawer for everything, search, collection storybooks, colour dots, hearts, a list of what was worn lately, a surprise outfit button and a start over button
- 25 pets that stand beside the doll, with names, dyeable coats, 8 things to wear, idle movement that can be switched off, and a cuddle. The pet is saved as part of the outfit
- Several piercings can be worn together, layering rules, recolouring, 10 fabric patterns, undo and redo
- Turn, zoom, 21 poses, 15 expressions, twirl, runway walk, transformation
- 40 places, each with its own set and at least two lights (81 lights in all). Enchanted Kingdom: Royal ballroom, Rose garden, Fairy forest, Swan theatre, Princess tower, Underwater palace, Winter village, Magical library, Ballet studio. Fashion District: Style loft, Mega mall, Rooftop party, Design studio, Roller arcade, 2004 bedroom. Glamour World: Dream bedroom, Walk-in closet, Pool terrace, Premiere night, Paris street, Sunny beach, Hollywood dressing room. Monster Academy: Coffin locker hall, Potions lab, Crypt dorm, Graveyard courtyard, Creepy café, Full moon ball. Ocean Kingdom: Castle gates, Clam shell bedroom, Sunken ship, Glowing deep, Coral concert, Mermaid cove. Galaxy World: Star liner deck, Crystal moon garden, Zero gravity disco, Dream pod, Milky Way diner, Constellation hall. The game remembers the room and the light
- Things in the room that answer when touched: kitten, music box, harp and butterflies; puppy, boombox, gumball machine, disco ball and lava lamp; bluebird, singing toadstools, swan and rocking horse; photo booth, fireworks, sewing machine and jukebox; in Glamour World a poodle, a cat, a flamingo and eleven toys; in Monster Academy twenty more, among them a baby bat, a slime, a haunted locker, a cauldron, a snapping plant and a coffin jukebox; in Ocean Kingdom eighteen, among them a baby dolphin, a pufferfish, a baby octopus, a clam choir, a treasure chest and a crab with maracas
- Glamour World: 78 pieces in 6 collections (2 unlock), 3 hairstyles of its own
- Monster Academy: 85 pieces in 7 collections (Phantom Prom unlocks with the first photo), 5 hairstyles, 6 starting dolls. Horns or ears, a tail, fangs and face markings each have a place of their own, so they can be worn together and with everything else
- Ocean Kingdom: 96 pieces in 7 collections (Moon Tide unlocks with the first saved outfit), 5 hairstyles, 6 starting dolls. Six mermaid tails take the place of her legs, and shoes and stockings wait underneath
- Galaxy World: 83 pieces in 7 collections (Little Green Friends unlocks with the first saved outfit), 5 hairstyles, 6 starting dolls, 20 toys and pets that answer a tap. Its hologram fabric is the iridescent pattern under a glow; it does not project real images
- 35 hairstyles, 12 one-tap make-up looks, two-tone eyeshadow, highlighter, coloured lashes, 8 kinds of face paint, two different eyes
- Every world prints its own pattern on its menus and buttons: quilted satin, tartan, polka dots, cobwebs with bats and moons, fish scales with shells and pearls, orbits with little ringed planets
- Blinking, breathing, gaze, moving hair and skirts
- Saved outfits, photo album, collections that unlock
- Saving in the browser; progress kept apart per world
- Accounts, syncing and privacy between players, tested against local copies of the Supabase services. The live project's tables exist and refuse strangers; **signing up on the live project has not been tried yet**
- Guest play without an account; making an account later brings the guest's dolls along
- Clear messages, with a way to retry, when a piece, a world or the graphics card fails
- Mouse, touch and keyboard controls; layouts tested at 1100x700 and 390x780

## Known flaws
- Small gaps show at the armholes of the Rosewood gown when hair does not cover them
- Hair pulled back (prima bun, star ponytail) reads as a smooth cap from the front
- Hands are simple, and fingers do not grip every accessory
- The castle outside the ballroom windows is flat up close
- Tested only on a software renderer; speed on real computers and phones has not been measured
- The hosted preview cannot reach Supabase, so accounts only work on a real web address
- In the new rooms the furniture cannot be used by the doll, and the photo booth's strip shows drawn faces, not your doll
- On a phone a wide gown hides some of the things to touch; the Rooms panel has a button for each
- Mirrors in the closet, the ballet studio and the Hollywood dressing room are painted glass and do not reflect the doll
- Seven of the eight newest places borrow their playthings from other rooms, and the Underwater palace has none yet
- Pets stand beside the doll; they do not walk with the doll on the runway or sit in the doll's arms
- A mermaid tail stands on its fin: she sways and poses in it, but the walk and the runway still use her steps, so the tail stays quite straight
- Snake locks are hair in the shape of small snakes; they sway but do not move by themselves
- Horns and animal ears sit at fixed places on the head, so very big hairstyles and hats can cover them, and tails can pass through wide skirts
- Zero-g waves float, but they are modelled that way and only sway; they can pass through big hats and the bubble helmet
- The eclipse coat cuts into very full skirts; it is made for narrow ones

## Not built yet
- Uploading real clothes: only the database table exists
- Password reset and account deletion screens
- Photo downloads in the hosted preview (they work in the normal build)
