set windows-shell := ["powershell.exe", "-NoLogo", "-Command"]

default:
    just --list

[parallel]
render-all: day1 day2 day3 day4 day5 day6 day7 day8 day9 day10 day11 day12

day1: (_render "day01")
day2: (_render "day02")
day3: (_render "day03")
day4: (_render "day04")
day5: (_render "day05")
day6: (_render "day06")
day7: (_render "day07")
day8: (_render "day08")
day9: (_render "day09")
day10: (_render "day10")
day11: (_render "day11")
day12: (_render "day12")

[working-directory: "contest-review/animations"]
_render day:
    uv run manim --media_dir ../media/.cache/{{ day }} -a {{ day }}.py
