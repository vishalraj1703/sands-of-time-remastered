# Sands of Time Remastered (fan mod)

**A free fan remaster of Prince of Persia: The Sands of Time (PC, 2003).** New textures, rounder characters, more plants, new water and richer colours. It is built from your own copy of the game.

![Three places in the game: 2003 on the left, this mod on the right](pictures/old-vs-new.jpg)

▶️ [Watch the trailer](https://youtube.com/shorts/XpyN4J6xhdY)

> Fan-made and free. Not made, supported or approved by Ubisoft. **You need your own copy on Steam.** This page contains no game: the installer only builds a changed copy from yours.

## What is new
- About 1,900 textures repainted or sharpened, out of 2,366
- The Prince rebuilt with his 2003 look, in 5 outfit colours
- Farah, the Vizier, the sand monsters and other characters with rounder shapes and more detail
- About 996,000 blades of grass, and new water in the pools
- 30% richer colours
- Widescreen and high frame rates, thanks to [openjade](https://github.com/dekamaru/openjade)

![The Prince, 2003 and now](pictures/prince.jpg)

<details><summary>More pictures: characters and monsters</summary>

![Characters](pictures/characters.jpg)
![Monsters](pictures/monsters.jpg)
</details>

## You need
- The Steam version of the game, installed and without other mods
- Windows 10 or 11 (64-bit) and a graphics card with Vulkan. Tested on an RTX 3050 laptop (4 GB): about 105 pictures per second at 1080p
- About 6 GB free space for the game, plus 2 GB for the downloads

## Install
1. Download **[Sands-of-Time-Remastered.zip](https://github.com/vishalraj1703/sands-of-time-remastered/releases/latest/download/Sands-of-Time-Remastered.zip)** (1.9 GB) and unpack it. Not inside the game folder.
2. Double-click **Install.bat** and type `y`. It finds your game and gets two small free tools (33 MB) from their official pages.
3. Wait until it says **DONE**. Then double-click **Play Next Gen** in the new folder `Sands of Time Remastered`.

Your Steam game is only read, never changed. The mod is a separate copy.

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
- **"Your prince.bf is not the original Steam file"**: in Steam, right-click the game > Properties > Installed Files > Verify integrity, then try again.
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

If you like it, a ⭐ helps other fans find it.

## Thanks
- [openjade](https://github.com/dekamaru/openjade) by dekamaru, the engine this runs on
- [ReShade](https://reshade.me) by crosire
- Real-ESRGAN, FLUX.2 klein 4B and Blender, for the art
- [ambientCG](https://ambientcg.com) for free materials
- [MPFB / MakeHuman](https://static.makehumancommunity.org/mpfb.html) for the base of the hands
- The authors of jade3dlab and pop-bf-lab, whose tools helped us understand the game files
- Ubisoft Montreal, for the game

Prince of Persia is a trademark of its owner. All rights to the original game belong to Ubisoft.
