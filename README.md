# Widescreen patches for PES and Winning Eleven on PlayStation 2

Play the PlayStation 2 versions of Pro Evolution Soccer and Winning Eleven in real 16:9, in the [PCSX2](https://pcsx2.net) and ARMSX2 emulators. The patches cover 33 versions of the games, from PES 1 / Winning Eleven 5 to PES 2008.

Emulators can already widen the 3D picture. These patches also take care of everything else: the scoreboard, menus and text keep their proportions instead of being stretched, and backgrounds still fill the screen.

> **Unofficial fan project**, not affiliated with or endorsed by KONAMI. There are no games here: you need your own copy of the disc.

> **No new game content.** Teams, players, kits, balls and stadiums stay as they are on your disc.

**[Download the latest version](https://github.com/NikoLiberty4/WEPES-PS2-WidescreenPatch/releases/latest)**: v0.6, with Hotfix 1 for PES 1, PES 2 and most of their Winning Eleven versions.

Looking for the PC version of PES 6? It has its own patch: [PES6-PC-WidescreenPatch](https://github.com/NikoLiberty4/PES6-PC-WidescreenPatch).

- [Features](#features)
- [Supported games](#supported-games)
- [Install on Windows, Linux or macOS](#install-on-windows-linux-or-macos)
- [Install on Android](#install-on-android)
- [If something goes wrong](#if-something-goes-wrong)
- [Real PlayStation 2 consoles](#real-playstation-2-consoles)
- [For developers](#for-developers)
- [Credits](#credits)
- [Licence](#licence)

## Features

**Widescreen patch, always on**

- The 3D picture fills the 16:9 screen with a wider view of the pitch.
- Scoreboard, clock, radar, menus and text keep their original proportions.
- The scoreboard and other corner elements move out towards the corners of the wider screen.
- Menu backgrounds and full-width bars reach the edges of the screen.
- PES 5 and later: stands at the sides of the wider view stay visible. In PES 4 and Winning Eleven 8 this is part of the optional camera patch.

**Optional patches, which you switch on yourself**

| Option in the emulator | What it does |
|---|---|
| Broadcasting camera | The TV / Broadcasting cameras show more of the pitch: about 31 % further out in PES 1 and 2, 40 % in PES 3 and 35 % from PES 4 on. The other cameras stay the same up to PES 3; from PES 4 on, Close, Normal, Far and Wide are 5 % further out |
| Max level of detail | Players always use their most detailed model. From PES 5 on, Normal and Wide cameras also show the crowd, and the grass stays sharp in the distance |
| 60 Hz / Always 60 Hz (NTSC) | The game runs at 60 Hz without asking. In v0.6 this does not work in four regional versions; see [known issues](TODO.md) |

The table below shows which options each game has.

## Supported games

A patch only works with the exact version it was made for. Compare the serial and the CRC with your game: in PCSX2, right-click the game > **Properties** > **Summary**.

Games marked with * are built from a tested version of the same game, but have not been played with the patch yet.

### PES 1 and Winning Eleven 5

| Game | Version | Serial | CRC | Folder | Optional patches |
|---|---|---|---|---|---|
| Pro Evolution Soccer | Europe (English, French, German) | SLES-50412 | `7220EA06` | [PES1/PES1](PES1/PES1) | Camera, 60 Hz |
| Pro Evolution Soccer | Italy | SLES-50462 | `2685910B` | [PES1/PES1IT](PES1/PES1IT) | Camera, 60 Hz |
| World Soccer Winning Eleven 5 | Japan | SLPM-62053 | `6C059F18` | [PES1/WE5](PES1/WE5) | Camera |
| World Soccer Winning Eleven 5 Final Evolution | Japan | SLPM-62113 | `8DADF10E` | [PES1/WE5FE](PES1/WE5FE) | Camera |

### PES 2 and Winning Eleven 6

| Game | Version | Serial | CRC | Folder | Optional patches |
|---|---|---|---|---|---|
| Pro Evolution Soccer 2 | Europe | SLES-51114 | `768D7B3C` | [PES2/PES2](PES2/PES2) | Camera, 60 Hz |
| World Soccer Winning Eleven 6 | Japan | SLPM-62159 | `BE6878CC` | [PES2/WE6](PES2/WE6) | Camera |
| World Soccer Winning Eleven 6 Final Evolution | Japan | SLPM-62268 | `FF1313A7` | [PES2/WE6FE](PES2/WE6FE) | Camera |
| World Soccer Winning Eleven 6 International | USA | SLUS-20623 | `59D4DF34` | [PES2/WE6US](PES2/WE6US) | Camera |

### PES 3 and Winning Eleven 7

| Game | Version | Serial | CRC | Folder | Optional patches |
|---|---|---|---|---|---|
| Pro Evolution Soccer 3 | Europe | SLES-51912 | `32DC1660` | [PES3/PES3](PES3/PES3) | Camera, Detail, 60 Hz |
| Pro Evolution Soccer 3 * | Italy | SLES-51915 | `1839DEA1` | [PES3/PES3IT](PES3/PES3IT) | Camera, Detail, 60 Hz |
| World Soccer Winning Eleven 7 | Japan | SLPM-62356 | `A5658C76` | [PES3/WE7](PES3/WE7) | Camera, Detail |
| World Soccer Winning Eleven 7 International | Japan | SLPM-65498 | `BBE23D6E` | [PES3/WE7LE](PES3/WE7LE) | Camera, Detail |
| World Soccer Winning Eleven 7 International | USA | SLUS-20863 | `E851F797` | [PES3/WE7US](PES3/WE7US) | Camera, Detail |

### PES 4 and Winning Eleven 8

| Game | Version | Serial | CRC | Folder | Optional patches |
|---|---|---|---|---|---|
| Pro Evolution Soccer 4 | Europe | SLES-52760 | `2E68B673` | [PES4/PES4](PES4/PES4) | Camera, Detail, 60 Hz |
| Pro Evolution Soccer 4 * | Italy | SLES-52800 | `F44E20C2` | [PES4/PES4IT](PES4/PES4IT) | Camera, Detail, 60 Hz |
| Winning Eleven 8 | Japan | SLPM-65657 | `DA5E3804` | [PES4/WE8](PES4/WE8) | Camera, Detail |
| Winning Eleven 8 Liveware Evolution | Japan | SLPM-65788 | `0468C10A` | [PES4/WE8LE](PES4/WE8LE) | Camera, Detail |
| World Soccer Winning Eleven 8 International | USA | SLUS-21117 | `8B645E10` | [PES4/WE8I](PES4/WE8I) | Camera, Detail |

### PES 5 and Winning Eleven 9

| Game | Version | Serial | CRC | Folder | Optional patches |
|---|---|---|---|---|---|
| Pro Evolution Soccer 5 | Europe | SLES-53544 | `83D55674` | [PES5/PES5](PES5/PES5) | Camera, Detail, 60 Hz |
| Pro Evolution Soccer 5 * | Italy | SLES-53545 | `BFFE582D` | [PES5/PES5IT](PES5/PES5IT) | Camera, Detail, 60 Hz |
| World Soccer Winning Eleven 9 | Japan | SLPM-66009 | `48CC9C58` | [PES5/WE9](PES5/WE9) | Camera, Detail |
| Winning Eleven 9 Liveware Evolution | Korea | SLKA-25359 | `E0AE3D96` | [PES5/WE9LE](PES5/WE9LE) | Camera, Detail |
| World Soccer Winning Eleven 9 | USA | SLUS-21220 | `4429BEFE` | [PES5/WE9US](PES5/WE9US) | Camera, Detail |

### PES 6 and Winning Eleven 10

| Game | Version | Serial | CRC | Folder | Optional patches |
|---|---|---|---|---|---|
| Pro Evolution Soccer 6 | Europe (English) | SLES-54203 | `7D2AF924` | [PES6/PES6](PES6/PES6) | Camera, Detail, 60 Hz |
| Pro Evolution Soccer 6 | Spain | SLES-54362 | `2D2AF931` | [PES6/PES6ES](PES6/PES6ES) | Camera, Detail, 60 Hz |
| Pro Evolution Soccer 6 * | France | SLES-54360 | `7DAE4259` | [PES6/PES6FR](PES6/PES6FR) | Camera, Detail, 60 Hz |
| Pro Evolution Soccer 6 * | Germany | SLES-54361 | `592B6A75` | [PES6/PES6DE](PES6/PES6DE) | Camera, Detail, 60 Hz |
| Pro Evolution Soccer 6 * | Italy and Poland | SLES-54204 | `6709D043` | [PES6/PES6IT](PES6/PES6IT) | Camera, Detail, 60 Hz |
| World Soccer Winning Eleven 10 | Japan | SLPM-66374 | `B6559BFF` | [PES6/WE10](PES6/WE10) | Camera, Detail |
| Winning Eleven: Pro Evolution Soccer 2007 | USA | SLUS-21464 | `DE67BB91` | [PES6/WEPES2007](PES6/WEPES2007) | Camera, Detail |

### PES 2008 and Winning Eleven 2008

| Game | Version | Serial | CRC | Folder | Optional patches |
|---|---|---|---|---|---|
| Pro Evolution Soccer 2008 | Europe | SLES-54913 | `99D51FA8` | [PES2008/PES2008EU](PES2008/PES2008EU) | Camera, Detail |
| Pro Evolution Soccer 2008 | USA | SLUS-21685 | `0109EF97` | [PES2008/PES2008US](PES2008/PES2008US) | Camera, Detail |
| World Soccer Winning Eleven 2008 | Japan | SLPM-66885 | `BF410FEB` | [PES2008/WE2008](PES2008/WE2008) | Camera, Detail |

## Install on Windows, Linux or macOS

You need PCSX2 2.0 or newer, or ARMSX2 on macOS.

1. **Download the ZIP of your game** from the [latest release](https://github.com/NikoLiberty4/WEPES-PS2-WidescreenPatch/releases/latest) and extract it. Its name starts with the folder name in the [table above](#supported-games), for example `PES6ES` for the Spanish version of PES 6.
2. **Open the patches folder of the emulator.** In PCSX2: **Tools > Open Data Directory**, then the `patches` folder. Create it if it is not there.

   | System | Usual place |
   |---|---|
   | Windows | `Documents\PCSX2\patches`, or `patches` next to `pcsx2-qt.exe` in a portable installation |
   | Linux | `~/.config/PCSX2/patches` |
   | macOS | `~/Library/Application Support/PCSX2/patches` |
   | ARMSX2 on macOS | `~/Library/Application Support/ARMSX2/patches` |

3. **Copy the `.pnach` files from the ZIP's `Desktop` folder** into it. Do not rename them.
4. **Switch off the emulator's own "Enable Widescreen Patches"** option, because this patch already does that job.
5. **Set the aspect ratio** to *Widescreen (16:9)* or *Auto Standard (4:3/3:2 Progressive)*.
6. **Choose the optional patches:** right-click the game > **Properties** > **Patches**, and tick the ones you want. The widescreen patch switches itself on.
7. **Start the game normally,** not from an old savestate. A message at the top of the screen says how many patches are active.

**Tip:** to keep intro movies from being stretched, set **Properties > Graphics > FMV Aspect Ratio Override** to *Auto Standard (4:3/3:2 Progressive)*.

## Install on Android

ARMSX2 on Android loads one patch file per game, so everything is in a single file. The PES 1 and PES 2 families have only been tested on a computer so far.

1. Download the ZIP of your game from the [latest release](https://github.com/NikoLiberty4/WEPES-PS2-WidescreenPatch/releases/latest) and extract it.
2. Copy the `.pnach` file from the ZIP's `Android` folder into the `patches` folder in ARMSX2's data folder. Do not rename it.
3. Switch off the emulator's own widescreen patches.
4. Start the game.

All the optional patches of the game are always on in this file. To leave one out, open the file in a text editor and delete its section, from its `// SECTION` heading to the next one or to the end of the file. Only delete sections with `OPTIONAL` in their heading.

## If something goes wrong

| Problem | What to check |
|---|---|
| Nothing changes | The serial and CRC must match the file name exactly. The files must be in `patches`, not in a folder inside it |
| Everything looks squeezed or too wide | The emulator's own widescreen patches must be off, and the aspect ratio must be 16:9 |
| Odd graphics after loading a savestate | Savestates keep the old state of the game. Start the game normally and load your progress from the memory card |
| An older version of the patch is installed | Delete the game's old `.pnach` files from `patches` before you copy the new ones |

**To remove the patch,** delete the game's `.pnach` files from the `patches` folder. Your disc image and your saves are never changed.

If you report a problem, please include the game's serial and CRC, the emulator and its version, the optional patches that were on, and a screenshot.

## Real PlayStation 2 consoles

`.pnach` files are for emulators. A console needs a boot file: the game's own executable with the patches built in. **Boot files are not offered here, because they contain KONAMI's program.** The scripts in [`work/hw`](work/hw) can make one from your own disc.

This is experimental. Some testers saw a missing or broken radar on real consoles; see [known issues](TODO.md).

## For developers

Every `.pnach` file explains itself: a list of contents, then for each change why it is needed, what you see and how it works, with the original value of most changed addresses.

| Folder | Contents |
|---|---|
| [`work/tools`](work/tools) | Generators, tools that carry a patch over to another version of a game, the Android files (`mkandroid.py`) and checks (`review.py`) |
| [`work/hw`](work/hw) | Boot files: `extract.sh` takes the executables from your discs, `mkhw_all.py` patches them, `memaudit.py` checks the result |
| [`work/docs`](work/docs) | The explanations inside the patches; the layout is described in [`STYLE.txt`](work/docs/STYLE.txt) |
| `work/pes1`, `work/pes2`, `work/pes3` | Scripts for those games |

These are working tools, not a finished product. They were written for macOS with ARMSX2 and need Python 3. Many of them also need data that is not included, because it comes from the games: executables, memory dumps and savestates from your own copies.

## Credits

- **NikoLiberty4:** these patches.
- **El_Patas** and **Arapapa:** the 3D widescreen codes in the PCSX2 patch database, on which the 3D part is based. Each file names its source.
- The **PCSX2** and **ARMSX2** teams, for the emulators.
- Made with the help of AI (Claude).

## Licence

[MIT](LICENSE) for the work in this repository. The 3D widescreen codes by El_Patas and Arapapa remain the work of their authors.

Pro Evolution Soccer and Winning Eleven are trademarks of KONAMI. PlayStation is a trademark of Sony Interactive Entertainment.
