# Macondo

[中文](README.md)

Macondo, the town of Gabriel García Márquez's *One Hundred Years of Solitude*, built in Minecraft Java 1.21.11. The hundred years stand side by side: walk from east to west and it is dawn at the river, noon in the plaza, evening at the station, and further west the rain that lasted more than four years.

![The plaza](docs/plaza.jpg)

More than eight hundred people answer when you speak to them, nearly every house with a door can be entered, over thirty thousand pieces of furniture and odds and ends stand about, and eight little gold fishes are hidden. Dialogue, menus and item names are in Chinese, English and Spanish.

## Just play

Take one of these from [Releases](../../releases/latest); what is inside is the same:

- **Macondo-Launcher-1.0.1-windows.zip**: for Windows. Unpack it, double-click `双击安装 INSTALL.bat`, choose your game folder. It makes a new version called Macondo Launcher and touches no other. You need a Minecraft 1.21.11 that starts.
- **Macondo-Launcher-1.0.1.mrpack**: a modpack for launchers such as Prism or the Modrinth App.

HMCL: if there is no Go to Macondo on the title screen, switch on the isolation of this version in its settings.

Start it and click Go to Macondo. The game starts in English; the globe on the title screen changes the language. Give the game 4 GB of memory or more; if it is slow, switch the shaders off in the video settings.

## Only one part of it

These are in Releases too:

| File | What it is | What it needs |
|---|---|---|
| `Macondo-map.zip` | the world, for `saves` | `macondo-1.1.1.jar`. Without it all furniture and people are lost as soon as the world is saved |
| `macondo-1.1.1.jar` | mod: over four hundred pieces of furniture, the people, music, the sky, three languages. Works without the map too | Fabric, [Fabric API](https://modrinth.com/mod/fabric-api). Together with Sodium it needs the next one as well, or furniture and people are not drawn |
| `macondo-launcher-1.0.1.jar` | mod: a title screen that leads to Macondo and a pause menu with the settings and the way out, **no single player, multiplayer or LAN any more**, the map inside, and the furniture drawn by Sodium and Iris | the mod above, [Sodium](https://modrinth.com/mod/sodium), [Iris](https://modrinth.com/mod/iris) |
| `Macondo-Light-1.2.zip` | shaders: water, shafts of light, bounced light, low mist | Iris or OptiFine |
| `Better-Bushy-Leaves-5.0-fixed-1.21.11.zip` | resource pack: bushy leaves [by dronko](https://modrinth.com/resourcepack/MRGNnVDf), MIT licence, one file mended for 1.21.11 | |

The main resource pack is [JICKLUS](https://modrinth.com/resourcepack/jicklus) by Jack. It may not be passed on, so please fetch it from its page.

With OptiFine: into the `mods` of a Fabric 1.21.11 put Fabric API, OptiFine's jar, [OptiFabric, the 1.21.x branch](https://github.com/Kynarain/OptiFabric-Reforged/tree/1.21.x) (`OptiFabric-2.2.16+mc1.21.11.jar`) and `macondo-1.1.1.jar`, and the map into `saves`. Leave `macondo-launcher` out.

## Change it

The town is built by programs, and this repository is those programs: `macondo` (the generator), `mod` and `launcher` (Java), `shader`, `film` (the camera of the trailer). How to build everything is in [BUILD.txt](BUILD.txt), in Chinese. It needs Windows.

## Plainly said

- **Authors**: Excels1or and Claude. Claude is an AI; it wrote the code, the map, the texts and the music.
- What the novel does not say (shop names, signs, what passers-by talk about) is mostly made up. No native speaker has read the English or the Spanish: corrections are welcome as issues.
- The twenty-five lines marked `*` are García Márquez's own. The book "Sources" in the bookshop in town says where each comes from; the list is in [macondo/quotes.py](macondo/quotes.py).
- Made for one player. Nobody has tried it with more.

## Licences

- Code: [MIT](LICENSE).
- Map, texts, music, models, textures, sounds: [CC BY 4.0](LICENSE-CONTENT.md). Please credit Excels1or and Claude.
- García Márquez's twenty-five sentences are **not covered**; the rights belong to his heirs.
- Macondo Light is a changed version of Complementary Shaders 4.7.2 by EminGT, based on BSL Shaders by Capt Tatsu, passed on under the Complementary Agreement 1.3. If it causes problems, turn to us, not to the original author.
- The resource pack in the pictures is JICKLUS by Jack.

NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.
