from datetime import date, datetime
import json
from pathlib import Path
from typing import Any

from sound import play_chime

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data.json"
LEGACY_PATH = BASE_DIR / "Numbers.json"
MAX_SLOTS = 200

_CACHE: dict[str, Any] | None = None


def _file_created_iso(path: Path | None = None) -> str:
    if path is not None and path.exists():
        st = path.stat()
        ts = getattr(st, "st_birthtime", min(st.st_ctime, st.st_mtime))
        return datetime.fromtimestamp(ts).isoformat(timespec="seconds")
    return datetime.now().isoformat(timespec="seconds")


def _default_data() -> dict[str, Any]:
    return {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "numbers": [""] * MAX_SLOTS,
        "stats": {},
    }


def _normalize_data(raw: Any, source_path: Path | None = None) -> tuple[dict[str, Any], bool]:
    changed = False
    if isinstance(raw, list):
        numbers = [str(item) for item in raw[:MAX_SLOTS]]
        if len(numbers) < MAX_SLOTS:
            numbers.extend([""] * (MAX_SLOTS - len(numbers)))
        return {
            "created_at": _file_created_iso(source_path),
            "numbers": numbers,
            "stats": {},
        }, True

    if not isinstance(raw, dict):
        return _default_data(), True

    created_at = raw.get("created_at")
    if not isinstance(created_at, str) or not created_at.strip():
        created_at = _file_created_iso(source_path)
        changed = True

    numbers = raw.get("numbers")
    if not isinstance(numbers, list):
        numbers = [""] * MAX_SLOTS
        changed = True
    else:
        numbers = [str(item) for item in numbers[:MAX_SLOTS]]
        if len(numbers) < MAX_SLOTS:
            numbers.extend([""] * (MAX_SLOTS - len(numbers)))
            changed = True

    stats = raw.get("stats")
    if not isinstance(stats, dict):
        stats = {}
        changed = True

    return {
        "created_at": created_at,
        "numbers": numbers,
        "stats": stats,
    }, changed


def load_data(with_sound: bool = False) -> dict[str, Any]:
    global _CACHE
    if _CACHE is not None:
        if with_sound:
            play_chime("db_read")
        return _CACHE

    if not DATA_PATH.exists():
        if LEGACY_PATH.exists():
            raw = json.loads(LEGACY_PATH.read_text(encoding="utf-8"))
            data, _ = _normalize_data(raw, source_path=LEGACY_PATH)
            save_data(data, with_sound=with_sound)
            return data
        data = _default_data()
        save_data(data, with_sound=with_sound)
        return data

    if with_sound:
        play_chime("db_read")

    try:
        raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        data = _default_data()
        save_data(data, with_sound=False)
        return data

    data, changed = _normalize_data(raw, source_path=DATA_PATH)
    _CACHE = data
    if changed:
        save_data(data, with_sound=False)
    return data


def save_data(data: dict[str, Any], with_sound: bool = False) -> None:
    global _CACHE
    _CACHE = data
    if with_sound:
        play_chime("db_write")
    DATA_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def today_key() -> str:
    return date.today().isoformat()


def today_display() -> str:
    return date.today().strftime("%d.%m.%Y")


def get_created_at() -> str:
    data = load_data(with_sound=False)
    raw = data.get("created_at", "")
    try:
        return datetime.fromisoformat(raw).strftime("%d.%m.%Y %H:%M")
    except ValueError:
        return raw or today_display()


def _ensure_today(data: dict[str, Any]) -> dict[str, int]:
    key = today_key()
    entry = data["stats"].get(key)
    if not isinstance(entry, dict):
        entry = {"work_seconds": 0, "eye_breaks": 0}
        data["stats"][key] = entry
    entry.setdefault("work_seconds", 0)
    entry.setdefault("eye_breaks", 0)
    return entry


def add_work_seconds(seconds: int) -> int:
    if seconds <= 0:
        return get_today_stats()[0]
    data = load_data(with_sound=False)
    entry = _ensure_today(data)
    entry["work_seconds"] = int(entry["work_seconds"]) + int(seconds)
    save_data(data, with_sound=False)
    return entry["work_seconds"]


def add_eye_break() -> int:
    data = load_data(with_sound=False)
    entry = _ensure_today(data)
    entry["eye_breaks"] = int(entry["eye_breaks"]) + 1
    save_data(data, with_sound=True)
    return entry["eye_breaks"]


def get_today_stats() -> tuple[int, int]:
    data = load_data(with_sound=False)
    entry = data["stats"].get(today_key(), {})
    return int(entry.get("work_seconds", 0)), int(entry.get("eye_breaks", 0))


def get_all_stats() -> dict[str, dict[str, int]]:
    data = load_data(with_sound=True)
    return data.get("stats", {})