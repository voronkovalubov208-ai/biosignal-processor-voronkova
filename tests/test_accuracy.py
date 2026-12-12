
import wfdb
import numpy as np
from pathlib import Path
from signal_processor import filter_signal, detect_r_peaks

fs = 360

# Загрузка исходной ЭКГ
BASE_DIR = Path(__file__).resolve().parent.parent

raw_signal = np.loadtxt(
    BASE_DIR / "test_data" / "raw_signal.txt"
)

# Фильтрация и обнаружение R-пиков
filtered_signal = filter_signal(raw_signal, fs)
r_peaks = detect_r_peaks(filtered_signal, fs)

# Загрузка экспертной разметки MIT-BIH
annotation = wfdb.rdann(
    "100",
    "atr",
    pn_dir="mitdb",
    sampto=len(raw_signal)
)

# Оставляем только аннотации сердечных сокращений
beat_symbols = {
    "N", "L", "R", "B", "A", "a", "J",
    "S", "V", "r", "F", "e", "j", "n",
    "E", "/", "f", "Q", "?"
}

reference_peaks = np.array([
    sample
    for sample, symbol in zip(
        annotation.sample, annotation.symbol
    )
    if symbol in beat_symbols
], dtype=int)

# Допустимое отклонение — 50 мс
tolerance = int(0.05 * fs)

matched = set()
tp = 0

# Сравнение обнаруженных и эталонных пиков
for peak in r_peaks:
    candidates = [
        i for i, ref in enumerate(reference_peaks)
        if i not in matched
        and abs(peak - ref) <= tolerance
    ]

    if candidates:
        closest = min(
            candidates,
            key=lambda i: abs(peak - reference_peaks[i])
        )

        matched.add(closest)
        tp += 1

fp = len(r_peaks) - tp
fn = len(reference_peaks) - tp

# Расчет метрик
sensitivity = tp / (tp + fn) if tp + fn else 0
precision = tp / (tp + fp) if tp + fp else 0

print("Эталонные пики:", reference_peaks)
print("Обнаруженные пики:", r_peaks)

print("TP:", tp)
print("FP:", fp)
print("FN:", fn)

print(f"Чувствительность: {sensitivity:.2%}")
print(f"Precision: {precision:.2%}")
