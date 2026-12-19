from sound import play_chime
from storage import add_eye_break, add_work_seconds, get_today_stats, today_key
from ui import clear_console, countdown, format_hms, pause, print_padded

WORK_SECONDS = 20 * 60
PREP_SECONDS = 5
REST_SECONDS = 12
AUTO_NEXT_CYCLE_SECONDS = 3


def _make_header():
    current_day = today_key()
    base_worked, breaks = get_today_stats()
    day_start_elapsed = 0

    def _header(elapsed: int) -> str:
        nonlocal current_day, base_worked, breaks, day_start_elapsed
        now_day = today_key()
        if now_day != current_day:
            current_day = now_day
            base_worked, breaks = get_today_stats()
            day_start_elapsed = elapsed
        return (
            f"[*] Today: {format_hms(base_worked + (elapsed - day_start_elapsed))}"
            f" | Warm-up: {breaks}"
        )

    return _header


def _choose_work_mode() -> str | None:
    while True:
        clear_console()
        print("[<3] CICADA || ВЫБОР РЕЖИМА РАБОТЫ")
        print("\n[*] 1. Автоматический режим (всё запускается само, время идёт постоянно)")
        print("[*] 2. Ручной режим (подтверждение через Enter)")
        print("[*] 3. Назад в главное меню")

        match input("\n[?] Выберите режим (1-3): ").strip():
            case "1":
                play_chime("click")
                return "auto"
            case "2":
                play_chime("click")
                return "manual"
            case "3":
                play_chime("click")
                return None
            case _:
                play_chime("error")
                print("[!] Ошибка значения 0-0")
                pause()


def _run_focus_warmup(reps: int = 10) -> None:
    clear_console()
    print("[<3] CICADA // ИНСТРУКЦИЯ: ФОКУСИРОВКА ВБЛИЗИ И ВДАЛИ\n")
    print_padded(
        "Подойдите к окну. Сфокусируйтесь на любой точке на стекле "
        "(или на кончике пальца в 30 см от носа) на 5 секунд, затем переведите "
        "взгляд на далёкий объект за окном на 5 секунд. Повторим 10 раз.\n\n"
        "Низкий сигнал — смотрим БЛИЗКО.\n"
        "Высокий сигнал — смотрим ДАЛЕКО."
    )
    ans = input("\n[?] Нажать Enter для старта (или 0 чтобы пропустить): ").strip()
    play_chime("click")
    if ans == "0":
        return

    try:
        for i in range(1, reps + 1):
            play_chime("near")
            countdown(5, f"Подход {i}/{reps} | БЛИЗКО", on_progress=add_work_seconds)
            play_chime("far")
            countdown(5, f"Подход {i}/{reps} | ДАЛЕКО", on_progress=add_work_seconds)
        play_chime("done")
        worked_now, _ = get_today_stats()
        print(f"\n[<3] Первая часть разминки завершена! (Сегодня: {format_hms(worked_now)})")
    except KeyboardInterrupt:
        play_chime("click")
        print("\n[*] Разминка прервана.")


def _run_blinking_warmup(blinks: int = 10) -> None:
    print()
    print("[<3] CICADA // ИНСТРУКЦИЯ: ОСОЗНАННОЕ МОРГАНИЕ\n")
    print_padded(
        "При написании кода человек моргает в 3-4 раза реже нормы. "
        "Медленно и мягко закройте и откройте глаза 10 раз без усилий — "
        "это восстановит слёзную плёнку и уберёт сухость."
    )
    ans = input("\n[?] Нажать Enter для старта (или 0 чтобы пропустить): ").strip()
    play_chime("click")
    if ans == "0":
        return

    try:
        play_chime("start")
        print()
        countdown(
            blinks * 2,
            f"Медленно моргаем ({blinks} раз)",
            on_progress=add_work_seconds,
            header_fn=_make_header(),
        )
        play_chime("done")
        print("\n[<3] Можно работать дальше...")
    except KeyboardInterrupt:
        play_chime("click")
        print("\n[*] Разминка прервана.")


def _remind_warmup(cycle: int) -> bool:
    print("\n[*] --- НАПОМИНАНИЕ О РАЗМИНКЕ ---")
    print_padded(
        "Не забывайте 1-2 раза в день делать тренировку фокусировки "
        "(вблизи и вдали) и раз в час — осознанно медленно моргать."
    )
    if cycle % 3 == 0:
        print("\n[!] Прошёл час работы — сейчас особенно полезно размяться и поморгать.")

    print("\n[*] 1. Узнать инструкцию и начать разминку")
    print("[*] 2. Продолжить работу")
    print("[*] 3. Завершить работу (в главное меню)")

    choice = input("[?] Выберите действие (1-3, Enter = продолжить): ").strip()
    match choice:
        case "1":
            play_chime("click")
            _run_focus_warmup()
            _run_blinking_warmup()
            pause()
            return True
        case "3":
            play_chime("click")
            return False
        case "" | "2":
            play_chime("click")
            return True
        case _:
            play_chime("error")
            return True


def run_work_session() -> None:
    mode = _choose_work_mode()
    if mode is None:
        return

    is_auto = mode == "auto"
    mode_label = "АВТО" if is_auto else "РУЧНОЙ"
    cycle = 0

    while True:
        cycle += 1
        clear_console()
        print(f"[<3] CICADA || РЕЖИМ РАБОТЫ [{mode_label}]")
        print(f"[*] Начало работы.. в цикле {cycle}")
        print("[*] Ctrl+C — сохранить и выйти.\n")

        play_chime("start")
        try:
            countdown(
                WORK_SECONDS,
                "Timer",
                on_progress=add_work_seconds,
                header_fn=_make_header(),
            )
        except KeyboardInterrupt:
            play_chime("db_write")
            worked_now, _ = get_today_stats()
            print(f"[*] Работа остановлена. Время сохранено ({format_hms(worked_now)}).")
            pause()
            return

        play_chime("notify")
        print("\n[!] Прошло 20 минут! Отведите взгляд на объект от 6 метров.")
        try:
            if not is_auto:
                input("[?] Нажмите...")
                play_chime("click")

            print()
            countdown(
                PREP_SECONDS,
                "Переводим взгляд вдаль",
                on_progress=add_work_seconds,
                header_fn=_make_header(),
            )

            play_chime("start")
            print()
            countdown(
                REST_SECONDS,
                "Смотрим вдаль (расслабьте глаза)",
                on_progress=add_work_seconds,
                header_fn=_make_header(),
            )

            play_chime("done")
            total_breaks = add_eye_break()
            print(f"\n[<3] Отлично! Цилиарная мышца расслабилась. (Разминок сегодня: {total_breaks})")

            if is_auto:
                print()
                countdown(
                    AUTO_NEXT_CYCLE_SECONDS,
                    "Следующий цикл через",
                    on_progress=add_work_seconds,
                    header_fn=_make_header(),
                )
                continue
        except KeyboardInterrupt:
            play_chime("db_write")
            worked_now, _ = get_today_stats()
            print(f"\n[*] Таймер прерван. Время сохранено ({format_hms(worked_now)}).")
            pause()
            return

        if not _remind_warmup(cycle):
            return
