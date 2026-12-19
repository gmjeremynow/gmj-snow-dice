const MODULE_ID = "gmj-snow-dice";
const SYSTEM = { id: MODULE_ID, name: "GM Jeremy's Snow Dice" };
const FACES = `modules/${MODULE_ID}/faces`;

/*
 * Snowman and snowflake dice. Each face is its own image (tools/build_faces.py):
 * a winter night sky fading from navy to icy blue, falling snow, a frosted
 * double bezel and a large frosted snowflake (six designs) behind a centred
 * white number. The highest face of each die shows a snowman instead of the
 * number. Frosty white edges. The Dice So Nice! glitter texture is layered
 * under the faces, so with realistic lighting on, its bump map adds a frosty glint.
 * The d4 uses white text numbers over a matching snowflake texture.
 */
const DICE = {
  d6:   { labels: ["1", "2", "3", "4", "5", "6"], color: "snow" },
  d8:   { labels: ["1", "2", "3", "4", "5", "6", "7", "8"], color: "snow" },
  d10:  { labels: ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"], color: "snow" },
  d12:  { labels: ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"], color: "snow" },
  d20:  { labels: Array.from({ length: 20 }, (_, i) => String(i + 1)), color: "snow" },
  d100: { labels: ["10", "20", "30", "40", "50", "60", "70", "80", "90", "00"], color: "snow" }
};
const COLORS = { snow: "#2a4f8c" };

Hooks.once("diceSoNiceReady", async (dice3d) => {
  dice3d.addSystem(SYSTEM, "default");

  const base = {
    category: "GM Jeremy's Snow Dice",
    foreground: "#ffffff",
    outline: "#0a1638",
    edge: "#dceaf6",
    material: "plastic",
    visibility: "hidden"
  };
  for (const [key, hex] of Object.entries(COLORS)) {
    dice3d.addColorset({ ...base, name: `${MODULE_ID}-${key}`, description: "Snow Faces",
      background: hex, texture: "glitter" }, "default");
  }

  await dice3d.addTexture(`${MODULE_ID}-d4`, {
    name: "Snow d4 Pattern",
    composite: "source-over",
    source: `modules/${MODULE_ID}/textures/d4-pattern.png`,
    bump: "",
    material: "plastic"
  });
  dice3d.addColorset({ ...base, name: `${MODULE_ID}-d4`, description: "Snow d4",
    background: COLORS.snow, texture: `${MODULE_ID}-d4` }, "default");

  await dice3d.addDicePreset({ type: "d4", labels: ["1", "2", "3", "4"], system: SYSTEM.id, colorset: `${MODULE_ID}-d4` });
  for (const [type, { labels, color }] of Object.entries(DICE)) {
    await dice3d.addDicePreset({
      type,
      labels: labels.map(l => `${FACES}/${type}/${l}.png`),
      system: SYSTEM.id,
      colorset: `${MODULE_ID}-${color}`
    });
  }
});
