# From a feel to design features

People describe a feel in adjectives, a reference, or a field ("something for a design studio"). Use these bundles as a first guess, then correct from the person's reaction to the first render. Each bundle names the nearest existing design to read.

| Feel | Structure | Name and header | Type | Colour | Shapes and spacing | Photo | Nearest design |
|---|---|---|---|---|---|---|---|
| **Calm, editorial** | one wide column or a narrow side column; generous margins (14 mm) | upright serif display, large, left; contact in one muted line | serif display + the text serif; small caps for labels; narrow measure | warm off-white paper, ink with a trace of the accent hue, one muted accent | hairline rules, no boxes, 4 to 5 mm between blocks | small and round, or none | newspaper (`news.css`), with fewer rules |
| **Technical, precise** | a framed grid, columns divided by rules; a band of figures | tight two-line name, mono for dates and contact | a clean sans or serif + a mono for metadata | cool paper, one saturated blue or teal, ink with a blue cast | 1 pt frame lines, dashed separators, square corners, dense (2 to 3 mm) | small round, in the profile box | blueprint (`designs.css`) |
| **Warm, personal** | head with a large photo; jobs in the main column; side column for the rest | greeting line, name in a friendly display face or lettering | a rounded sans for headings + a serif for text | cream or peach paper, two or three soft accents, never neon | rounded corners, a soft shadow on the photo, tape or underline decoration | large, tilted, framed | scrapbook (`scrapbook.py`) |
| **Playful, creative** | an asymmetric head, a side column, pieces that overlap a little | hand-lettered name, multicolour allowed (`colors=[…]`) | a display face with character + mono for details | paper with a tint, three to five accents, all text-safe | wavy underlines, stickers, diamonds, tilted photo | polaroid or sticker | scrapbook |
| **Bold, poster-like** | a very large name across the top; the rest in a strict grid | name at 40 to 60 pt in a heavy condensed face | one heavy display face + a plain text face | high contrast: ink and one loud accent on white or cream | thick rules (3 to 4 pt), big numerals for figures, little decoration | none or cropped hard | newspaper nameplate (`news.css`) |
| **Corporate, conservative** | one or two columns, conventional order, headings left | name in the text serif, bold | one serif or sans throughout | white paper, ink, one navy or grey accent | thin rules, no decoration, 12 mm margins | none or small | plain (`cv.css`) with an accent |
| **Minimal** | one column, nothing but text | name only, no kicker, contact in one line | the text face at two sizes | white, ink, no accent or one for links | no rules; whitespace separates blocks | none | plain without the rules |
| **Friendly, cards** | stacked cards, one per job, a row of figures on top | upright name in a header card | a serif display + the text serif | cream paper, one deep accent from `palette.py`, white cards | 4 mm between cards, 5.5 mm inside, tinted card headers | round in the header card | cards (`designs.css`) |

## Reading a reference the person shows

Write down what you see, in this order, then confirm it with them before building: the page structure (columns, where the name sits); the type (serif or sans, weights, case, size jumps); the colours (paper, ink, accent: sample them, then run `palette.py` to get text-safe versions); the shapes (rules, boxes, radii); the density; what is decoration. Reproduce the feel with your own forms. Do not copy the artwork, a logo, an illustration or a proprietary font.

## Colour from a paper colour

Start from the paper: cream (`#f7f2e4`), tan (`#e9dcc3`), white, a cool grey, a dark. Run `palette.py --paper "#…"`; it asks Colormind and The Color API for colours that go with it and shows each made text-safe. Take the hue family, not the exact value: Colormind's default model tends toward greens and olives on cream, its `ui` model toward rose and plum, The Color API's complement and triad schemes toward blues and lilacs. Pick the family that fits the feel (warm paper with a deep plum, a cool paper with cobalt, cream with terracotta), set the accent so it reaches 4.5:1 or better on the paper, the card and its own soft tint, and keep the ink and muted ink in the same hue family at low chroma.

## When the feel and the fit disagree

An airy feel costs lines: a 14 mm margin and 4 mm between cards hold roughly one bullet less per page than a dense page. Say so in numbers ("this spacing fits three bullets fewer on page 1") and let the person choose between the spacing and the bullets. Do not shrink type below 8 pt to win the space back.
