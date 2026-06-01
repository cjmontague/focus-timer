#!/usr/bin/env python3
"""Focus Timer — a terminal Pomodoro timer with session tracking."""

import time
import sys
import signal
import os
from datetime import datetime

# ANSI colors
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"

WORK_MINUTES = 25
SHORT_BREAK = 5
LONG_BREAK = 15
SESSIONS_BEFORE_LONG = 4

PROGRESS_WIDTH = 30
LOG_FILE = os.path.join(os.path.dirname(__file__), "sessions.log")


def clear_line():
    sys.stdout.write("\r\033[K")
    sys.stdout.flush()


def hide_cursor():
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()


def show_cursor():
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()


def progress_bar(elapsed, total):
    pct = elapsed / total
    filled = int(PROGRESS_WIDTH * pct)
    bar = "█" * filled + "░" * (PROGRESS_WIDTH - filled)
    return f"[{bar}] {int(pct * 100):3d}%"


def format_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"


def notify(title, message):
    """macOS notification — silently skip if unavailable."""
    try:
        os.system(
            f'osascript -e \'display notification "{message}" with title "{title}" sound name "Glass"\' 2>/dev/null'
        )
    except Exception:
        pass


def log_session(label, duration_min):
    with open(LOG_FILE, "a") as f:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        f.write(f"{ts}  {label:<18} {duration_min} min\n")


def run_countdown(label, minutes, color):
    total = minutes * 60
    start = time.time()

    hide_cursor()
    print(f"\n  {color}{BOLD}{label}{RESET}")
    print()

    try:
        while True:
            elapsed = time.time() - start
            remaining = total - elapsed
            if remaining <= 0:
                remaining = 0

            bar = progress_bar(elapsed, total)
            time_str = format_time(remaining)
            clear_line()
            sys.stdout.write(f"  {color}{time_str}{RESET}  {DIM}{bar}{RESET}")
            sys.stdout.flush()

            if remaining <= 0:
                break
            time.sleep(0.5)

    except KeyboardInterrupt:
        print(f"\n\n  {YELLOW}Session interrupted.{RESET}\n")
        show_cursor()
        return False

    print(f"\n\n  {GREEN}{BOLD}✓ Done!{RESET}\n")
    show_cursor()
    return True


def print_header(completed, goal):
    os.system("clear")
    dots = ("●" * completed).ljust(goal, "○")
    print(f"\n  {BOLD}🍅 Focus Timer{RESET}   {CYAN}{dots}{RESET}  {DIM}{completed}/{goal} sessions{RESET}\n")


def prompt(message):
    try:
        input(f"  {DIM}{message}{RESET}")
        return True
    except (KeyboardInterrupt, EOFError):
        return False


def show_log():
    if not os.path.exists(LOG_FILE):
        print(f"  {DIM}No sessions logged yet.{RESET}\n")
        return
    print(f"\n  {BOLD}Session history:{RESET}\n")
    with open(LOG_FILE) as f:
        lines = f.readlines()
    for line in lines[-20:]:
        print(f"  {DIM}{line.rstrip()}{RESET}")
    print()


def main():
    # Handle --log flag
    if "--log" in sys.argv:
        show_log()
        return

    # Ask for goal and timings
    os.system("clear")
    print(f"\n  {BOLD}🍅 Focus Timer{RESET}\n")
    try:
        raw = input(f"  How many focus sessions today? {DIM}[default: 4]{RESET} ").strip()
        goal = int(raw) if raw else 4
        if goal < 1:
            goal = 1
    except (ValueError, KeyboardInterrupt, EOFError):
        goal = 4

    try:
        raw = input(f"  How long per focus session? {DIM}[default: {WORK_MINUTES} min]{RESET} ").strip()
        work_minutes = int(raw) if raw else WORK_MINUTES
        if work_minutes < 1:
            work_minutes = 1
    except (ValueError, KeyboardInterrupt, EOFError):
        work_minutes = WORK_MINUTES

    try:
        raw = input(f"  How long for short breaks? {DIM}[default: {SHORT_BREAK} min]{RESET} ").strip()
        short_break = int(raw) if raw else SHORT_BREAK
        if short_break < 1:
            short_break = 1
    except (ValueError, KeyboardInterrupt, EOFError):
        short_break = SHORT_BREAK

    try:
        raw = input(f"  How long for long breaks? {DIM}[default: {LONG_BREAK} min]{RESET} ").strip()
        long_break = int(raw) if raw else LONG_BREAK
        if long_break < 1:
            long_break = 1
    except (ValueError, KeyboardInterrupt, EOFError):
        long_break = LONG_BREAK

    completed = 0
    session_num = 0

    # Intercept Ctrl-C at the top level gracefully
    def handle_exit(sig, frame):
        show_cursor()
        print(f"\n\n  {YELLOW}Goodbye! You completed {completed} session(s) today.{RESET}\n")
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_exit)

    while completed < goal:
        session_num += 1
        print_header(completed, goal)

        if not prompt(f"Press Enter to start focus session {session_num}  (Ctrl-C to quit)"):
            break

        # Work block
        ok = run_countdown(f"Focus — Session {session_num}", work_minutes, RED)
        if not ok:
            break

        log_session(f"Focus #{session_num}", work_minutes)
        completed += 1
        notify("Focus session complete!", f"Session {session_num} done — take a break.")

        if completed >= goal:
            break

        # Break block
        if session_num % SESSIONS_BEFORE_LONG == 0:
            break_label = "Long break"
            break_min = long_break
        else:
            break_label = "Short break"
            break_min = short_break

        print_header(completed, goal)
        if not prompt(f"Press Enter to start {break_label.lower()} ({break_min} min)  (skip: Ctrl-C)"):
            # Skipped break — keep going
            pass
        else:
            ok = run_countdown(break_label, break_min, GREEN)
            if not ok:
                pass  # interrupted break is fine, continue
            notify("Break over!", "Time to focus again.")

    print_header(completed, goal)
    print(f"  {BOLD}{GREEN}All {completed} session(s) complete — great work!{RESET}\n")
    log_session("--- Daily total ---", completed * WORK_MINUTES)
    print(f"  {DIM}Run with --log to see your history.{RESET}\n")


if __name__ == "__main__":
    main()
