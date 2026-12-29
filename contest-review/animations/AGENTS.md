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
