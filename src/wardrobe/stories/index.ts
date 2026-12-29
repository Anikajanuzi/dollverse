import type { Collection, GarmentDef } from "../types";
import sOnceUponADream from "./once-upon-a-dream.json";
import sEnchantedGarden from "./enchanted-garden.json";
import sBalletAcademy from "./ballet-academy.json";
import sUnderTheSea from "./under-the-sea.json";
import sThe2004Closet from "./the-2004-closet.json";
import sHollywoodStarlet from "./hollywood-starlet.json";
import sTeenMovieDiaries from "./teen-movie-diaries.json";
import sRoyalSociety from "./royal-society.json";
import sMidnightMagic from "./midnight-magic.json";
import sDiscoFever from "./disco-fever.json";
import sStrawberryPicnic from "./strawberry-picnic.json";
import sPopStarDiaries from "./pop-star-diaries.json";
import sWinterWonderland from "./winter-wonderland.json";
import sDreamland from "./dreamland.json";
import sSummerInParis from "./summer-in-paris.json";
import sPromNight from "./prom-night.json";
import sMasqueradeBall from "./masquerade-ball.json";
import sStarlightAcademy from "./starlight-academy.json";
import sFairytaleWedding from "./fairytale-wedding.json";
import sSecretGarden from "./secret-garden.json";

/** The story collections: plain data, one file each, at home in the wardrobe of every world.
 *  Add a collection by adding its file here; nothing in the interface needs to change. */
interface Story { id: string; name: string; story: string; items: Omit<GarmentDef, "collection">[] }
const STORIES = [sOnceUponADream, sEnchantedGarden, sBalletAcademy, sUnderTheSea, sThe2004Closet, sHollywoodStarlet, sTeenMovieDiaries, sRoyalSociety, sMidnightMagic, sDiscoFever, sStrawberryPicnic, sPopStarDiaries, sWinterWonderland, sDreamland, sSummerInParis, sPromNight, sMasqueradeBall, sStarlightAcademy, sFairytaleWedding, sSecretGarden] as unknown as Story[];

export const storyCollections: Collection[] = STORIES.map(({ id, name, story }) => ({ id, name, story }));
export const storyGarments: GarmentDef[] = STORIES.flatMap((s) => s.items.map((g) => ({ ...g, collection: s.id })));
