<div align="center">

# Sands of Time Remastered

**A free fan remaster of Prince of Persia: The Sands of Time (PC, 2003).**<br>
Same game, same story, same controls. New look.

[![Downloads](https://img.shields.io/github/downloads/vishalraj1703/sands-of-time-remastered/total?color=f6b73c&label=downloads)](https://github.com/vishalraj1703/sands-of-time-remastered/releases)
[![Stars](https://img.shields.io/github/stars/vishalraj1703/sands-of-time-remastered?color=f6b73c)](https://github.com/vishalraj1703/sands-of-time-remastered/stargazers)
![Windows 10 and 11](https://img.shields.io/badge/Windows-10%20%7C%2011-1f242c)

<a href="https://vishalraj1703.github.io/sands-of-time-remastered/"><img src="pictures/slider.webp" width="800" alt="A line moves over five places in the game: 2003 on the left, this mod on the right"></a>

**[Drag the slider yourself](https://vishalraj1703.github.io/sands-of-time-remastered/)** &nbsp;·&nbsp; **[Download](https://github.com/vishalraj1703/sands-of-time-remastered/releases/latest/download/Sands-of-Time-Remastered.zip)** &nbsp;·&nbsp; **[How to install](#install)** &nbsp;·&nbsp; **[Problems?](#if-something-goes-wrong)**

</div>

> Fan-made and free. Not made, supported or approved by Ubisoft. **You need your own copy of the game.** This page contains no game: the installer only builds a changed copy from yours.

## Watch it
[<img src="pictures/video-install.jpg" width="720" alt="Watch the full video: 2003 vs now, gameplay and how to install">](https://youtu.be/vwTymM_nZ5I)

**Full video (3:41):** everything that changed, gameplay, and how to install it step by step.

| Trailer | Old vs new, every change explained |
|:---:|:---:|
| [<img src="pictures/video-trailer.jpg" width="230" alt="Watch the trailer">](https://youtube.com/shorts/XpyN4J6xhdY) | [<img src="pictures/video-old-vs-new-short.jpg" width="230" alt="Watch old vs new">](https://youtube.com/shorts/FybIFSPhvlM) |

## What is new
| | 2003 | Now |
|---|---|---|
| **Textures** | small and blurry up close | about 1,900 of the 2,366 repainted or sharpened, with fine detail from real photos on stone, wood, metal, cloth and leather |
| **The Prince** | one outfit | rebuilt with his 2003 look, 5 outfit colours |
| **The Vizier** | 1,351 triangles | 44,284 triangles |
| **The Sand King** | 1,691 triangles | 82,627 triangles |
| **Grass** | painted on the floor | about 996,000 real blades |
| **Pillars, pots, arches** | hard corners | almost 5,000 objects made rounder |
| **Pools** | some looked empty | new water |
| **Light** | torches and lamps barely light the walls | warm light and shadows around them, in the same old mood |
| **Colours** | a bit grey | 30% richer |
| **Screen** | made for old monitors | widescreen and high frame rates, thanks to [openjade](https://github.com/dekamaru/openjade) |

**Not changed:** the story, the voices, the music, the fights, the controls and the animations.

### Five outfits, one double click
![The Prince in blue, red, black, green and purple](pictures/outfits.jpg)

### The Prince, 2003 and now
![The Prince, 2003 and now](pictures/prince.jpg)

<details><summary><b>More pictures: characters, monsters and places</b></summary>

![Characters](pictures/characters.jpg)
![Monsters](pictures/monsters.jpg)
![Three places in the game: 2003 on the left, this mod on the right](pictures/old-vs-new.jpg)
</details>

## You need
- Your own copy of the game, installed and without other mods. Made and tested with the Steam version; other versions work only if their `prince.bf` file is identical
- Windows 10 or 11 (64-bit) and a graphics card with Vulkan
- About 6 GB free space for the game, plus 4 GB for the ZIP and its unpacked files

| Tested on | Result |
|---|---|
| Laptop with RTX 3050 (4 GB) | about 105 frames per second at 1080p, Play Next Gen |
| PC with RX 9060 XT (16 GB) | installs and runs |

## Install
1. Download **[Sands-of-Time-Remastered.zip](https://github.com/vishalraj1703/sands-of-time-remastered/releases/latest/download/Sands-of-Time-Remastered.zip)** (1.6 GB) and unpack it. Not inside the game folder.
2. Double-click **Install.bat** and type `y`. It finds your game and gets two small free tools (33 MB) from their official pages.
3. Wait until it says **DONE**. Then double-click **Play Next Gen** in the new folder `Sands of Time Remastered`.

Your own game is only read, never changed. The mod is a separate copy.

| Button | For |
|---|---|
| Play Next Gen | Best picture, 1080p |
| Play Fast | Slower PCs |
| Play 2K | 2560 x 1440 screens |
| Play 2K Full | 2560 x 1440, sharpest, needs a strong graphics card |
| Outfit Red, Black, Green, Purple, Blue | The colour of the Prince's clothes (close the game first) |

**Remove the mod:** delete the folder `Sands of Time Remastered`. Your saved games are in its `Profiles` folder: copy them first if you want to keep them.

<details><summary>Download the files yourself instead</summary>

Put these in the folder `PUT DOWNLOADS HERE`, then start **Install.bat**:
- `remastered.001` and `remastered.002` from [Releases](https://github.com/vishalraj1703/sands-of-time-remastered/releases)
- `openjade-windows-x64.zip`, version 1.1.1, from [openjade](https://github.com/dekamaru/openjade/releases)
- `ReShade_Setup_6.9.1.exe` from [reshade.me](https://reshade.me) (only for the richer colours)
</details>

## If something goes wrong
- **"Your prince.bf is not the file this mod was made for"**: remove other mods or repair the game. In Steam: right-click the game > Properties > Installed Files > Verify integrity.
- **"is damaged"**: delete that file from `PUT DOWNLOADS HERE` and start again.
- **The installer closes by itself after 3/5, or your antivirus stops it** (seen with K7 Total Security): some antivirus programs do not like that a script creates a new program, here `openjade.exe`. Keep your antivirus on. Let it scan `openjade-windows-x64.zip` in `PUT DOWNLOADS HERE`. If the scan is clean, start **Install - unpack openjade myself.bat**: it does everything else, and you unpack openjade like any other ZIP. If your antivirus warns about the file itself, stop, and tell us in an issue.
- **Windows warns about Install.bat**: it is a plain text script. You can open it, and everything in `installer`, and read what it does.
- **Slow**: use Play Fast.
- Something else? [Open an issue](https://github.com/vishalraj1703/sands-of-time-remastered/issues) with a picture. Never post your Steam login or game files.

## Good to know
- The story films are the original ones from your game. The sharper films in our videos are not part of this download.
- New water is clear in some pools and hard to see in others.
- 222 levels were started, 219 work. The other 3 also fail in the original when started directly. Nobody has played the whole mod from start to end yet: please tell us what you find.
- The game's licence does not allow changing the game. This mod has no permission from Ubisoft, and we did not ask. Decide yourself if you want to use it. If the owner of the game asks, this page will be removed.

## How it was made
I directed and tested this mod, and Claude (AI) built it. Many textures were made or improved with AI tools. The method is in [how-it-was-made](how-it-was-made). Want to try it with your own old game? Here is the [AI Game Remaster Kit](https://github.com/vishalraj1703/ai-remaster-kit).

**If you like it, please give it a ⭐ at the top of this page.** That is how other fans find it.

## Thanks
- [openjade](https://github.com/dekamaru/openjade) by dekamaru, the engine this runs on
- [ReShade](https://reshade.me) by crosire
- Real-ESRGAN, FLUX.2 klein 4B and Blender, for the art
- [ambientCG](https://ambientcg.com) and [Poly Haven](https://polyhaven.com) for free materials
- [MPFB / MakeHuman](https://static.makehumancommunity.org/mpfb.html) for the base of the hands
- The authors of jade3dlab and pop-bf-lab, whose tools helped us understand the game files
- Ubisoft Montreal, for the game

Prince of Persia is a trademark of its owner. All rights to the original game belong to Ubisoft.
