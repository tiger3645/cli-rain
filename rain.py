#!/usr/bin/env python3
"""
Simple 'Matrix' style rain in the terminal.

Usage: python3 rain.py
Exit with Ctrl-C
"""
import os
import random
import shutil
import signal
import sys
import time
import select
import termios
import tty


def hide_cursor():
    sys.stdout.write("\033[?25l")


def show_cursor():
    sys.stdout.write("\033[?25h")


def clear():
    sys.stdout.write("\033[2J")


def move_home():
    sys.stdout.write("\033[H")


def main():
    chars = list("01abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ@#$%&*合成")

    old_settings = None

    def cleanup(exit_code=0):
        # restore terminal state
        try:
            if old_settings is not None and sys.stdin.isatty():
                termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_settings)
        except Exception:
            pass
        show_cursor()
        clear()
        move_home()
        sys.stdout.write("\033[0m")
        sys.stdout.flush()
        sys.exit(exit_code)

    def on_exit(signum, frame):
        cleanup(0)

    signal.signal(signal.SIGINT, on_exit)
    signal.signal(signal.SIGTERM, on_exit)

    hide_cursor()
    clear()

    width, height = shutil.get_terminal_size((80, 24))
    # Create a drop for each column
    drops = []
    for _ in range(width):
        drops.append({
            "pos": random.randint(-height, 0),
            "len": random.randint(4, max(4, height // 4)),
            "speed": 1,
        })

    try:
        # set terminal to cbreak so we can detect single keypresses without Enter
        if sys.stdin.isatty():
            old_settings = termios.tcgetattr(sys.stdin.fileno())
            tty.setcbreak(sys.stdin.fileno())
        # grid stores current visible char and its remaining "age" (life)
        grid_char = [[" "] * width for _ in range(height)]
        grid_age = [[0] * width for _ in range(height)]
        grid_max_age = [[0] * width for _ in range(height)]

        while True:
            # detect resize
            w, h = shutil.get_terminal_size((width, height))
            if w != width or h != height:
                width, height = w, h
                # adjust drops and resize grids
                drops = []
                for _ in range(width):
                    drops.append({
                        "pos": random.randint(-height, 0),
                        "len": random.randint(4, max(4, height // 4)),
                        "speed": 1,
                    })
                grid_char = [[" "] * width for _ in range(height)]
                grid_age = [[0] * width for _ in range(height)]
                grid_max_age = [[0] * width for _ in range(height)]

            # spawn heads into grid (they set fresh age)
            heads = [None] * width
            for x in range(width):
                d = drops[x]
                head = d["pos"]
                heads[x] = head
                if 0 <= head < height:
                    ch = random.choice(chars)
                    grid_char[head][x] = ch
                    grid_age[head][x] = d["len"]
                    grid_max_age[head][x] = d["len"]

            # render using ages to create fading trails
            move_home()
            out_lines = []
            for y in range(height):
                line_parts = []
                for x in range(width):
                    age = grid_age[y][x]
                    if age <= 0:
                        line_parts.append(" ")
                        continue

                    ch = grid_char[y][x]
                    # head appears bright white
                    if heads[x] == y:
                        line_parts.append(f"\033[97m{ch}\033[0m")
                        continue

                    max_a = grid_max_age[y][x] if grid_max_age[y][x] > 0 else 1
                    frac = age / max_a
                    if frac > 0.66:
                        color = "\033[92m"  # bright green
                    elif frac > 0.33:
                        color = "\033[32m"  # green
                    else:
                        color = "\033[2;32m"  # dim green

                    line_parts.append(f"{color}{ch}\033[0m")

                out_lines.append("".join(line_parts))

            sys.stdout.write("\n".join(out_lines))
            sys.stdout.flush()

            # detect any keypress to exit
            try:
                if sys.stdin.isatty():
                    rlist, _, _ = select.select([sys.stdin], [], [], 0)
                    if rlist:
                        # consume one char and exit
                        _ = sys.stdin.read(1)
                        cleanup(0)
            except Exception:
                # if input isn't available, ignore
                pass

            # decay ages
            for y in range(height):
                for x in range(width):
                    if grid_age[y][x] > 0:
                        grid_age[y][x] -= 1
                        if grid_age[y][x] <= 0:
                            grid_char[y][x] = " "
                            grid_max_age[y][x] = 0

            # advance drops
            for x in range(width):
                d = drops[x]
                d["pos"] += d["speed"]
                if d["pos"] - d["len"] > height:
                    d["pos"] = random.randint(-height // 2, 0)
                    d["len"] = random.randint(4, max(4, height // 4))
                    d["speed"] = 1

            time.sleep(0.05)

    except Exception:
        cleanup(0)


if __name__ == "__main__":
    main()
