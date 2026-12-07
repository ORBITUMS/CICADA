import io
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import wave


def _wave_sample(phase: float, wave_type: str, duty: float) -> float:
    if wave_type == "triangle":
        return 1.0 - 4.0 * abs(phase - 0.5)
    if wave_type == "soft_square":
        return math.tanh(2.2 * math.sin(2.0 * math.pi * phase))
    if wave_type == "sine":
        return math.sin(2.0 * math.pi * phase)
    return 1.0 if phase < duty else -1.0


def _generate_retro_wav(
    notes: list[tuple[float, float]],
    sample_rate: int = 22050,
    volume: float = 0.12,
    duty: float = 0.5,
    wave_type: str = "square",
    fade_ms: float = 12.0,
) -> bytes:
    """Генерирует ретро-звук (PC Speaker / старый терминал) с мягкой огибающей."""
    frames = bytearray()
    for freq, duration in notes:
        total_samples = max(1, int(sample_rate * duration))
        if freq <= 0:
            frames.extend(b"\x00\x00" * total_samples)
            continue

        fade = max(1, min(total_samples // 3, int(sample_rate * (fade_ms / 1000.0))))
        period = sample_rate / freq

        for i in range(total_samples):
            env = 1.0
            if i < fade:
                env = i / fade
            elif i > total_samples - fade:
                env = (total_samples - i) / fade

            phase = (i % period) / period
            raw = _wave_sample(phase, wave_type, duty)
            value = int(max(-1.0, min(1.0, raw * volume * env)) * 32767)
            frames.extend(struct.pack("<h", value))

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(frames)
    return buf.getvalue()


def _play_wav_bytes(wav_data: bytes) -> None:
    try:
        if os.name == "nt":
            import winsound

            winsound.PlaySound(wav_data, winsound.SND_MEMORY)
            return

        player = shutil.which("paplay") or shutil.which("aplay") or shutil.which("afplay")
        if player:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                tmp.write(wav_data)
                tmp_path = tmp.name
            try:
                subprocess.run(
                    [player, tmp_path],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                )
            finally:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
            return
    except Exception:
        pass

    sys.stdout.write("\a")
    sys.stdout.flush()


# (ноты [(частота_Гц, длительность_сек)], громкость, скважность, тип_волны, fade_ms)
PRESETS: dict[str, tuple[list[tuple[float, float]], float, float, str, float]] = {
    "boot": (
        [
            (330.0, 0.05), (0.0, 0.02),
            (440.0, 0.05), (0.0, 0.02),
            (554.37, 0.06), (0.0, 0.03),
            (659.25, 0.14),
        ],
        0.10,
        0.5,
        "triangle",
        18.0,
    ),
    "exit": (
        [
            (554.37, 0.06), (0.0, 0.02),
            (440.0, 0.07), (0.0, 0.02),
            (329.63, 0.14),
        ],
        0.10,
        0.5,
        "triangle",
        20.0,
    ),
    "error": (
        [(260.0, 0.08), (0.0, 0.03), (205.0, 0.12)],
        0.11,
        0.5,
        "triangle",
        18.0,
    ),
    "start": (
        [(440.0, 0.07), (0.0, 0.02), (587.33, 0.11)],
        0.10,
        0.5,
        "triangle",
        18.0,
    ),
    "done": (
        [
            (523.25, 0.07), (0.0, 0.02),
            (659.25, 0.07), (0.0, 0.02),
            (783.99, 0.14),
        ],
        0.10,
        0.5,
        "triangle",
        18.0,
    ),
    "near": ([(392.0, 0.10)], 0.10, 0.5, "triangle", 20.0),
    "far": ([(587.33, 0.10)], 0.10, 0.5, "triangle", 20.0),
    "notify": (
        [
            (659.25, 0.09), (0.0, 0.05),
            (659.25, 0.09), (0.0, 0.05),
            (880.0, 0.16),
        ],
        0.11,
        0.5,
        "soft_square",
        16.0,
    ),
    "click": ([(980.0, 0.022)], 0.10, 0.35, "square", 4.0),
    "page": ([(760.0, 0.018), (0.0, 0.015), (940.0, 0.020)], 0.09, 0.35, "square", 4.0),
    "db_read": (
        [
            (580.0, 0.016), (0.0, 0.012),
            (820.0, 0.016), (0.0, 0.012),
            (700.0, 0.016), (0.0, 0.012),
            (1040.0, 0.020),
        ],
        0.09,
        0.25,
        "square",
        3.0,
    ),
    "db_write": (
        [
            (740.0, 0.018), (0.0, 0.012),
            (600.0, 0.018), (0.0, 0.012),
            (900.0, 0.018), (0.0, 0.012),
            (1160.0, 0.024),
        ],
        0.09,
        0.25,
        "square",
        3.0,
    ),
}

_WAV_CACHE: dict[str, bytes] = {}


def play_chime(kind: str = "click", blocking: bool = False) -> None:
    if kind not in _WAV_CACHE:
        notes, vol, duty, wave_type, fade_ms = PRESETS.get(kind, PRESETS["click"])
        _WAV_CACHE[kind] = _generate_retro_wav(
            notes,
            volume=vol,
            duty=duty,
            wave_type=wave_type,
            fade_ms=fade_ms,
        )

    wav_data = _WAV_CACHE[kind]
    if blocking:
        _play_wav_bytes(wav_data)
    else:
        threading.Thread(target=_play_wav_bytes, args=(wav_data,), daemon=True).start()