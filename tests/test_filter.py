
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

from signal_processor import filter_signal

# Корневая папка проекта
BASE_DIR = Path(__file__).resolve().parent.parent

# Частота дискретизации
fs = 360

# Загрузка исходного сигнала
raw_signal = np.loadtxt(
    BASE_DIR / "test_data" / "raw_signal.txt"
)

# Фильтрация
filtered_signal = filter_signal(raw_signal, fs)

# Сохранение отфильтрованного сигнала
np.savetxt(
    BASE_DIR / "test_data" / "filtered_signal.txt",
    filtered_signal
)

# Временная шкала
time = np.arange(len(raw_signal)) / fs

# Построение графиков
fig, axes = plt.subplots(
    2, 1, figsize=(14, 8), sharex=True
)

axes[0].plot(time, raw_signal, color="blue")
axes[0].set_title("Исходный сигнал ЭКГ")
axes[0].set_ylabel("Амплитуда, мВ")
axes[0].grid()

axes[1].plot(time, filtered_signal, color="green")
axes[1].set_title("ЭКГ после фильтра Чебышева I рода")
axes[1].set_xlabel("Время, с")
axes[1].set_ylabel("Амплитуда, мВ")
axes[1].grid()

plt.tight_layout()
plt.show()

