# CivilCraft Reimagined trailer

A trailer of about two minutes at 1920x1080, 24 fps, H.264 with AAC, built in three steps: the footage is filmed in the game by a
client game test, the frames and the score are made into clips and one WAV, and the edit is a Remotion project. Everything here is made from
scratch: no music or sound from the game or anyone else.

```
trailer/
  frames/<shot>/0000.png   filmed frames (not in git)
  public/footage/*.mp4      the frames as clips (not in git)
  public/ui/*.png           menu stills (not in git)
  public/audio/score.wav    the score (not in git)
  public/art/               a copy fragment from the mod's textures
  src/timeline.json         the edit: every clip, its trim, text and hit, in order
```

Run the commands below from the repository root unless they start with `cd trailer`.

## 1. Film the footage

The shots live in `src/gametest/java/com/civilcraft/test/TrailerTest.java`. Each one is a camera path flown in spectator,
one screenshot per frame at 1920x1080 (the HUD and menu shots are taken at window size and doubled later). Never run it
while anything else of yours is building, and never against the live server: it makes its own single player world.

Compile first:

```
bash tools/copies-check.sh compileGametestJava
```

Film everything (about 50 minutes, about 15 GB of frames):

```
export CC_TRAILER_OUT="$PWD/trailer/frames" CC_COPIES="8,16,19,27,35,40,52,57,63,74,85,91,104,112,124" CC_BOSSES="16,40,91" CC_GRAVE="8"
powershell.exe -NoProfile -File tools/run-hidden.ps1 -Command '.\gradlew.bat --no-daemon --console=plain --init-script tools/copies-build.gradle runClientGameTest -Ptests=trailer' -Log 'build-copies\trailer.log' -TimeoutSeconds 9000
```

Film only some of it:

- `-Ptests=trailer-capitol` (or `trailer-ui`, `trailer-mobs`, `trailer-drill`, `trailer-fish`, `trailer-death`,
  `trailer-end`, `trailer-copies`) runs one part. Several can be given with commas.
- `CC_SHOTS=capitol_aerial,copy91_*` films only those shots. A trailing star matches the start of a name.
- `CC_COPIES`, `CC_BOSSES` and `CC_GRAVE` pick copies by number. `CC_MOB_COPY` is the copy the mobs are filmed in (16).
- Adding `trailer-scout` to `-Ptests` takes three stills a shot instead of the full shot, for a quick look at framing.

Progress lines start with `[trailer]` in `build-copies/trailer.log`.

## 2. Clips and score

Make one MP4 at 24 fps out of each folder in `frames/` and put it in `public/footage/` under the name of the shot. The score goes in
`public/audio/score.wav`. Its hits belong on clips with `"hit"` in `src/timeline.json`, whooshes on `"in": "whip"` and glitches on
`"in": "glitch"`.

## 3. Edit and preview

```
cd trailer
npm install
npm run dev
```

Studio opens the `Trailer` composition. The edit is `src/timeline.json`: clips play back to back, `trim` is where a clip
starts in its footage, `dur` how long it stays and `rate` its speed. Text goes in `lore`, `big`, `label` and `copy`.

## 4. Render

```
cd trailer
npx remotion render Trailer out/CivilCraft-Trailer.mp4 --codec h264 --audio-codec aac
```

The last line of the end card is a prop. To put the server address there, render with:

```
npx remotion render Trailer out/CivilCraft-Trailer.mp4 --codec h264 --audio-codec aac --props '{"address":"play.example.net"}'
```

The default is "Address in the description".
