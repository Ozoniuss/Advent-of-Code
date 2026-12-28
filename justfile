manim := ".venv/bin/manim"

default:
    just --list

# Render all videos
render-all:
    @echo "Rendering all videos..."
    {{ manim }} --progress_bar none -a main.py
    @echo "Videos are in media/videos/main/1440p30"

# Render one video (usage: just render Day01Part1)
render scene:
    {{ manim }} --progress_bar none main.py {{ scene }}
