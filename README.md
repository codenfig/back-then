# Back Then — Silhouette Music Video

An editable Blender silhouette-animation starter project for **You've Been Here All Along** (*Back Then*).

## Requirements

- Blender 4.x.
- Your original music file named `song.mp3`.
- Your original character image named `reference.webp`.

**Important:** The music and reference artwork are **not included in this public GitHub repository**. Download the [complete project ZIP](https://github.com/codenfig/back-then) if available separately, or copy your original uploaded assets into the repository folder and name them as above. Do not run `build.py` without both files: it loads them by relative path.

## How to build

1. Save any currently open Blender work: the script deletes objects in the current scene.
2. Put `song.mp3`, `reference.webp`, and `build.py` in one folder.
3. In Blender 4.x, open **Scripting**, load `build.py`, and run it with **Alt+P**.
4. The script attempts to create `music_video.blend` alongside the script.
5. Choose **Render → Render Animation** to export `music_video.mp4`.

Command line:

```bash
blender -b -t 4 --python build.py
```

## What it makes

- 1920 × 1080 resolution, 24 fps, 4,858 frames (~3:22).
- Eight stylized silhouette settings: road and map, seasons, apartment, clock, memories, breathing space, meeting the younger self, and home.
- Orthographic camera movement, cinematic colour palettes, and a silhouette inspired by the supplied boy character.
- Song inserted in Blender's sequence editor.

## Important limitations

This is a **minimal animation starter**, not fully rigged character animation or accurate lip synchronization. The character is a procedural silhouette rather than a 3D reconstruction of the reference. Scene timings are approximate editorial selections. The Python source has been syntax-checked but **has not been run or rendered in Blender**, so compatibility and final video output are not verified.

## Rights and redistribution

Only distribute the song and reference image if you hold the necessary rights. The public repository intentionally excludes these assets.

## Project files

- `build.py` — procedural Blender scene builder.
- `.gitignore` — excludes audio and original artwork, caches, and rendered output.
