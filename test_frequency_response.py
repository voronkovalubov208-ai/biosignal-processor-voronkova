
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import cheby1, sosfreqz

from config import (
    FILTER_ORDER,
    FILTER_RIPPLE,
    FILTER_LOW_FREQ,
    FILTER_HIGH_FREQ
)

fs = 360

# Создаем фильтр с нашими параметрами
sos = cheby1(
    N=FILTER_ORDER,
    rp=FILTER_RIPPLE / 2,
    Wn=[FILTER_LOW_FREQ, FILTER_HIGH_FREQ],
    btype="bandpass",
    fs=fs,
    output="sos"
)

# Рассчитываем частотную характеристику
frequencies, response = sosfreqz(
    sos,
    worN=16384,
    fs=fs
)

# Учитываем двухпроходную фильтрацию
amplitude = np.abs(response) ** 2

# Переводим коэффициент передачи в децибелы
response_db = 20 * np.log10(
    np.maximum(amplitude, 1e-12)
)

# Выделяем полосу пропускания
mask = (
    (frequencies >= FILTER_LOW_FREQ)
    & (frequencies <= FILTER_HIGH_FREQ)
)

# Рассчитываем уровень пульсаций
ripple = (
    np.max(response_db[mask])
    - np.min(response_db[mask])
)

print("Пульсации в полосе пропускания:", ripple, "дБ")

# Построение графика
plt.figure(figsize=(12, 6))

plt.plot(frequencies, response_db)

plt.axvline(1, color="red", linestyle="--")
plt.axvline(45, color="red", linestyle="--")
plt.axhline(-0.5, color="green", linestyle="--")

plt.xlabel("Частота, Гц")
plt.ylabel("Коэффициент передачи, дБ")
plt.title("АЧХ фильтра Чебышева I рода")

plt.xlim(1, 45)
plt.ylim(-0.6, 0.1)

plt.grid()
plt.tight_layout()
plt.show()
