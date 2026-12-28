# Animations

Work on one day at a time: only edit the `dayNN.py` file for the day you were asked to do. Other agents may be working on other days.

You can read the files from previous days for inspiration.

## Videos

All videos go to `contest-review/media/`. The scene class name is the file name:

- One clip for the day: `day_2`
- Several clips: `day_1_1_common`, `day_1_2_rare` (an increasing number, then one word describing the clip)

From the repo root, `just day2` renders that day. Always render at full quality, never a low-resolution draft.

For a new day, add its `dayN` command to the `justfile`, next to the others, and to the `render-all` line.

Python and packages are managed by uv: use `uv run` and `uv add` in this folder, not pip.
