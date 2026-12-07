import os
from pathlib import Path
import shutil
import sys
import textwrap
import time
from typing import Callable

from sound import play_chime

BASE_DIR = Path(__file__).resolve().parent

if os.name == "nt":
    os.system("")  # Включает поддержку ANSI-последовательностей в консоли Windows


def clear_console() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def pause(prompt: str = "\n[?] Нажмите Enter, чтобы продолжить...") -> None:
    input(prompt)
    play_chime("click")


def format_hms(seconds: int) -> str:
    total = max(0, int(seconds))
    hours, rem = divmod(total, 3600)
    mins, secs = divmod(rem, 60)
    return f"{hours:02d}:{mins:02d}:{secs:02d}"


def wrap_padded(text: str, margin: int = 2, max_width: int = 92) -> list[str]:
    cols = shutil.get_terminal_size((80, 24)).columns
    content_width = max(28, min(cols - margin * 2, max_width))
    pad = " " * margin
    result: list[str] = []

    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            result.append("")
            continue
        wrapped = textwrap.wrap(
            stripped,
            width=content_width,
            break_long_words=False,
            break_on_hyphens=False,
        )
        for line in wrapped:
            result.append(f"{pad}{line}{pad}")
    return result


def print_padded(text: str, margin: int = 2) -> None:
    for line in wrap_padded(text, margin=margin):
        print(line)


def show_paginated_text(title: str, text: str, margin: int = 2) -> None:
    page = 0
    while True:
        cols, rows = shutil.get_terminal_size((80, 24))
        lines = wrap_padded(text, margin=margin)
        lines_per_page = max(8, rows - 8)
        total_pages = max(1, (len(lines) + lines_per_page - 1) // lines_per_page)
        page = max(0, min(page, total_pages - 1))

        start = page * lines_per_page
        end = start + lines_per_page
        chunk = lines[start:end]

        clear_console()
        sep = "-" * max(30, min(cols - margin * 2, 92))
        pad = " " * margin
        print(f"{pad}{title}  [{page + 1}/{total_pages}]{pad}")
        print(f"{pad}{sep}{pad}")
        print()
        for line in chunk:
            print(line)
        print()
        print(f"{pad}{sep}{pad}")
        print(f"{pad}[Enter / d] Далее   [a] Назад   [q] В меню{pad}")

        cmd = input(f"{pad}[?] Команда: ").strip().lower()
        if cmd in {"", "d", "n", "в", "далее", "+"}:
            if page < total_pages - 1:
                page += 1
                play_chime("page")
            else:
                play_chime("click")
                return
        elif cmd in {"a", "p", "ф", "н", "назад", "-"}:
            if page > 0:
                page -= 1
                play_chime("page")
            else:
                play_chime("error")
        elif cmd in {"q", "0", "й", "выход"}:
            play_chime("click")
            return
        else:
            play_chime("error")


def countdown(
    seconds: int,
    label: str,
    on_progress: Callable[[int], None] | None = None,
    save_interval: int = 15,
    header_fn: Callable[[int], str] | None = None,
) -> int:
    start_time = time.monotonic()
    end_time = start_time + seconds
    last_saved = start_time
    last_shown = -1

    if header_fn is not None:
        sys.stdout.write(f"{header_fn(0)}\n[*] {label}: {format_hms(seconds)}   ")
        sys.stdout.flush()
        last_shown = seconds

    try:
        while True:
            now = time.monotonic()
            remaining = max(0, int(round(end_time - now)))
            elapsed = max(0, seconds - remaining)

            if on_progress is not None and (now - last_saved) >= save_interval:
                delta = int(now - last_saved)
                if delta > 0:
                    on_progress(delta)
                    last_saved += delta

            if remaining != last_shown:
                if header_fn is not None:
                    sys.stdout.write(
                        f"\r\033[1A\r{header_fn(elapsed)}   \n"
                        f"\r[*] {label}: {format_hms(remaining)}   "
                    )
                else:
                    sys.stdout.write(f"\r[*] {label}: {format_hms(remaining)}   ")
                sys.stdout.flush()
                last_shown = remaining

            if remaining <= 0:
                sys.stdout.write("\n")
                sys.stdout.flush()
                if on_progress is not None:
                    delta = int(round(end_time - last_saved))
                    if delta > 0:
                        on_progress(delta)
                return int(seconds)

            time.sleep(min(0.25, max(0.01, end_time - time.monotonic())))
    except KeyboardInterrupt:
        sys.stdout.write("\n")
        sys.stdout.flush()
        now = time.monotonic()
        if on_progress is not None:
            delta = int(now - last_saved)
            if delta > 0:
                on_progress(delta)
        raise