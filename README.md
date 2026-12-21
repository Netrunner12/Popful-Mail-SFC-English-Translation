# Popful Mail (SFC) — English Translation

An English fan translation of **Popful Mail** for the Super Famicom (Falcom, Japanese release), distributed as a patch for the original ROM. 

Translation revised by JosepMC. Made with Claude, and meticulously play tested and curated by Netrunner.

<p>
<img src="docs/images/title.png" width="384" alt="Title screen">
<img src="docs/images/intro.png" width="384" alt="Opening dialogue in English">
</p>

**v2.0.1 — complete, with a revised script.** Every message, menu, status screen, map label, shop, the story scroll and the staff credits are in English, set in an original font. JosepMC has played v2.0 through to "THE END", and Netrunner has tested it and checked in-game screenshots of its text. An identical version with an English "Popful Mail" title plate has been created as well.

Version 2.0 is a translation revision by JosepMC, who went through the existing script against the Japanese original, fixing and punching up most of it for accuracy and to give each character a voice of their own. Lines and terms that already worked, like "beastie" and "Blacky-Brand Bombs", were kept. Some names changed along the way: Port Miine is now Port Meene, the Jungle is the Elven Jungle, Geistreis is Geistwraith, Ryuke is Ryuk, and the Dwarf Medicine Man is the Dwarf Peddler. The [v2.0.1 release notes](docs/release_notes/README_v2.0.1.txt) list everything that is new.

This is a new translation of the Super Famicom version. It does not use the script from the English Sega CD release. 

### How the first version was made (v0.x to v1.2.1)

Instructions to Claude were to read over every piece of Japanese text first to gain a deeper understanding of the game's dialog so that each piece of dialog would make sense in the broader context of the entire game, instead of doing a line-by-line translation. I did not ask Claude to modernize or americanize the text, so much of what was in the v1 patch resembled the original Japanese dialog in terms of its expression and how the text flows in line.

Claude spent roughly 4 hours translating and reinserting the text. At this point, v0.06, the game was fully playable. 9 hours were spent over the course of a week playing through the game on a snes9x emulator, the same emulator Claude has in its toolkit. 

Only three or four lines had translation issues, and there were two major bugs found during playtesting where the screen went black and the game could not continue. In a couple of instances, Claude missed areas where Japanese text had not been detected, and therefore was not translated. These were on the world map, and in one instance where text scrolls down the page while a character tells a story about an ancient legend. Claude fixed the bugs, corrected the missing translations, and built new tools to find and detect similar bugs. Claude also built new tools that allowed it to play test the entire game quickly with all main characters.

The majority of the updates and fixes were display related, such as odd line breaks and text centering issues. Claude seemed to struggle the most with these two types of tasks.

Originally, Claude was asked to design something similar to the English version of the logo from other versions of the game for a logo replacement, but the ask was rejected on the basis of copyright. Claude's attempt at making a new one was not very good, so I had ChatGPT make the one that is currently in the logo build.

## Download

Get the patches from the [Releases](../../releases) page. There are two editions:

| Edition | Title screen | Patch |
|---|---|---|
| Standard | original Japanese logo | `popful_mail_en_v2.0.1.bps` / `.ips` |
| English logo | English "POPFUL MAIL" logo | `popful_mail_en_v2.0.1_englishlogo.bps` / `.ips` |

Everything apart from the title logo is identical. Apply **one** of them to the original ROM:

- **ROM:** `Popful Mail (Japan).sfc`, 1 MB, no copier header, CRC32 `88E5BCDF`
- **Result:** 2 MB LoROM. CRC32 `CF6EC933` (standard) or `7457C8BC` (English logo)
- The `.bps` file checks the source ROM before patching and is the one to use. Any BPS patcher works, such as [Floating IPS](https://github.com/Alcaro/Flips) or [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/).

ROMs are not provided here.

<img src="docs/images/title_english_logo.png" width="384" alt="Title screen, English logo edition">

## Screenshots

<p>
<img src="docs/images/town001.png" width="256" alt="Port Meene: a girl comments on Mail">
<img src="docs/images/town002.png" width="256" alt="A locked door">
<img src="docs/images/town003.png" width="256" alt="Port Meene: Nuts Cracker's wanted poster">
</p>
<p>
<img src="docs/images/town004.png" width="256" alt="Port Meene: the Warrior Woman">
<img src="docs/images/jungle001.png" width="256" alt="The Elven Jungle">
<img src="docs/images/caves002.png" width="256" alt="Ancient Caves: the Waterway Man">
</p>
<p>
<img src="docs/images/caves003.png" width="256" alt="Ancient Caves: Gaw and the beasties">
<img src="docs/images/caves006.png" width="256" alt="Ancient Caves: a mysterious voice">
<img src="docs/images/map001.png" width="256" alt="World map: Gades Ruins">
</p>
<p>
<img src="docs/images/map002.png" width="256" alt="World map: Port Meene">
<img src="docs/images/menu001.png" width="256" alt="Status screen: Mail">
<img src="docs/images/menu002.png" width="256" alt="Status screen: Tatto">
</p>
<p>
<img src="docs/images/menu003.png" width="256" alt="Save list">
<img src="docs/images/shop001.png" width="256" alt="Shop menu">
<img src="docs/images/shop002.png" width="256" alt="Buying items">
</p>
<p>
<img src="docs/images/shop003.png" width="256" alt="The beastie healer">
<img src="docs/images/credits001.png" width="256" alt="Staff credits">
</p>

## Building from source

Requirements:

- Python 3 (tested with 3.13), plus `numpy` for the English-logo edition
- [Asar](https://github.com/RPGHacker/asar) 1.91 on your `PATH`, or set `ASAR` to the executable
- your own copy of the ROM, placed at `rom/Popful Mail (Japan).sfc` (or set `PM_ROM`)

```sh
python3 patch/make.py build/popful_mail_en.sfc                    # standard edition
PM_LOGO=en python3 patch/make.py build/popful_mail_en_logo.sfc    # English-logo edition

# patches (.bps and .ips) from original -> built ROM
python3 patch/mkpatch.py "rom/Popful Mail (Japan).sfc" build/popful_mail_en.sfc build/popful_mail_en_v2.0.1
```

The first build also decodes a message index from your ROM into `out/`. The standard build takes about 2 minutes; the English-logo build about 15, because the logo data only fits with the slowest compression setting. Both reproduce the released ROMs byte for byte.

## Repository layout

| Path | Contents |
|---|---|
| `patch/v2_text.tsv` | the v2.0 script: the final text of every message v2.0 changed (2,142). It takes priority over all the files below; edit text here. `script/NOTATION.txt` explains the control codes |
| `script/popful_mail_translation.tsv` | the original v1 script, one row per message (2,425); still used for the messages v2.0 left alone |
| `patch/overrides.tsv`, `condensed.tsv`, `extra_msgs.tsv` | later corrections and re-fits; these take priority over the script |
| `patch/names.tsv`, `substrings.tsv` | speaker labels and text inside shared substrings |
| `patch/engine.asm` | 65816 code: English text engine, centring, the story scroll and other display fixes |
| `patch/*.py` | the build: font, text insertion and pointer rewriting, menus, map labels, credits, title logo |
| `patch/logo_en.npy`, `logo/` | English title logo and the scripts that convert it into the title screen's palette |
| `data/streams.json` | locations of the game's compressed data streams |
| `tools/` | LZ compressor/decompressor, table, disassembler, script and pointer checks |
| `playtest/` | automated play-testing toolkit built for this project (see `playtest/README.md`) |
| `docs/` | release notes for every version and the development log |

To look at the Japanese next to the English, run `python3 tools/side_by_side.py`. It decodes the Japanese from your ROM into `out/side_by_side.tsv`; the Japanese script itself is not stored in this repository.

## Text tables

`tools/text_tables.py` writes seven tables of all the game's text, with the Japanese next to the English, for anyone reviewing or editing the translation.

What you need: Python 3 and your own copy of the ROM, placed at `rom/Popful Mail (Japan).sfc` (1 MB, no copier header, CRC32 `88E5BCDF`) or pointed to with `PM_ROM`. Asar and numpy are not needed. For a spreadsheet as well as CSV files, also install `openpyxl` (`pip install openpyxl`).

```sh
python3 tools/text_tables.py          # Windows: python tools\text_tables.py
```

The first run takes about a minute (it decodes a message index from your ROM); later runs take a few seconds. The tables go to `out/text_tables/`:

| File | Contents |
|---|---|
| `1_world_map.csv` | destination labels on the world map |
| `2_menus.csv` | title screen, save lists, shop menus, status screen, item names, other menu text |
| `3_shops.csv` | what the shopkeepers say |
| `4_dialogue.csv` | every other message box, in story order |
| `5_scrolling_misc.csv` | the Castle Alcazar story scroll and the title logo |
| `6_epilogue.csv` | the ending epilogue |
| `7_credits.csv` | the staff credits |
| `text_tables.xlsx` | the same seven tables as sheets (only with `openpyxl`) |

Columns: ID, Japanese, English, Context (where the text appears), Changes (wording, pause and colour changes made on request; centring and line breaks are not listed). The English is what the build inserts from the current files in this repository, so edits to the script or the correction files show up the next time the tool runs. The Japanese is decoded from your ROM every time and never stored here; `out/` is excluded from Git.

## Notes

- In-game saves carry over between patch versions. Emulator save states made with an older version of the patch can show old text or crash, because they hold the old code in memory.
- Staff names in the credits are romanized from the kanji in the original credits, and match the [SNES credits listed on MobyGames](https://www.mobygames.com/game/160846/popful-mail/credits/). Corrections are welcome — please open an issue.

## License

- Source code (build scripts, tools, assembly, playtest toolkit): [MIT](LICENSE). The snes9x debug patch in `playtest/` follows the snes9x license.
- Translation text, the project's English letter designs, the English logo and the docs: [CC BY-NC 4.0](LICENSE-TRANSLATION.md). This covers only this project's own contributions; nothing here grants rights in Falcom's game. Please don't sell the patch or patched ROMs and carts.

## Credits

Popful Mail Translation Project by Netrunner Creative

- Project direction: Netrunner
- Translation revision (v2.0): JosepMC
- Translation editor (v1): Netrunner
- ROM reverse engineering, original full translation (v1), text insertion, tools and patch creation: Claude (Anthropic)
- English title logo: ChatGPT (OpenAI)

Popful Mail © Nihon Falcom. This is an unofficial fan project, not affiliated with or endorsed by Falcom or any other rights holder.
