
import wfdb
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Загрузка записи ЭКГ из базы MIT-BIH
record = wfdb.rdrecord(
    "100",
    pn_dir="mitdb",
    sampto=3600
)

# Выбор первого канала
ecg = record.p_signal[:, 0]

# Частота дискретизации
fs = record.fs

# Формирование временной шкалы
time = np.arange(len(ecg)) / fs

# Сохранение исходного сигнала
Path("test_data").mkdir(exist_ok=True)
np.savetxt("test_data/raw_signal.txt", ecg)

print("Частота дискретизации:", fs, "Гц")
print("Количество отсчетов:", len(ecg))
print("Длительность:", len(ecg) / fs, "с")
print("Отведение:", record.sig_name[0])

# Построение графика ЭКГ
plt.figure(figsize=(14, 5))
plt.plot(time, ecg, color="blue")
plt.xlabel("Время, с")
plt.ylabel("Амплитуда, мВ")
plt.title("Исходный сигнал ЭКГ")
plt.grid()
plt.tight_layout()
plt.show()
