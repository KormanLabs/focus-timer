# Focus Timer

A minimal terminal Pomodoro timer for Mac.

## Usage

```
python3 timer.py
```

Press **Enter** to start. While the timer is running:

| Key | Action |
|-----|--------|
| `p` | Pause / resume |
| `s` | Skip to next phase |
| `q` | Quit |

## Cycle

Four work sessions followed by a long break:

```
Focus 25m → Break 5m → Focus 25m → Break 5m →
Focus 25m → Break 5m → Focus 25m → Long Break 15m
```

## Requirements

Python 3.6+ on macOS. No external dependencies.
Sound alerts use the built-in `afplay` command (macOS only).
