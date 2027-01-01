# Animations

Work on one day at a time: only edit the `dayNN.py` file for the day you were asked to do. Other agents may be working on other days.

You can read the files from previous days for inspiration.

## Videos

All videos go to `contest-review/media/`. The scene class name is the file name:

- Make one clip per day by default, named `day_2`. Add new parts of the explanation to that same clip; it gets cut in DaVinci Resolve if needed.
- Only make several clips when asked to: `day_1_1_common`, `day_1_2_rare` (an increasing number, then one word describing the clip)

From the repo root, `just day2` renders that day. Always render at full quality, never a low-resolution draft.

For a new day, add its `dayN` command to the `justfile`, next to the others, and to the `render-all` line.

Python and packages are managed by uv: use `uv run` and `uv add` in this folder, not pip.

## Timing a day to its narration

The narration is cut first, in DaVinci Resolve. The user then writes instructions as markers on that day's audio. The animation follows them: every transition starts on the exact frame of its marker, and the video is exactly as long as the audio, so it goes on the timeline without stretching or cutting.

1. **Read the markers** (from this folder, Resolve open):
   - `uv run python read_markers.py` lists the recordings on the timeline. Find the day by its position or by what is said in the subtitles.
   - `uv run python read_markers.py "<recording>.mp4"` prints that day's markers, cuts and subtitles, in frames from the first cut.
2. **Read the current `dayNN.py`** and look at frames of its video. "Current transition", "same as before" and "previous animation" in a marker mean what is already there, or the marker before.
3. **Edit `dayNN.py`**, then render and check it (below).
4. **Report** in a few lines: where to place it (the start timecode), its length in frames, and every choice you made that no marker asked for.

The user watches it, edits the markers or leaves notes in them, and asks again. Always read the markers again before each round.

### Reading the markers

- A marker's name says what to do, and its note adds details. Read both. Markers on the timeline ruler count too.
- Old transcript markers can sit between the instructions. They have the same color, but read like a rough version of the subtitles. Ignore them, along with empty ones ("Marker 2").
- "Stops here", "animation end" and similar mark when the transition must be over.
- Do not add a transition that no marker asks for, unless the next one needs it. Keep it small and mention it.
- If it is not clear when or what, ask before rendering. If it is only a detail, such as a color, choose and mention it.
- If the narration and the puzzle disagree with a marker's wording, follow the puzzle and say so. The solutions are in `advent-of-code-2026/`.
- Resolve is read-only. Only change a marker when the user, or a note in that marker, asks for it: Resolve cannot edit one, so delete it and add it back with the same frame, color, name and duration, then check that the others did not change.
- If the script hangs, a dialog is probably open in Resolve. Stop the script and ask the user to close it.

### Timing in frames

Count in whole frames, never in seconds. Copy `frame`, `hold_to` and `play_at` from `day09.py`:

- `play_at(frame, frames, *animations)` holds the picture until `frame`, then plays for `frames` frames. It raises an error if the previous transition is not over yet: shorten that one.
- `hold_to(END_AT)` ends the scene. `END_AT` is the length of the audio.
- Do not call `self.play` or `self.wait` directly, and do not use `self.time`. Manim rounds waits down, and its clock drifts when it reuses cached parts, so frames get lost.

Put the marker frames in named constants at the top of the class (`RING_AT = 88`), apart from the lengths of the transitions (`FADE = 12`), so that moving a marker means changing one number.

### What the user likes

- White is the normal color, and `MUTED` is for what is done or in the background. Color only what is being talked about, and return it to white when its moment is over.
- Yellow for what is new or chosen, `RED_ARROW` for what is not allowed, blue for paths. Paths are thick, at low opacity, behind the letters.
- Small, quick movements: 4-12 frames to change a color or a letter, 12-21 to draw or move something. A slight shift is better than a zoom, and no boxes around things.
- Nothing overlaps while it stands still. Look at the frames in the middle of a movement too.
- Show every case, not a sample, when the narration is about all of them.
- Explain the statement, not the solution: no solvers, no computed answers. Write the example data out in the class, and check it against the puzzle's rules in a separate throwaway script.

### Checking a render

Run these in Git Bash from `contest-review/media/`, here for day 9. A finished day passes all of them.

Snap the timestamps to exact frames (no re-encoding). Do this after every render, since Manim can leave them slightly off:

```bash
ffmpeg -v error -y -i day_9.mp4 -map 0:v -c copy -bsf:v "setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512:duration=512" -video_track_timescale 15360 .cache/day_9_fixed.mp4 && mv .cache/day_9_fixed.mp4 day_9.mp4
```

Frame rate, duration and frame count. The frame count must equal the length of the audio:

```bash
ffprobe -v error -count_frames -select_streams v -show_entries stream=avg_frame_rate,duration,nb_read_frames -of csv=p=0 day_9.mp4
```

The first frame of every transition and hold. Each marker's frame must be in the list:

```bash
d=.cache/day09/partial/day_9; grep -oE '[^/]+\.mp4' $d/partial_movie_file_list.txt | while read f; do ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$d/$f"; done | awk '{printf "%d ", s; s += $1} END {print "total", s}'
```

One picture with the frames you choose. Take one after each marker, and some in the middle of movements, then look at it:

```bash
ffmpeg -v error -y -i day_9.mp4 -vf "select='eq(n,60)+eq(n,98)+eq(n,130)+eq(n,270)',scale=800:-1,tile=2x2" -frames:v 1 .cache/day_9_frames.png
```

This does not replace watching it with the audio. Only the user can do that, so do not claim it.

### Working with several agents

- One agent per day, and each one edits only its `dayNN.py`. Different days can render at the same time.
- Only one agent at a time changes markers in Resolve. Reading is fine.
- Do not change `common.py` or this file while others are working: every day depends on them.
- Do not commit unless the user asks.
