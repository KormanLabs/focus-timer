#!/usr/bin/env python3
"""Focus Timer — a simple terminal Pomodoro timer."""

import sys
import select
import tty
import termios
import subprocess

YELLOW = '\033[93m'
CYAN   = '\033[96m'
GREEN  = '\033[92m'
WHITE  = '\033[97m'
DIM    = '\033[2m'
BOLD   = '\033[1m'
RESET  = '\033[0m'

CYCLE = [
    ('work',        'FOCUS SESSION', 25 * 60, YELLOW),
    ('short_break', 'SHORT BREAK',    5 * 60, CYAN),
    ('work',        'FOCUS SESSION', 25 * 60, YELLOW),
    ('short_break', 'SHORT BREAK',    5 * 60, CYAN),
    ('work',        'FOCUS SESSION', 25 * 60, YELLOW),
    ('short_break', 'SHORT BREAK',    5 * 60, CYAN),
    ('work',        'FOCUS SESSION', 25 * 60, YELLOW),
    ('long_break',  'LONG BREAK',   15 * 60, GREEN),
]


def read_key(timeout=1.0):
    if select.select([sys.stdin], [], [], timeout)[0]:
        return sys.stdin.read(1)
    return None


def play_sound():
    sys.stdout.write('\a')
    sys.stdout.flush()
    try:
        subprocess.Popen(
            ['afplay', '/System/Library/Sounds/Glass.aiff'],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass


def draw(label, session_num, remaining, duration, paused, sessions_done, color):
    mins, secs = divmod(remaining, 60)
    elapsed = duration - remaining
    bar_filled = elapsed * 20 // duration
    bar = '=' * bar_filled + '-' * (20 - bar_filled)
    pct = elapsed * 100 // duration
    is_focus = 'FOCUS' in label
    sub = f"Session #{session_num}" if is_focus else "Rest up"

    out = (
        f"\033[2J\033[H"
        f"\n"
        f"  {BOLD}{color}{label}{RESET}  {DIM}{sub}{RESET}\n"
        f"\n"
        f"  {BOLD}{color}{mins:02d}:{secs:02d}{RESET}\n"
        f"\n"
        f"  [{color}{bar}{RESET}] {pct}%\n"
        f"\n"
        f"  {DIM}Sessions done: {RESET}{WHITE}{sessions_done}{RESET}\n"
        f"\n"
    )

    if paused:
        out += f"  {YELLOW}PAUSED{RESET}  {DIM}press p to resume{RESET}\n"
    else:
        out += f"  {DIM}[p] pause  [s] skip  [q] quit{RESET}\n"

    sys.stdout.write(out)
    sys.stdout.flush()


def run():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    sessions_done = 0
    phase_idx = 0

    try:
        tty.setraw(fd)

        while True:
            phase_type, label, duration, color = CYCLE[phase_idx % len(CYCLE)]
            remaining = duration
            session_num = sessions_done + (1 if phase_type == 'work' else 0)
            paused = False
            skipped = False

            while remaining > 0:
                draw(label, session_num, remaining, duration, paused, sessions_done, color)

                key = read_key(1.0)
                if key == 'q':
                    return sessions_done
                elif key == 'p':
                    paused = not paused
                elif key == 's':
                    skipped = True
                    break

                if not paused:
                    remaining -= 1

            if not skipped:
                play_sound()

            if phase_type == 'work':
                sessions_done += 1

            phase_idx += 1

    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        sys.stdout.write('\033[2J\033[H')
        sys.stdout.flush()


if __name__ == '__main__':
    print("""
  Focus Timer

  Work: 25 min  |  Short break: 5 min  |  Long break: 15 min
  [p] pause  [s] skip  [q] quit

  Press Enter to start...""")
    try:
        input()
        completed = run()
        print(f"\n  Done! {completed} session(s) completed today.\n")
    except KeyboardInterrupt:
        print("\n\n  Timer cancelled.\n")
