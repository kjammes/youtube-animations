# Sound audition

One clip that plays every event in [`common/sfx/sfx.json`](../../common/sfx/sfx.json), in file order. Each event
plays twice, with its name, files, volume and use on screen. Use it after changing sounds or volumes:

```bash
./build.sh _sfx-audition && ./render.sh preview _sfx-audition   # -> render/_sfx-audition/preview/01_all_events.mp4
```

It is not part of any video. Topics whose names start with `_` are skipped by `./build.sh all`.
