
import numpy as np
import matplotlib.pyplot as plt

from signal_processor import filter_signal

# Частота дискретизации
fs = 360

# Считываем исходный сигнал из файла
raw_signal = np.loadtxt("test_data/raw_signal.txt")

# Вызываем нашу функцию фильтрации
filtered_signal = filter_signal(raw_signal, fs)

# Сохраняем отфильтрованный сигнал в отдельный файл
np.savetxt("test_data/filtered_signal.txt", filtered_signal)

# Создаем временную шкалу
time = np.arange(len(raw_signal)) / fs

# Создаем два графика
fig, axes = plt.subplots(2, 1, figsize=(14, 8), sharex=True)

# Исходный сигнал
axes[0].plot(time, raw_signal, color="blue")
axes[0].set_title("Исходный сигнал ЭКГ")
axes[0].set_ylabel("Амплитуда, мВ")
axes[0].grid()

# Отфильтрованный сигнал
axes[1].plot(time, filtered_signal, color="green")
axes[1].set_title("ЭКГ после фильтра Чебышева I рода")
axes[1].set_xlabel("Время, с")
axes[1].set_ylabel("Амплитуда, мВ")
axes[1].grid()

plt.tight_layout()
plt.show()
