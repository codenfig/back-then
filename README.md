# Back Then

Blender 4.5 LTS silhouette music video starter.

Place the original `song.mp3` and `reference.webp` beside `build.py`. These two binary assets must be added separately; they are not currently in this repository.

Save existing Blender work before running the script, which clears scene objects.

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --python-exit-code 1 --python build.py
```

Open the generated `music_video.blend` and test a frame before rendering the full animation. Runtime compatibility is not yet verified.
