# Pending changes

Items 1-5 below were APPLIED in v0.10 (2026-10-10). Add new items under a new heading.

# Applied in v0.10

## 1. Locked-door text (requested 2026-10-09)
Change every "The door is locked. / Nobody seems to live here." to
"The door is locked. / You can't get in."
Reason: the same message is used in places where "Nobody seems to live here" doesn't fit.
Where: patch/overrides.tsv lines for M0707 and M0113 (both narration, <18:03>/<18:05> indents).
Also check 05#7 substring 0E34 ("The door is locked / and won't open.") for consistency.

## 2. Material Horn line after the golem fight (05#1) — shown to user, awaiting decision
Current in-game (two boxes):
  [Mail] Wait, could you be... / the $2,000,000 bounty, / Material Horn?      (X0003, patch/extra_msgs.tsv line 4)
  is YOUR master?!                                                            (M0076)
JP: ２，０００，０００の マテリアル・ホルンって / あんたの お師匠さまなの？！
Problem: the two boxes don't join into one sentence.
Suggested: X0003 -> "Wait... the $2,000,000 bounty,⏎Material Horn..."  so it reads on into "is YOUR master?!"

## 3. Gaps around highlighted names (requested 2026-10-10)
Example: M0159 (05#3, jungle, Tatto): "Up ahead are the  Ancient / Caves ." — extra gap before
"Ancient" and before the period.
Cause: two letters share one 16x16 cell and a cell has one colour, so a colour switch (« »)
must start a new cell; when the text before it ends on a half-filled cell, the empty half
shows as an extra space.
Fix plan (builder, not engine): when « / » falls on a half cell, drop an adjacent space (the
empty half already looks like a space); for "»." / "»!" etc., rephrase or shift a letter so the
switch lands on a cell boundary. Re-check line wrapping after.
Affected (scan of all messages): M0159, M0581, M0634, M0827, M1973, M2003, plus wrapped
continuation lines such as M0159 "Caves»." — rescan after the fix.

## 4. Tatto-joins conversation, boxes 16-20 all Mail (05#3) — decided 2026-10-10
Boxes 17-20 have no name, and box 20 ("Fine! I'll let the money slide...") reads like a reply to Tatto.
- Add Mail's name at the top of box 19 (M0155 "With you along, he might be easier to catch...").
- Box 20 (M0156): pause at the start, and reword to match 仕方ない (Mail deciding with herself):
  "⏸Oh, what the heck! I'll forget the money... but you're helping me catch Material!" (3 lines)

## 5. Status screen: TATTO doesn't fit the name box (reported 2026-10-10)
"NAME:TATTO" runs past the right edge of the box (the box holds 9 menu-font characters:
"NAME:MAIL" just fits; the Japanese names were 3 characters).
Plan: find whether "NAME:" and the box frame are drawn from the status-screen tilemap or the
text routine, then either widen the box by one tile (preferred, if the frame art allows) or
shorten the label so the longest name (TATTO) fits. Check all three characters on screen.

# Ancient Caves batch (2026-10-11) — RELEASED as v0.11 (build/v011.sfc)
Applied in the preview: Blacky logo (◐◑ + space, new font codes $83/$84); narration centring (⇥ token,
dryrun._centre_narration) — awaiting user OK on the samples; minutes zero-padded (pause $00:8A78,
save list 17#3, title continue list 1A#0); DWARF moved to column $10; M0188 "Follow me!" line;
M0606 "Do you not...⏸ remember me?"; M0614 "I" to line 3; status label WEAPON; beastie shop
"Anything else ya need?" on one line ("That it?" left as is, centred under the item name).
Save file for the dwarf contest: release/dwarf_contest_test.srm (slot 1, Port Miine, flags
$0293=58 $0294=01, 3000 gold, Mail only).
Decided 2026-10-11:
- X0009 (05#6 beastie): APPLIED -> "...Hey! Let me finish / what I was sayin', will ya!"
- M0521 (05#8 Gaw): LEFT AS IS (user: makes sense in context).
- Centring made half-cell accurate (leading space when the letter padding is odd, rounded right)
  — build/test25 = v0.11-preview2 (CRC32 873C4BC0). Also fixed M0405/M0556 ("Got the Pickaxe!",
  "Got the Jail Key!"): their original indent plus the centring indent added up and pushed the
  text right.
- X0014 (pickaxe chest) is only reached from X0012 after its blank line + narration colour, so it
  is green and on row 2 in game; checked by rendering X0012 forced onto the pickaxe branch.
- M0405 "Got the / Pickaxe!": top line moved left one letter. Rule: odd padding rounds right only
  when the line ends in narrow punctuation (. , ! ? '), otherwise left (also moves M0556 "Got the").
- M0556 "Got the / Jail Key!" kept with its top line rounded right (user: bottom line is longer),
  via the per-line marker ⇥+ in overrides.tsv.

# General / Gades Ruins batch (2026-10-13) — RELEASED as v0.12 (build/v012.sfc, CRC32 CA05AE07)
1. Port Miine Nuts Cracker poster: name and $500,000 moved right one letter (poster labels now use
   the same half-cell centring as narration; insert.poster_centre). The half-cell space goes INSIDE the
   label (a label starts a new cell, so a space before it costs a whole cell = 2 letters).
2. M1097 "You were knocked back / by an invisible wall.": bottom line moved left one letter
   (new per-line marker ⇥- = round left; ⇥+ = round right).
3. Status screen equipment label per character: MAIL SWORD, TATTO M.ROD (period glyph sits left, so no
   space after it), GAW ATTACK (engine.asm
   StatusLabel, hooked into 17#3's name drawing); the yellow N (attribute $24 in 01#17) is gone.
4. M1015 (Marvela): "ends" moved to line 2 ("Marvela... your part / ends here.").
5. Status screen name field blanked before each name (cycling with R left TATTO's letters: MAILO,
   GAWTO). StatusLabel draws 5 blanks first. Folded into v0.12 (re-issued 2026-10-13).

# v0.13 (2026-10-14) — Hagel Island crash fix
- Event code stream 1F#27 (loaded at $7E:E000, not a scene) had its own unpatched local message
  starter, so after the Dokken boss the voice message read $7E:0000 and crashed (black screen / hang).
  special.do_1F27 replaces it with JSL MsgStartX. Scan of every stream: no other unpatched starter.
- Verified from the user's snes9x states: 006 (green box) plays through; 008 (pre-boss) fight ->
  voice scene -> next scenes, no crash. Menu black screen mid-fight: not reproduced (12 tries).

# v0.14 (2026-10-16) — Hagel Island text
- M1489 "Just you wait, Nuts / Cracker!!" (comma after wait).
- M1303 Maril: removed the stray space after the pause so line 2 is flush left.

# Castle Alcazar batch (2026-10-16) — build/test32 = v0.15-preview
1. X0031 (17#7, JP ここのカベだけ グラグラしている): "This part of the wall / looks like it could crumble." — awaiting OK.
2. M2017 Ryuke: stray space after the pause removed (line 2 flush left). Scan: no other pause+space line starts.
3. M2042 "A pile of rubble / blocks the way." (was one 32-letter line, overflowing).
4. M2367 "Got the Gold Armor / (Beastie size)!" shown to user.
5. M1631/M1632: "Him", (comma outside the quotes).
6. Material Horn poster: name and $2,000,000 one letter right (insert.POSTER_NUDGE).

# Play-test tool findings (2026-10-16) — in build/test34 = v0.15-preview2 (with the Castle Alcazar batch)
- M1697/M1699 (girl, Gaw branch): "Huh...? What's wrong? Mr. Beastie." ran off the box -> "⏎Mr. Beastie."
- M0271 (Mail breaks the door): line was ~2 letters left; new builder width hint ⟨wN⟩ for lines that continue
  through a jump; whole-cell centring because the jump starts a new cell.
- X0028: "(Rip and Rap are really / that old?!)" stray leading space removed.
- Open: red (‹) text draws mostly dim in some scenes (Marvela M1015, boss arena); check vs original later.
Tool: playtest/ (README.md). Sweeps on test34: static clean; 1746 message runs (582 starts x 3 heroes,
1965 texts seen) clean except the red-text item; 504 exploration runs: no English-only problems;
user states 006/008 x 3 heroes x 3 policies: clean.
- preview3 (build/test35): girl's line restructured per hero (JP どうしたのぉ + name): "Huh...? / What's wrong? I'm fine!" (Mail),
  "What's wrong, / Big Brother Soldi?" (Tatto), "What's wrong, Mr. Beastie?" (Gaw); $2,000,000 back one letter left
  (POSTER_NUDGE now only Material Horn); M0271 line 1 two letters in (⟨w26⟩); shared line 2 "with the pickaxe!!"
  one letter right (⟨w17⟩ in M0276, also moves Tatto's version).
- preview4 (build/test36): "with the pickaxe!!" back to exact centre (6 letters in); user may want one more left.
- preview5 (build/test37): "with the pickaxe!!" 5 letters in (⟨w20⟩): 3/4 under Tatto line 1, 3/3 under Mail.
- preview6 (build/test38): Gaw name tag added to "Who's \"Him\", gaw?" (M1632, free 【+Gaw】).

# OPEN ITEMS (remind the user at each release)
- DONE in v0.17: loose-wall text X0031 -> "This part of the wall / looks weak..." (line 2 centred on line 1, ⇥-).
  17#7 block padded to its released size (build.KEEP_SIZE) so later text and the user's states don't move.
  (old note) Loose-wall text X0031 (17#7, Castle Alcazar): kept "This part of the wall / looks like it could crumble." for now;
  user asked to revisit later. Alternatives offered: "Only this part of the wall / is wobbly." / "This part of the
  wall / feels loose." / "The wall here seems weak. / It might give way." / "This section of wall / wobbles at the
  touch." / "The wall here / is shaky."  (JP: ここのカベだけ グラグラしている)
- Red (‹) text drawn mostly dim in some scenes (Marvela, Dokken): not yet compared with the original in those scenes.

# Rolled into v0.15 (re-issued 2026-10-17, build/v015.sfc = test39)
- M2017 Ryuke split into two boxes: "Sisty... I'm sorry." / (pause) "I dragged you along on my / selfish crusade..."
  New builder token ▽ = box break added in English only (free 20 0C).

# Castle Alcazar story scroll (2026-10-17) — RELEASED as v0.16 (build/v016.sfc = test41)
- The Waterway Man's story of the light goddess (17#7, scrolling text) was still Japanese: the scene's own
  scroll routine ($CC1E-$CC57) reads the Japanese text bytes directly (LDA $D7F5,X) and never goes through
  the message pointers the patch redirects. Its translation (M2118) existed but was never used.
- Fix: engine.asm ScrollLine (copied to $7E:D800 over the unused Japanese text, entered from $CC30)
  draws English lines from $28:D000, two letters per 16x16 cell, keeping the scene's tile bookkeeping.
  Cell pool wrap is handled only after both halves of a cell are staged (first version lost letters:
  "goddess" -> " oddess").
- Text rewritten line by line to follow the original's 38 phrase lines, centred on 30 columns
  (overrides.tsv M2118). Verified in the emulator through the whole cutscene: scroll, return, no crash.
- Toolkit: run-time original-text read monitor, foreign-glyph monitor, static walker scan, and a
  whole-ROM scan for original text missing from the script (playtest/README.md). Whole-ROM scan: nothing
  else untranslated. Removed the PM_TEST_SCROLL stub.
- Play-tester fixes found while sweeping test40/41: stale scene blocks in the base state are refreshed on
  every scene entry (false crash after the Port Miine dwarf contest), nonexistent warp locations detected
  (area 3/8), window must be on screen before text is measured. All were test artefacts, not game bugs.

# Ending batch (2026-10-17) — RELEASED as v0.17 (build/v017.sfc = test50)
- M2303 "Gold Armor!" one letter left (⇥-). M2164 "Geistreis, O sealed god! / The hour of your complete /
  revival is at hand!!" (wording offered, alternatives given). M2049 "My, he's a persistent fellow."
  M2206/M2207 "Maril... She did it to save me...!" / "So I teleported her somewhere safe...".
- Hm -> Hmm everywhere: M0027 M0121 M0409 M0842 M0897 M1063 M1356 M1530 M1748 M1778 M2181 M2411.
- Status screen: LGT SABER (item-name block was full: the empty names now share another name's end byte).
- Credits: DIRECT -> DIRECTION, PRODUCE -> PRODUCTION, built from letters of the original headings
  (N, I from NIHON; O from SCENARIO; T from THANKS) - credits.py retitle().
- Shown, not changed: Siana (M0040-M0043), M2237/M2238. Credits SCENARIO spacing = same as the original.
- FIXED (test43 = v0.17-preview2): black screen before "The End?" - the ending text table (1F#0) was built
  with 14 entries; the original has 15 (0x0E = Blacky's closing laugh M2425). Index 0x0E read past the table,
  the text ran from a garbage address and its tile list overran the IRQ routine the ending copies to $1F20.
  Verified from the user's state 007: "Ha-ha-ha-ha-ha..." -> THE END? -> title.
- preview3 (build/test44): credits headings ART & GRAPHICS and PROGRAMMING. No S, M or G stands apart in any
  original heading, so those are drawn in the headings' style (credits.DRAWN); appended letters are fitted
  row by row so outlines touch like the originals.
- preview4 (build/test47): PROGRAMMING uses PROGRAM's own M twice (credits.FILL_SOURCES); only S and G drawn.
  Decided: "O Geistreis" wording stays; status screen keeps MON CARD (MONSTER CARD runs into DEF).
- preview5 (build/test48): G cut from PROGRAM and S cut from SCENARIO (credits.CUT_SOURCES, per-row cuts with the
  outline closed); no drawn letters left.
- preview6 (build/test49): GRAPHICS keeps the drawn S (user's choice); PROGRAMMING keeps M and G from PROGRAM.
- preview7 (build/test50): SCENARIO names evenly spaced (credits.MOVE: Mizushima row 29->27, Suzuki page 2 row 2->0),
  5 rows apart like every other group; the gap to ART & GRAPHICS is now 14 rows, same as PROGRAMMING -> SCENARIO.
  The post-boss state (release/state_v017p6/POPFUL_MAIL_USA.005) still works (text layout unchanged).

# Green narration check (2026-10-17) — build/test51 = v0.18-preview
- All 59 green boxes rendered and measured (narrshots.py): line 1 against the box centre, other lines against
  line 1. Letters are 8 px and lines move in whole letters, so anything within 4 px is as close as possible.
- Fixed: M0259 (beastie's voice) and M0498 (dried fish): line 2 one letter left (was 7 px right of line 1).
  05#5 block kept at its released size (KEEP_SIZE) so save states keep working.
- Left as decided earlier: M0271/M0276 (pickaxe door), M1097 (invisible wall), X0031 (loose wall).
- preview2 (build/test52): M0654, M1214, M1722, M0280 start on line 2 like the other green boxes (rule: no green
  box starts on the top line; § + leading ⏎ — the auto re-flow dropped the leading ⏎ of M1214). M1722 re-broken
  "You hear something / from up above." X0017 -> "This rock seems loose." (<18:00> keeps the token count).
  Text after these moved a few bytes: save states made with v0.17 need re-patching (C003 / 1F#0 table pointer).

# RELEASED as v1.0 (2026-10-17) — build/v100.sfc = test52
- Save states for v1.0: release/states_v1.0/POPFUL_MAIL_USA.005 (after the final boss) and .003 (credits),
  re-patched from the v0.17 ones (C003 / ending text-table address), verified to reach "Ha-ha-ha-ha-ha...".
- Declined: an alternate patch with the English (Working Designs) title logo - that logo is someone else's artwork.

## v1.0 English-logo edition
- PM_LOGO=en build: original lettering design (patch/logo_en.npy, logo/design.py), original sword emblem. do_logo keeps Mode 7 tiles 0-15, 64, 192 (shared with the title menu BG1 layer). Release: popful_mail_en_v1.0_englishlogo.bps/.ips, CRC 5565BE5B (emblem re-cut from the original with its full outline).
- Logo replaced with the user-supplied English logo (logo/user/ref.png -> logo/user/convert2.py -> patch/logo_en.npy), mapped to the title palette. 1B#5 needs compress_opt(skip_runs=True) to fit (4636/4804); 1B#7 moved to the bank tail. Standard build verified identical to v100.sfc.

## v1.0 refresh (2026-10-18)
- M0112 shop sign: "Closed for Now / ~Off to Port Miine!~" (even lengths, exact centre).
- Monster Card box (13#0 substring 064B + M0723): "Received the Monster Card!" alone on the middle line.
- KEEP_SIZE pads 05#1 and 13#0 so later text blocks keep their v1.0 addresses.
- M0654 (tavern sign narration): removed the leading line break added in the green-box pass. The game enters this message a few bytes early, at a line break + indent kept from the Japanese, so it already starts on line 2; the review renders started at the message itself and showed it on line 1. Scan of every message for a line break hidden before its start: only M0473, M0654, M1785 (narration) and M2045; rendered from the real entry point, all now start on line 2.
- Siana (Jungle village): first talk box 2 ends "counts on him, but..."; box 3 (X0002) "...he ran off from the village all by himself." (was "She ran off..."); second talk opens "Namo's sense of justice is second to none." (was "but more than that, ..."). X0002 was missed by the first extraction pass and translated on its own later, so its unstated subject was guessed wrong, and M0042 was written as if it continued M0041.

# RELEASED as v1.1
- Line breaks: Nuts Cracker's introduction ("Indeed! I am the boss / of the Marionette Gang... / Nuts Cracker!!"),
  the $2,000,000 bounty line, and Material's "Getting old is no fun at all." on one line.

# RELEASED as v1.2 (2026-10-31)
Changes
- 0C#9 shop KEYS screen: a 32x32 tile map whose letter tiles are ASCII - 0x20; the bottom row still had
  ケッテイ / キャンセル, now CONFIRM / CANCEL (special.do_keys).
- Dwarf Medicine Man, beastie shop lines ("Which one ya want, huh?!", "I'll save your progress / for ya.",
  "Hey, welcome! Whaddaya need?" on one line - the JP indent token moved to the end of the line, where it does nothing).
- Heal price boxes (17#4 S1374, M1997) centred, amount in gold; card cash (M1970, M2001) "... / N Gold" centred.
  The number printer drops leading blanks, so a run-time number line is exactly centred for one digit count only.
- New English-only tokens: ⟪ ⟫ (gold on/off, not counted against the Japanese highlight codes) and ⏹ (end of message).
- Gaw's cave (scene 05#8): two scene-code hooks (engine.asm $20:E000, patched into the scene by build.py):
  GawSplit replaces the start of the Gaw talk; M0536 ends with ⏹, the window closes, 180 frames pass
  (JSL $00:E878 = wait A frames), then the talk resumes at M0537, whose address build.py writes into HookPtr0537.
  Mail only: the talk branches on the lead hero and Tatto's branch never reaches M0536. MarilWait puts the same
  wait between "Is she Tatto's girlfriend?" and the Mysterious Voice.
  The resident message starter $7E:B037 ends in RTS; pushing $B01D makes it return to the RTL at $7E:B01E.
- Pauses: M0533, M0534, M0537, M0576 (⏸ = 16 frames, ⏸1 = 32, ⏸2 = 80; they add up when chained).
- Openers "?" / "!" before text replaced: M0904 "Hmm?", M0949 "Huh?!", M1056 "Wha—?!", M1152 "Ah!".

Findings
- The original pause handler ($00:EDCF) skips every pause when the message speed is Fast ($0211 = 0).
- Shop testing: $0925 = shop type (2 beastie, 0 polite; both use 17#4), $0490 = HP, $0206 = Monster Card value.
- Shop message 9 ("[item] will be N gold") is never shown: no code path starts it; buying shows "[item] / That it?".
- Scene 05#8 event zones are 8-byte records [location, x0, x1, y0, y1, 0, handler] read by $7E:B937 with D = $0600.
- Port Miine's map label is ミーネの砦 ("fortress") while all dialogue says ミーネの港 ("port"); left as Port Miine.

Lessons
- A colour change starts a new two-letter block. Text that follows a highlighted run-time number on the same line
  gets a gap whenever the number has an odd length; end the line with the number instead.
- A scene hook that jumps into one branch of a hero-branched talk must check the hero; test every hero.
- Judge pauses in game at Normal speed; the test host runs text at full speed.
- Test saves for a scene: edit the player's own emulator state in place (clear the scene's "seen" bit, re-apply the
  build's scene RAM patches). Desktop snes9x writes version 11 states, the libretro core version 14; the blocks match
  in size except NAM, SRA and the screenshot, but the sound block must stay from the real v11 state.
- Menu text can be a tile map with an ASCII-like tile order; search streams for the word as 16-bit tile words.
- Read map-label graphics directly; don't infer them from dialogue.

Tests before release: static checks identical to v1.0; every message as Mail, Tatto and Gaw (only new flag: the
intended gold "Jungle"); the user's save states as every hero (one crash: Gaw forced as lead in his own scene,
impossible in play, also broken in v1.1); shops (Buy, Cash, Heal, Keys, Save, Speed, both shop types), the Gaw scene
and Maril's rescue as Mail and Tatto played through by hand. The repo build reproduces both release ROMs byte for byte.

# RELEASED as v1.2.1 (2026-10-31)
- Credits: PROGRAMMING and the second SCENARIO name are 永島 純, Jun **Nagashima** (was misread as 水島, Mizushima).
  The 16-px kanji has the dot of 永 on top. All names checked against the SNES credits on MobyGames (kanji and
  readings); every other name matches, including the six readings noted as unconfirmed since v0.6.
- Release: CRC32 1870CA23 (standard), 7C21198B (English logo). The repo build reproduces the standard ROM byte for byte; the English-logo ROM differs from it only in the title logo, as in v1.2.
- New tool tools/text_tables.py: six tables of all game text (Japanese from the user's ROM, English, context,
  requested changes) in out/text_tables/; the Japanese is never stored in the repo.

# v2.0 on the desktop session (2026-11-14 to 11-18), up to v2.0-test2
(Merged from the desktop working copy on 2026-11-23. That session built test2 with its own pipeline:
tools/v2_apply.py + patch/v2_hand.tsv over the v1.2.1 text, and do_157/do_shoplist for the item names.
The recovered source below replaces that pipeline with one file of final strings (patch/v2_text.tsv) and
do_items2f; file names in this section refer to the old pipeline, archived in
popful_mail_v2_backup_2026-11-21.zip. The lessons still apply.)

## Planning: translator revision pass (2026-11-14)
- Measured the new translator's Revision column (text_tables.xlsx) against the boxes before changing anything.
  Box = 30 letters x 4 rows; a speaker header takes row 1 (3 text rows); 1A title-demo windows hold 2 rows.
  A 31st letter wraps by itself onto the next row and pushes the rest of the box down (seen on M0702).
- Item names (15#7) decompress to $7F:6000 and the buffer is exactly full (558 of 558 bytes); live data follows
  it, so any longer name needs the names moved somewhere else (code change), not just a new string.
- Name widths: status screen shows 11 letters (cols 9-19), the shop Buy list cuts names at 10 letters.
  Prices go up to 4 digits for things you can buy (ELIXIR 50000 is 5); price table is in 17#4 at $1174.
- X-messages (extra_msgs.tsv) take their English from that file; an overrides.tsv line for them is ignored.
- Old snes9x states opened mid-shop break once text addresses move; poke the item buffer into a v1.2.1 state
  instead when only the names need checking.
- Shop Buy list (17#4, $7E:2C51, shared by both shop types): window width LDA #$12 / STA $0752 at $7E:2C5E,
  name field LDA #$0A at $7E:2D1F (a longer name is backed over and the price overwrites it). Setting them to
  $13 / $0B gives 11 letters with prices still aligned (tested in the emulator). The width is set in one place
  only. The shop "That it?" confirm and the status screen already copy up to 11 letters (CPY #$0B).
  Other code reading $7F:6000 (bank 00, 17#8) uses that buffer for other data, not item names.
- DONE (for v2.0): item names now read from ROM. special.do_157 writes the name table to $2F:8000 and changes
  every reader (LDA $7F6000,X / $7F6001,X: 3 in 17#3, 5 in 17#4) to that address; 15#7 still gets the frozen
  v1.2.1 names (ITEMS_V121) so the RAM copy looks as before. A read watch on $7F:6000-622D finds no reads once
  the status screen or shop is open (the hits while it opens are the unpacker). ITEMS can now be any length
  (menu font: A-Z, 0-9, space only; small_enc asserts).
- DONE (for v2.0): special.do_shoplist widens the Buy list (19 columns, 11-letter names).
- Tested with every translator name: status (Mail, Tatto), shop list and "That it?" show all 11 letters.
  With the current names, every screen matches v1.2.1 except the one-column-wider list.
- v2.0 Menus sheet applied: all translator item names (Netrunner picks: SML SHIELD, BIG SHIELD, YELLOW ROBE,
  IRON MIRROR), MONST CARD, area names Port Meene / Elven Jungle (title CONTINUE list and save list; the
  world-map bubbles are separate, mapnames.py), beastie "Set the message speed, pal.", controls screen
  DEFENSE (0C#9 tile at $550, C->S; stream still 158/158).
- Save-file area bytes are checksummed: to see other area names in the CONTINUE list, build a test ROM with
  AREAS reordered instead of editing the .srm.
- v2.0 world-map bubbles: Port Meene, Elven Jungle (mapnames.py; new 'E' glyph). 104 of 105 glyph tiles now
  used, 16#4 752/759: a longer map name would need more tiles. No save state reaches the map, so the six
  bubbles were rendered straight from the built ROM (16#4 frames 14-19 + 14#7 tiles) next to v1.2.1's.
- Title-screen intro (1A#0) windows hold 26 letters x 2 rows (special.do_1A0 re-wraps at 26), not the 30 x 3 of
  field boxes: check intro lines at 26. Picks for the translator's intro (applied with the v2.0 dialogue):
  M2376 "I'm pretty handy with a / blade, if I do say so!", M2378 "I'm always
  on the road, / chasing down bounties!", M2381 "I cast my fire and / ice magic...", M2386 "Huh? Wait, where'd
  Gaw go?", M2393 "Been stuck with Mail since / we met in the caves, gaw."
- v2.0 text pipeline: tools/v2_apply.py turns the translator's plain-text revisions into patch/v2_text.tsv,
  keeping every control token (pauses after the same punctuation/word, shouts on the opening exclamation,
  highlights on the same words, <18:xx> per line, [N] -> <19>, mid-box speakers onto "Name:" lines). It must
  read the v1.2.1 text (PM_NO_V2=1), not its own output. patch/v2_hand.tsv overrides it for hero-name joins
  (¦, ⟨w⟩), stray command bytes before a speaker, comic pauses, and the «START» cell gap. Both load after
  extra_msgs.tsv, so they also replace X-messages.
- insert.speaker_call: {[Name]} that differs from the Japanese call target points at that speaker's own
  definition in the stream (M1516 Rap -> Rip).
- Text now fills bank $26 to $26:FF83; insert_all skips $27/$28 (credits, scroll, RAM code) if it grows.
- Blacky's brand mark and opening quote come before M0909's text: its first line has 4 cells less.
- Static check "line N slots" can count the kana-looking argument bytes after <14:..> (M0932 false alarm).
- A speaker change inside a box puts the new name on its own row: two speakers in one box get one line each
  (M0482, M0574, M0923). The emulator sweep finds these as "5 lines in one box"; the text checks do not.
- v2.0 test 2 (939EE0E1): sweep and static checks show nothing new compared with v1.2.1.

# v2.0 recovered from the v2.0-test2 build (2026-11-22)
The v2.0 text work was done on another machine and never committed; only popful_mail_en_v2.0-test2.bps
(CRC32 939EE0E1) survived. Its contents were recovered into this repo so `patch/make.py` reproduces that
ROM byte for byte (not released).
- Text: `patch/v2_text.tsv` holds the final inserted string of every message v2.0 changed (2,136, incl. the
  shop's S-lines); it is applied after the script and all correction files (dryrun.V2), so edit it there.
  Recovered by walking each built block against the v1.2.1 build: the builder emits the Japanese control
  tokens in order, so those anchor the English between them (recovery scripts kept outside the repo).
- Speakers: `{[Name]}` in the English now re-targets a speaker call to that name's definition in the same
  scene (insert.retarget_call); used for M1516 (Rip, not Rap).
- names.tsv: Ryuke -> Ryuk, Ryuke the Warrior -> Ryuk the Warrior, Woman Warrior -> Warrior Woman,
  Dwarf Medicine Man -> Dwarf Peddler, Geistreis (至高神) -> Supreme God Geistwraith.
- Places: Port Miine -> Port Meene and Jungle -> Elven Jungle (save list, title continue list, map labels;
  map font gained an E).
- Item names: full names (SHORT SWORD, LIGHTSABER, BRNZ MIRROR, FIRE LV1...) in a table at $2F:8000 read by
  the status screen (17#3) and the shop (17#4) instead of $7F:6000 (special.do_items2f); the shop's item
  and price columns move one cell right. 15#7 itself is unchanged.
- Monster Card screen title MONST CARD; keys screen DEFENCE -> DEFENSE.
- verify.py flags M0932 (Dwarf Guard) "line 16 slots" - new in v2.0 text, check in game.
- The shop's save list has its own copy of the area names (17#4 messages M2010-M2016), separate from
  special.AREAS (status load list, title Continue list): rename places in both. Checked with real saves made in
  the emulator (shop Opts -> Save; poke $0200 = area before saving to fake another area).
- The two shopkeepers have separate save prompts: M1978 (polite) and M2008 (beastie). Both say "File N" now.
- Dashes (2026-11-24): the translator writes "--" for an em dash. It is drawn as one unbroken two-cell bar,
  '◖◗' (font codes $85/$86, built like Blacky's old mark $83/$84; the engine treats every byte except $20
  and $21 as a glyph). Real hyphens stay '-'. tools/verify.py now accepts $80-$86 as English glyphs.
  All 66 lines fit; only M0769 needed a new break. Sweep and static checks match the build before.
- Dash spacing: letters start at the left edge of their 8-px cell, so a bar ending at x=14 left 3 px before
  it and 2 px after. Now x=1..13 (3 px both sides). But ! l i I 1 . , ' ; : start 1-2 px into their cell, so
  after a 13-px dash the gap looked too wide. insert.enc_text swaps in a 1-px-longer right half ($84, free
  since Blacky's mark was dropped) before those letters (DASH_NARROW). Judge glyph spacing by the next
  glyph's left edge, not just the cell.
- Centring rule (user, 2026-11-28): centre a line against the lines above and below it, not the box edges.
  Box edges are used only to centre the whole block of lines as one unit. M0259 line 1 sat 4 letters in from
  line 2 on the left and 2 on the right; ⇥- (round left) made it 3 and 3.
- M0654 regression (found by the user in the 24c playtest): on 11-23 I added a line break after 【NARR】 so the
  tavern sign "starts on line 2", judging from a render that started at the message ID. The game enters 3 bytes
  earlier, at a break + indent kept from the JP (see the v1.0 refresh note above), so the sign started on row 3
  and "Exchange." spilled into a second, white box. Repeat of the v1.0 mistake. rowcheck flagged it (5 rows) and
  I wrongly filed the flag as pre-existing. Rules: rowcheck must show only M2118 (the intro scroll); any other
  flag is a bug. Preview narration from the rowcheck entry address (@23C333 for M0654), not the message ID.
- Per-message speaker label: 〔=Name〕 in the English overrides names.tsv for that one label (names.tsv is keyed by the JP label, so 女 is 'Woman' everywhere). Used for Maril's 'Girl' scene (M0558-M0569). A check before adding it: only M0678 had an English 〔〕 that differed from names.tsv (old 'Ryuke' spelling), so plain 〔〕 text stays ignored.
- {[=Name]} prints a speaker name inline instead of calling the scene's shared definition (20 0E -> 20 12 name 20). Used for M0031 'Nuts Cracker'; M0027 uses 〔=Mysterious Man〕. In this scene the JP tags both Namo and Nuts Cracker as 男 (Man).
- Preview entry addresses move whenever earlier text in the bank changes size: M0654's real start was @23C333, now @23C33B (always M0654 - 3). Recompute from build/*.msgs.json before each preview; a stale address renders black.

## Real in-game screens and warping (2026-12-04)
- The user wants real screens, not text injected into another scene: mock-ups did not always match the game. Use
  `playtest/scenes.py call AREA HERO OUTDIR IDS` for previews from now on.
- Door routine $00:C135 (A = y, Y = x, X = location, $8A = 8) moves the hero anywhere in an area and loads graphics and
  camera properly. Poking the position leaves the camera behind. For the location already loaded: set $020A to $FE first.
- Scene header at $7E:C000: $C003 text table, $C005 its bank, $C006 trigger zones (8 bytes: location, x0, x1, y0, y1, flag,
  handler; bit 7 ends the list). $0695 <> 0 switches the zones off. To start any message: put its address in
  $0734-$0736 and JSR $B03B from a zone handler (what GawSplit does too).
- Story switches are bits of $0293-$02B1; $02B3-$02B5 belong to the current scene only. Gold is $0204/5 (16 bits);
  $0206/7 is the Monster Card value, the number on the status bar.
- Never poke a whole save block ($0200-$05D4) from another area: it also holds the scene tables and objects and scrambles
  the graphics. Only $0200-$0209, $0293-$02B1 and $02B6-$0363.
- In-game save: 4 slots of $800 bytes, each stored twice $400 apart: $0200-$05D4 and a 16-bit sum.
  A generated save placed in Castle Alcazar part 4 (17#8) by the first door resets the game; the Japanese ROM does the same.
- Text speed Fast ($0211 = 0) draws a box at once. The frame opens about 50 frames before the first letter: wait for
  the text pointer to move before taking the picture.
- Some talks start 1-6 bytes before the message ID (M0284, M0654, M0930, M1119, M1161, M1383, M1697, M2118): start
  those from the scene's table entry.

## Bug testing by play (2026-12-04)
- `playtest/play.py`: `triggers` walks into every trigger zone of every area as each hero and plays at random
  (English, then a Japanese replay of anything that fails); `shops` runs every shop as each hero from the five save
  files (buy, cash, heal, save, reload); `boot` checks power-on, title and file load. A per-job time limit restarts
  a stuck worker (the plain multiprocessing pool hung after many runs). Use 2 workers: the PC crashes under load.
- Watch rules: crash = code outside ROM/known RAM code; black 600 frames; frozen 1500 frames (try START/B/A first, PAUSE
  is not a freeze); reset = story switches cleared (not right after power-on: RAM is junk then).
- `playtest/readbox.py` reads the letters in a picture's window (font grid x = 9 + 8k, y = 25 + 16r) and checks
  them against the script: 40 of 8,028 gallery pictures showed another branch of the labelled message.
- Results: messages 1,719 runs, 0 crashes; shops 60 runs clean; boot clean; triggers 1,431 runs, 31 problems,
  all also failing on JP except one.
- Gades 13#4 location 3, zones 10/11 (floor strips) -> location 7 (13#8): EN 4 of 8 seeds reset/crash, JP 0 of 8.
  Both ROMs run the same bad path first: 13#8 code at $7E:CC56 jumps into the 13#9 loop at $BB1C, whose RTS
  returns to $7E:8253 (zeros, BRK). So the warped state is already broken in both; the EN-only crash comes later
  and is most likely luck of RAM layout. Not proved: reaching that room from a real save is the open check.
  Warp-test failures need a JP replay before they count, and even then a real-save check.
- Explore warp locations past each area's real count load stray scenes: counts are 2,4,8,8,7,8.
- Half-space after hero names (fixed 2026-12-05): a ¦ join is a jump target, so it starts a new 2-letter tile. Mail's and
  Tatto's versions jump there; an odd-length name ("Tatto", "Miss Mail") left half a tile blank ("Tatto , look out!!").
  Gaw's version is last and runs straight on, so it never showed. Fix: copy the ending into each version and put ¦ just
  before the end code. Moving the comma into the names only shifts the gap to another hero. Found by scanning every
  gallery picture with readbox for "letter, space, punctuation".
- Gallery filing (2026-12-05): scenes.py tours sometimes file a box under the talk that started it (one message early or
  late, or a story-branch twin). gallery.py now reads each picture and files it under the message whose text it shows
  (whole-line matches count double: "Miss Rip..." is M1906, not M1902's "Miss Rip!"), and drops frames with no text box.
  690 pictures moved, 116 empty frames dropped; 9 messages lost a picture that never showed them (M0296 M0334 M0657
  M0689 M0698 M0708 M0723 M1213 M2250). `--all` keeps the old filing.
- Branch parts (2026-12-12, found by the user on M1698): some ids are only a branch of an earlier message (<10> hero, <14>/<1C>
  story test). Called up on their own they give a box no player sees (", / Big Bro Soldy!") or the wrong hero in the lead.
  `playtest/branches.py` finds them, films them from the parent's start with the right hero; gallery.py leaves the bad ones
  out (163) and also files a parent's picture under the branch that ends it. 2,296 of 2,297 messages have a picture
  (M0723 has no text).
- X0032 (user, 2026-12-12): "Ah! Thank you, Mail!!" on one line. The space sits inside each hero's version: "Ah! Thank you," is
  14 letters, so the branch starts on a full tile.
- Gades 13#4 -> 13#8 crash settled (2026-12-12): not the translation. From a real save (Gades .srm slot 4, unmodified ROMs) the
  door at the save spot leads straight into 13#8: 12 of 12 one-minute random runs clean in EN and JP, with the same path.
  The floor events (zones 10/11) forced from that save fail on the same seeds at the same frame in EN and JP (5 of 24 each).
  The EN-only crashes came from warping on top of the shared world state. Settle a warp failure from a loaded save, not a warp.
- Test patch popful_mail_en_v2.0-wip-2026-12-12 (CRC 6699A6FA): half-space fix and X0032.

# After-boss save, and colour filter in the picture index (2026-12-12)
- A battery save CAN start the ending: 17#8 location 3 at (80,89) (castle wall, Mail beside Material). The talk (M2200...) is a
  walk-in zone (x 84-85) that runs once, guarded by $02A2 bit $20. Made from the user's post-boss snapshot .005: clear that bit in the
  $0200-$05D4 block and write it to all four slots. Step right to start. Played to the end: talk, epilogue, credits, THE END?, title.
  A battery save holds no scene code or text, so unlike a snapshot it does not go stale when text moves.
- Saving further right (x 97) fails: Mail drops off the wall and is stuck.
- gallery.py: "Text colour" filter. Colour comes from letters matched in the pictures (readbox.colours, two letters or more, so scenery
  behind the box does not count) plus the script's own marks (a red line of dots has no letters to match). 63 green, 142 red.
- Talking to Material from the after-boss save (step left onto him, press Up) gives Belcrift's speech M2149. Not a text bug: the
  Japanese ROM does the same with the same save. He has no talk of his own there, so the game plays the scene's first text. Coming
  from the right, the ending talk (x 84-85) starts before Mail reaches him (x 76); the save puts Mail past it. Not checked: whether
  a normal playthrough can reach him from the left first.
- Red text checked there against the original: same colour, (224,0,0), in both. Thin English letters only look dimmer when shrunk.

# v2.0 released 2026-12-12 (tag v2.0 = 8d6303a on main; the README credits change came right after it)
- Standard 6699A6FA (same ROM as wip-2026-12-12), English logo FCA1733A (differs only in the title logo data and checksum).
  Files in build/release-v2.0; finish.py STD LOGO remakes the patches and updates the CRCs in README and notes if a ROM changes.
- README, release notes and README pictures updated for v2.0 (pictures from this build). v1.x battery saves load in v2.0.
- World-map name bubble seen live for the first time: SELECT, move to another place, START. It opens empty for an instant, as in the JP.
- English logo: the O of POPFUL was a white ring over a U (from the Japanese logo's small circle) and read as an eyeball. Now a closed O:
  logo/close_o.py (run after convert.py; a second run changes nothing). Right side from the user's own pixel drawing, shading added
  to match the other letters; the second P's left edge and the gold point between them moved to make room. D4C1FCF6 was the old logo.
- Reading a pasted screenshot back to pixels: check for a border first. A 2-px white edge made every column read one off.
- Gades with the story flags all zero (test save): dwarf in the gem's place and the guard's "strict orders" line (M0932) are the same in JP.
  The green knights' hands are background art and never move; the flying green enemies there need later story flags.
- M1885 (translator, 2026-12-21): the Japanese has a Gaw portrait code AND Rap's name call before a line break, so the box showed
  "Gaw" and "Rap" tags, an empty row and the line on row 4 (the original bytes do the same). New notation 【-】 takes the place of a
  Japanese aligned code and writes nothing (insert.en_tokens / emit_message); used once, for M1885's 20 0A. The ⏎ is free and was just dropped.
- M0934/M0935 (user, 2026-12-21): M0934 is also shown on its own (guard never turned you away), so its leading space showed.
  Space removed; M0935 now ends "away earlier." (13 letters, odd), and the jump into M0934 starts a new tile, so the empty
  half-tile is the space between "earlier." and "Watch".
- Logo touch-ups for v2.0.1 (user, 2026-12-21): close_o.py POLISH table. The O's top right ran straight down at column 65 for
  rows 27-30 before stepping out to 67: that straight run read as a dent; now 65, 65, 66, 66, 67. The lower left (rows 37-48,
  old U) had a 2-4 px dark band and stray orange/gold/rim pixels: now one EDGE pixel like the upper left. The hole's left side
  had two lines (EDGE outside RIM): now one EDGE line. The P-F gold point is one shade lighter, all tan. convert.py needs scipy
  (not installed here), so the table was checked against the saved logo_en.npy instead of a run from the source picture.
