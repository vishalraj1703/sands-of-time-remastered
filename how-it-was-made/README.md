# How the patch is made
- `popbf.py` reads the game's `prince.bf`: the list of files, the LZO packing and the textures.
- `lzo2.py` packs a file again, a bit smaller than the first version did.
- `make_patch.py` compares our `prince.bf` with the original one. Everything that is already in the original is written down as "copy from the player's own file"; only new bytes are stored.
- `pack_patch.py` squeezes and splits the result into `remastered.001`, `remastered.002` ...
- `../installer/Patch.cs` does the same thing backwards on the player's PC and checks the result with SHA-256.

The scripts show the method. The paths in them are from the original work folder.

## The light (added in 1.2)
The game stores a colour on every point of every wall and floor. That colour is its light, so no engine change is needed.
- `lights_scan.py` finds where each level already has torches, lamps and braziers.
- `gradest.py` adds warm light around them, with shadows (`ray.py`), on top of the old colours. A level never gets much brighter than it was.
- `gradeall.py` does every level. `wmesh.py` reads the shapes, `lightroom.py` puts a level back into the game file.
