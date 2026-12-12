# Back Then — Silhouette Music Video

A procedural Blender silhouette-animation project for **You've Been Here All Along** (also referred to as *Back Then*).

## Quick start

1. Install **Blender 4.x**.
2. Clone or download this repository. Keep `build.py`, `song.mp3`, and `reference.webp` in the same folder.
3. In Blender, switch to **Scripting**, open `build.py`, and choose **Run Script** (or press `Alt+P` in the text editor). **Save any open Blender work first:** the script clears the current scene.
4. The script attempts to save `music_video.blend` in this folder.
5. Choose **Render → Render Animation** to export `music_video.mp4` alongside the files.

Alternative command-line invocation:

```bash
blender -b -t 4 --python build.py
```

## Video design

- 1920 × 1080 at 24 frames per second; 4,858 frames (approximately 3:22).
- Eight silhouette scenes: road and map, changing seasons, old apartment, clock, memories on the road, room to breathe, meeting a younger self, and arriving home.
- Orthographic camera, layered artwork and stylized sunset colour palettes.
- Procedural silhouette inspired by the supplied character reference; **not** a rigged reconstruction.
- Original uploaded audio added to Blender's Video Sequence Editor.

## Limitations

This is a **starter animation** with camera motion and simple character movement, not fully rigged skeletal animation. Scene timings are approximate rather than word-aligned to the lyrics. The script has passed Python syntax validation but **has not been executed or rendered in Blender**, so Blender-version compatibility and the exported video remain unverified.

## Files

- `build.py`: procedural scene and animation generator.
- `song.mp3`: supplied backing song.
- `reference.webp`: supplied character reference.
- `README.txt`: short setup notes.

## Rights

Only use or redistribute the music and character artwork if you have the appropriate rights. Inclusion here does not grant additional copyright permissions.
