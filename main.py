import time

try:
    import readline  # noqa: F401
except ImportError:
    pass

from numbers_app import run_numbers
from sound import play_chime
from storage import get_all_stats, get_created_at, get_today_stats, today_display
from ui import (
    BASE_DIR,
    clear_console,
    format_hms,
    pause,
    show_paginated_text,
)
from work_timer import run_work_session

HEALTH_GUIDE_PATHS = [BASE_DIR / "txt.txt", BASE_DIR / "txt_2.txt"]


def boot_sequence() -> None:
    clear_console()
    play_chime("boot")


def show_health_guide() -> None:
    guide_path = next((p for p in HEALTH_GUIDE_PATHS if p.exists()), None)
    if guide_path is None:
        clear_console()
        play_chime("error")
        print("[!] Файл txt.txt не найден oWo...")
        pause("\n[?] Нажмите Enter, чтобы вернуться в меню...")
        return

    play_chime("db_read")
    text = guide_path.read_text(encoding="utf-8")
    show_paginated_text("[<3] CICADA || ИНСТРУКЦИЯ ПО ЗДОРОВЬЮ ГЛАЗ", text)


def show_statistics() -> None:
    clear_console()
    stats = get_all_stats()
    today_sec, today_breaks = get_today_stats()

    total_sec = sum(int(day.get("work_seconds", 0)) for day in stats.values())
    total_breaks = sum(int(day.get("eye_breaks", 0)) for day in stats.values())

    print("[<3] CICADA || STATISTICS\n")
    print(f"[*] --- TODAY ({today_display()}) ---")
    print(f"  Coding time          : {format_hms(today_sec)}")
    print(f"  Warm-ups             : {today_breaks}")

    print("\n[*] --- ЗА ВСЁ ВРЕМЯ ---")
    print(f"  First launch         : {get_created_at()}")
    print(f"  Total coding time    : {format_hms(total_sec)}")
    print(f"  Total warm-ups       : {total_breaks}")

    if stats:
        print("\n[*] --- DAILY HISTORY (last 10) ---")
        print("  Date        | Code          | Warm-ups")
        print("  ------------+---------------+---------")
        for day in sorted(stats.keys(), reverse=True)[:10]:
            d_sec = int(stats[day].get("work_seconds", 0))
            d_brk = int(stats[day].get("eye_breaks", 0))
            print(f"  {day:<11} | {format_hms(d_sec):<13} | {d_brk}")
    else:
        print("\n[*] History is empty so far.. Запустите «Начать работу...»!")

    pause("\n[?] Нажмите Enter, чтобы вернуться в меню...")


def main() -> None:
    boot_sequence()

    while True:
        clear_console()
        today_sec, today_breaks = get_today_stats()
        print("[<3] CICADA XD450")
        print(f"[*] Date: {today_display()}")
        print(f"[*] Сегодня проведено за кодом: {format_hms(today_sec)} | Warm-ups: {today_breaks}")
        print("\n[*] --- ГЛАВНОЕ МЕНЮ ---")
        print("[*] 1. Project Numbers")
        print("[*] 2. Начать работу...")
        print("[*] 3. Инструкция по здоровью")
        print("[*] 4. Statistics")
        print("[*] 5. Exit")

        choice = input("[?] Choose an option (1-5): ").strip()
        match choice:
            case "1":
                play_chime("click")
                run_numbers()
            case "2":
                play_chime("click")
                run_work_session()
            case "3":
                play_chime("click")
                show_health_guide()
            case "4":
                play_chime("click")
                show_statistics()
            case "5":
                clear_console()
                print("[*-*] Exiting Cicada.")
                play_chime("exit", blocking=True)
                break
            case _:
                play_chime("error")
                print("[!] Ошибка значения 0-0")
                pause()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[*-*] Forced exit.")
        play_chime("exit", blocking=True)