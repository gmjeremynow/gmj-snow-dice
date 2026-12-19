# GM Jeremy's Snow Dice

Snowman and snowflake dice for [Dice So Nice!](https://foundryvtt.com/packages/dice-so-nice) in Foundry VTT.

- Every face is a winter night sky fading from deep navy to icy blue, with falling snow and a few twinkles.
- A large frosted snowflake sits behind each white number. There are six different snowflake designs, so neighboring numbers don't repeat.
- A **snowman** in a top hat and red scarf takes the place of the highest number on each die (6, 8, 10, 12, 20 and 00). A snowman face is still the highest result. The d4 shows a snowflake instead, because Dice So Nice! draws its numbers itself.
- Frosty white edges and bezels. Dice So Nice!'s glitter texture sits under the faces, so with realistic lighting turned on the dice catch a frosty glint.

## Using them

Open the Dice So Nice! settings and choose **GM Jeremy's Snow Dice** under Dice Presets (Faces). To use them for only some dice, tick "Enable Extra Dice Customization", click a die, and set its preset there.

## Requirements

- Foundry VTT v12 or later (verified on v14)
- Dice So Nice!

## Editing

Faces are drawn by `tools/build_faces.py` (Python with numpy and Pillow): run `python3 tools/build_faces.py .` from the module folder. `tools/render_dice.py` and `tools/render_d4.py` make quick previews.
