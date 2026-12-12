
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from signal_processor import (
    filter_signal,
    detect_r_peaks,
    detect_t_peaks
)
from signal_processor import (
    filter_signal,
    detect_r_peaks,
    detect_t_peaks,
    extract_features
)

fs = 360

# Загрузка и фильтрация ЭКГ
BASE_DIR = Path(__file__).resolve().parent.parent

raw_signal = np.loadtxt(
    BASE_DIR / "test_data" / "raw_signal.txt"
)
filtered_signal = filter_signal(raw_signal, fs)

# Обнаружение R и T
r_peaks = detect_r_peaks(filtered_signal, fs)
pairs = detect_t_peaks(filtered_signal, r_peaks, fs)
features = extract_features(filtered_signal, pairs, fs)

print("Средний интервал R-T, мс:",
      features["mean_rt_ms"])

print("Средняя амплитуда R, мВ:",
      features["mean_r_amplitude"])

print("Средняя амплитуда T, мВ:",
      features["mean_t_amplitude"])

print("Отношение амплитуд R/T:",
      features["r_t_amplitude_ratio"])
# Получаем индексы зубцов T
t_peaks = np.array([pair[1] for pair in pairs], dtype=int)

# Вывод результатов
print("Количество R-пиков:", len(r_peaks))
print("Количество зубцов T:", len(t_peaks))
print("Пары индексов R и T:", pairs)

# Временная шкала
time = np.arange(len(raw_signal)) / fs

# Построение графика
plt.figure(figsize=(14, 5))

plt.plot(time, filtered_signal,
         color="green", label="ЭКГ")

plt.scatter(
    time[r_peaks],
    filtered_signal[r_peaks],
    color="red",
    label="R-пики",
    zorder=3
)

plt.scatter(
    time[t_peaks],
    filtered_signal[t_peaks],
    color="blue",
    label="Зубцы T",
    zorder=3
)

plt.xlabel("Время, с")
plt.ylabel("Амплитуда, мВ")
plt.title("Обнаружение зубцов R и T")
plt.legend()
plt.grid()
plt.tight_layout()
plt.show()
