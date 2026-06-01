# Focus Timer

A terminal Pomodoro timer with session tracking, written in Python.

## Usage

```bash
python3 timer.py
```

You'll be prompted for how many focus sessions you want to complete. The timer then cycles through:

- **25 min** focus block
- **5 min** short break (every session)
- **15 min** long break (every 4th session)

Press `Enter` to start each block. Press `Ctrl-C` to skip a break or quit.

## View session history

```bash
python3 timer.py --log
```

Shows your last 20 logged sessions from `sessions.log`.

## Requirements

Python 3.6+. No external dependencies. macOS desktop notifications are sent automatically if available.
