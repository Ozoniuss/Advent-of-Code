"""Print the markers on a day's narration in the open DaVinci Resolve timeline. Read-only.

uv run python read_markers.py                              list the recordings on the timeline
uv run python read_markers.py "2026-12-30 13-56-43.mp4"    markers, cuts and subtitles of one day

Frames count from the day's first audio cut, so they are the frames of the animation.
Needs Resolve Studio, running, with the project open.
"""

import os
import sys
from pathlib import Path

api = Path(os.environ["PROGRAMDATA"]) / "Blackmagic Design/DaVinci Resolve/Support/Developer/Scripting"
library = Path(os.environ["PROGRAMFILES"]) / "Blackmagic Design/DaVinci Resolve/fusionscript.dll"
os.environ.setdefault("RESOLVE_SCRIPT_API", str(api))
os.environ.setdefault("RESOLVE_SCRIPT_LIB", str(library))
sys.path.append(str(api / "Modules"))
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

import DaVinciResolveScript  # noqa: E402


def timecode(frame, fps):
    seconds, frames = divmod(frame, fps)
    return f"{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}:{frames:02}"


def show(frame, marker):
    note = f"\n         note: {marker['note']}" if marker["note"] else ""
    length = f" (lasts {marker['duration']})" if marker["duration"] > 1 else ""
    print(f"  {frame:5}  [{marker['color']}] {marker['name']}{length}{note}")


def main():
    resolve = DaVinciResolveScript.scriptapp("Resolve")
    if resolve is None:
        sys.exit("Resolve is not reachable: is it running, with the project open?")
    timeline = resolve.GetProjectManager().GetCurrentProject().GetCurrentTimeline()
    fps = round(float(timeline.GetSetting("timelineFrameRate")))
    # Cross fades are items too, but have no source frames.
    clips = [
        clip
        for clip in timeline.GetItemListInTrack("audio", 1)
        if clip.GetSourceStartFrame() is not None
    ]

    if len(sys.argv) < 2:
        for name in dict.fromkeys(clip.GetName() for clip in clips):
            first = next(clip for clip in clips if clip.GetName() == name)
            print(timecode(first.GetStart(), fps), name)
        return

    clips = [clip for clip in clips if clip.GetName() in sys.argv[1:]]
    if not clips:
        sys.exit("No such recording on audio track 1. Run without arguments to list them.")
    start, end = clips[0].GetStart(), clips[-1].GetEnd()
    print(f"starts at {timecode(start, fps)}, {end - start} frames at {fps} fps")

    print("\nmarkers on the timeline ruler")
    for frame, marker in sorted(timeline.GetMarkers().items()):
        at = timeline.GetStartFrame() + frame
        if start <= at < end:
            show(at - start, marker)

    previous = start
    for clip in clips:
        gap = "" if clip.GetStart() == previous else "  (gap before this cut)"
        previous = clip.GetEnd()
        print(f"\ncut {clip.GetStart() - start}-{clip.GetEnd() - start}{gap}")
        # Markers are stored in source frames, including those outside the cut.
        first, last = clip.GetSourceStartFrame(), clip.GetSourceEndFrame()
        for frame, marker in sorted(clip.GetMarkers().items()):
            if first <= frame < last:
                show(clip.GetStart() - start + frame - first, marker)

    print("\nsubtitles")
    for track in range(1, timeline.GetTrackCount("subtitle") + 1):
        for line in timeline.GetItemListInTrack("subtitle", track):
            if start <= line.GetStart() < end:
                print(f"  {line.GetStart() - start:5}  {line.GetName()}")


if __name__ == "__main__":
    main()
