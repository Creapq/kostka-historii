// Data contract for characters (cast.json). Shared by the browser engine and the Node validator.
import { z } from "zod";

const hex = z.string().regex(/^#[0-9a-fA-F]{6}$/, "expected a #rrggbb colour");
export const HAIR_STYLES = ["sidePart", "bob", "long", "ponytail", "tufts", "bun", "curly", "spikyTop", "bald", "beanie", "rainHat", "braid", "capVisor", "beanieHigh", "pigtails", "pigtailsWild", "messy"] as const;

const torso = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal("plain"), color: hex }).strict(),
  z.object({ kind: z.literal("varsity"), color: hex, strip: hex, trim: hex.optional() }).strict(),
  z.object({ kind: z.literal("stripes"), color: hex, color2: hex, bands: z.number().int().min(2).max(12).optional() }).strict(),
  z.object({ kind: z.literal("plaid"), color: hex, color2: hex }).strict(),
  z.object({ kind: z.literal("coat"), color: hex, trim: hex }).strict(),
  z.object({ kind: z.literal("sash"), color: hex, sash: hex, trim: hex.optional() }).strict(), // a coat with a diagonal sash from shoulder to hip
  z.object({ kind: z.literal("apron"), color: hex, apron: hex }).strict(), // a shirt under a full-front apron with straps
]);

export const characterDef = z.object({
  skin: hex,
  /** drawn on the face: moustache and/or glasses (colour) */
  gear: z.object({ icicles: z.boolean().optional(), moustache: hex.optional(), glasses: hex.optional(), lashes: z.boolean().optional(), whistle: hex.optional(), laces: hex.optional(), ink: hex.optional(), scarf: hex.optional(), muffle: hex.optional(), flower: hex.optional(), stain: hex.optional(), /** colour of the irises */ iris: hex.optional(), /** eyes that burn with light */ glowEyes: hex.optional(), /** a long cape that waves behind the back */ cape: hex.optional(), /** a big backpack on the back */ backpack: hex.optional(), /** freckles on the cheeks (colour) */ freckles: hex.optional(), /** dark bags under the eyes (colour; kac 28.12.2026) */ eyeBags: hex.optional(), /** a day of stubble on the jaw (colour) */ stubble: hex.optional(), /** a bow tie under the chin, a little crooked */ bowtie: hex.optional(), /** a cucumber sticking out of the right hip pocket */ pocketCuke: z.boolean().optional(), /** a big patch pocket on the right hip (colour) */ pocket: hex.optional(), /** ogorek (28.12.2026): dark sunglasses over the eyes (lens colour) */ shades: hex.optional(), /** the sunglasses slid down to the tip of the nose, eyes free above them */ shadesLow: z.boolean().optional(), /** bloodshot eyes: pink whites, red rims */ redEyes: z.boolean().optional() }).strict().optional(),
  /** body width multiplier (1 = normal, 1.3 = round) */
  width: z.number().min(0.8).max(1.6).optional(),
  /** not a person: its own head and body on the same rig (avatar/creature.ts); hair and gear are ignored */
  creature: z.enum(["papafritas", "monster", "cucumber", "pizza"]).optional(),
  /** height of the whole figure (1 = adult; a child is about 0.55; a monster about 1.4, the giant potato 3) */
  scale: z.number().min(0.3).max(5).optional(),
  hair: z.object({ style: z.enum(HAIR_STYLES), color: hex, /** a knit hat with a pompom over this hairdo (it stays above the eyes) */ hat: hex.optional() }).strict(),
  outfit: z.object({
    torso,
    sleeves: z.object({ color: hex, length: z.number().min(0).max(1).optional(), cuff: hex.optional() }).strict().optional(),
    legs: z.object({ color: hex, length: z.number().min(0).max(1).optional(), shoes: hex.optional() }).strict(),
  }).strict(),
}).strict();

export const castFile = z.record(z.string().regex(/^[a-z][a-zA-Z0-9_]*$/), characterDef);
export type CharacterDef = z.infer<typeof characterDef>;
export type CastFile = z.infer<typeof castFile>;
