# Averoth BR 1.1.15

The Optional Visuals pack restores the original BR bitmap font for standard text, including item tooltips. Enable Optional Visuals to use the font. If another enabled pack also supplies the standard font, Minecraft uses the one with higher priority. The build uses separators supported by the BR font in item tooltips, guides, and scripted text. The Accessory Bag uses commas between its slots. Translated letters and custom HUD icons are preserved. All three pack names display 1.1.15.

Built from the uploaded HUD v5 BR Only archive, whose BR manifests were at 1.1.9. See `tools/build-hud-v5.py` for the reproducible patch. Pass the reassembled original archive and the desired output filename. The builder checks the source hash before applying changes.

| Behaviour pack definitions | Estimated permutations before | Estimated permutations after |
|---|---:|---:|
| 182 decorative heads | 24,192 | 8,064 |
| 58 walls | 7,424 | 1,856 |
| All 2,108 blocks | 62,086 | 40,390 |

Heads preserve the sixteen-way rotation trait for floor placement. A wall flag lets four of the same rotation values represent the four wall attachments. The 58 walls derive straight-run shapes from their connection states. Both changes retain the block identifiers. The build remaps old block states in 38 bundled structure templates. Head and wall states already saved in a world require separate migration and should be tested on a copy.

The 16:01 content log included 30,796 missing first-person render variable messages, 1,978 unsupported MoLang null-fallback messages and 273 property queries without a player actor. The patched player definitions initialize the map-related render flags to false. Map gameplay remains removed. The fixes above address these paths using the later session as evidence.

The December 25 session using 1.1.12 showed 186,004 repeat rendering errors from four BR paths. Version 1.1.15 initializes the remaining first-person map flag to false without restoring maps. Player previews skip BR property reads, cape visibility shares one guarded read per frame, and horse armour and glint fall back when BR properties are absent. The first weapon fix still put an expression on the right of a MoLang entity pointer. This build uses direct owner queries for attack poses and selects the compatibility grips through BR's Actions & Stuff subpack. Select that subpack if using Actions & Stuff. The archive comparison verified that only resource definitions and pack metadata changed from 1.1.13. Live verification with the full pack stack is still pending.

The 21:32 log separately identified Altar SMP Revamped's Striker arrow callback and its item display component. Those files are outside this BR build. The 16:01 log also contains texture errors from the Eternal End namespace. Verbose fly-sound messages do not identify a specific pack. The 16:47 log was larger than the attachment transfer limit.

Static checks cover nested archive integrity, script syntax, changes relative to the uploaded build and the permutation estimate. A live Bedrock session is needed to confirm the exact count and validate floor and wall heads, rotated structures, weapon grips, first-person rendering and cape previews with the active pack stack.
