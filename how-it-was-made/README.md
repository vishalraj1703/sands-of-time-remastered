# How the patch is made
- `popbf.py` reads the game's `prince.bf`: the list of files, the LZO packing and the textures.
- `lzo2.py` packs a file again, a bit smaller than the first version did.
- `make_patch.py` compares our `prince.bf` with the original one. Everything that is already in the original is written down as "copy from the player's own file"; only new bytes are stored.
- `pack_patch.py` squeezes and splits the result into `remastered.001`, `remastered.002` ...
- `../installer/Patch.cs` does the same thing backwards on the player's PC and checks the result with SHA-256.

The scripts show the method. The paths in them are from the original work folder.
