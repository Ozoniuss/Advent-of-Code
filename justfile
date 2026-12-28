animations := "contest-review/animations"
manim := justfile_directory() / ".venv/bin/manim"

default:
    just --list

render-all:
    cd {{ animations }} && printf '%s\n' day*.py | sed 's/\.py$//' | xargs -P 4 -I {} just _render {}

day1: (_render "day01")
day2: (_render "day02")
day3: (_render "day03")
day4: (_render "day04")
day5: (_render "day05")
day6: (_render "day06")
day7: (_render "day07")

_render day:
    mkdir -p contest-review/media/.cache/{{ day }}
    cd {{ animations }} && {{ manim }} --media_dir ../media/.cache/{{ day }} -a {{ day }}.py
