
import requests
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path

# Адрес нашего сервера
URL = "http://127.0.0.1:8001/analyze"

# Частота дискретизации
fs = 360

# Путь к исходному сигналу
file_path = Path(__file__).parent / "raw_signal.txt"

# Отправляем файл на сервер
with open(file_path, "rb") as file:
    response = requests.post(
        URL,
        params={"fs": fs},
        files={"file": file},
        timeout=30
    )

# Проверяем успешность запроса
print("HTTP-код:", response.status_code)

if response.status_code != 200:
    print("Ошибка:", response.text)
    raise SystemExit(1)

# Получаем JSON-ответ сервера
result = response.json()

# Извлекаем данные
raw_signal = np.array(result["raw_signal"])
filtered_signal = np.array(result["filtered_signal"])
pairs = result["detected_events"]
features = result["calculated_features"]

# Выводим рассчитанные параметры
print("Результаты анализа ЭКГ:")

for key, value in features.items():
    print(key, ":", value)

# Получаем индексы R и T
r_peaks = np.array(
    [pair[0] for pair in pairs], dtype=int
)

t_peaks = np.array(
    [pair[1] for pair in pairs], dtype=int
)

# Создаем временную шкалу
time = np.arange(len(raw_signal)) / result["fs"]

# Построение графиков
fig, axes = plt.subplots(
    2, 1, figsize=(14, 8), sharex=True
)

# Исходная ЭКГ
axes[0].plot(time, raw_signal, color="blue")
axes[0].set_title("Исходная ЭКГ")
axes[0].set_ylabel("Амплитуда, мВ")
axes[0].grid()

# Обработанная ЭКГ
axes[1].plot(time, filtered_signal,
             color="green", label="ЭКГ")

axes[1].scatter(
    time[r_peaks],
    filtered_signal[r_peaks],
    color="red",
    label="R-пики",
    zorder=3
)

axes[1].scatter(
    time[t_peaks],
    filtered_signal[t_peaks],
    color="blue",
    label="Зубцы T",
    zorder=3
)

axes[1].set_title("Результат обработки сервером")
axes[1].set_xlabel("Время, с")
axes[1].set_ylabel("Амплитуда, мВ")
axes[1].legend()
axes[1].grid()

plt.tight_layout()
plt.show()
