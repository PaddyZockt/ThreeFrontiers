# Three Frontiers

![Three Frontiers](thumbnail.png)

A Victoria 3 mod: research on more than one front. While your main research runs, the other two tech categories make progress on side slots, with a research budget, bonuses and events.

**[Subscribe on the Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3849141809)**  
**[Add-on for Tech & Res](https://steamcommunity.com/sharedfiles/filedetails/?id=3849335867)** (needed only if you play with Tech & Res)

Made for Victoria 3 1.15. Requires [Community Mod Framework](https://steamcommunity.com/sharedfiles/filedetails/?id=3385002128). [Tech & Res](https://steamcommunity.com/sharedfiles/filedetails/?id=3472248460) is optional and supported by the add-on "Three Frontiers - Tech & Res" (load order: CMF, Tech & Res, Three Frontiers, add-on). Tested in multiplayer by two players; see the Workshop page for notes on desyncs.

## Repository layout

| Path | Content |
|---|---|
| `.metadata`, `common`, `events`, `gui`, `localization` | The main mod as it is uploaded. **Generated, do not edit by hand.** |
| `techres/` | The Tech & Res add-on as it is uploaded (generated) |
| `tools/build_mod.py` | Generator for all mod files |
| `tools/texts.py` | Final English and German texts |
| `tools/build_variants.py` | Builds and checks main mod and add-on |
| `tools/check_mod.py` | Static check of the development version |
| `tools/make_*.py` | Thumbnail and Workshop preview images (need Pillow and your own logo) |
| `release/` | Workshop description and patch notes |

## Building

Requires Python 3, Victoria 3, and subscriptions to Community Mod Framework, Tech & Res and Kuromi's AI (the generator reads their files). Adjust `GAME` and `WORKSHOP` at the top of `tools/build_mod.py`.

```
python -B tools/build_variants.py --release   # upload folders -> .../mod/ThreeFrontiers and ThreeFrontiersTechRes
python -B tools/build_variants.py             # test folders -> .../mod/TF_Test_Basis and TF_Test_TechRes
python -B tools/build_mod.py                  # development version -> .../mod/Parallelforschung
```

Code comments are in German.

## Deutsch

Eine Victoria-3-Mod: Forschen an mehr als einer Front. Während die Hauptforschung läuft, kommen die beiden anderen Technologiebereiche in Nebenslots voran, mit Forschungsetat, Boni und Ereignissen. Die Dateien in `common`, `events`, `gui` und `localization` werden von `tools/build_mod.py` erzeugt.

## Rights

Parts of the generated files are derived from Victoria 3 (© Paradox Interactive) and refer to content of Tech & Res by its authors. No open source license is granted at this time. The PaddyZockt logo and the images containing it may not be reused.

## Follow

[Twitch](https://www.twitch.tv/paddygametv) · [YouTube](https://www.youtube.com/c/PaddyGameTV)
