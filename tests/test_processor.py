
import numpy as np
from signal_processor import process_biosignal
from pathlib import Path

# Загрузка исходной ЭКГ
BASE_DIR = Path(__file__).resolve().parent.parent

raw_signal = np.loadtxt(
    BASE_DIR / "test_data" / "raw_signal.txt"
)

# Запуск полного алгоритма обработки
result = process_biosignal(raw_signal.tolist(), fs=360)

# Вывод рассчитанных параметров
print("Результаты обработки:")

for key, value in result["calculated_features"].items():
    print(key, ":", value)

print("Количество исходных отсчетов:",
      len(result["raw_signal"]))

print("Количество отфильтрованных отсчетов:",
      len(result["filtered_signal"]))

print("Количество пар R-T:",
      len(result["detected_events"]))
