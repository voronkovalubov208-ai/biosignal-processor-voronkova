
import numpy as np
from scipy.signal import cheby1, sosfiltfilt
from scipy.signal import find_peaks
from config import R_MIN_DISTANCE, R_PROMINENCE_FACTOR
from config import T_WINDOW_START, T_WINDOW_END

from config import (
    DEFAULT_FS,
    FILTER_LOW_FREQ,
    FILTER_HIGH_FREQ,
    FILTER_RIPPLE,
    FILTER_ORDER
)


def filter_signal(
    raw_data: np.ndarray,
    fs: float = DEFAULT_FS
) -> np.ndarray:

    raw_data = np.asarray(raw_data, dtype=float)

    if not np.isfinite(fs) or fs <= 2 * FILTER_HIGH_FREQ:
        raise ValueError(
            "Частота дискретизации должна быть выше 90 Гц"
        )

    # Создание полосового фильтра Чебышева I рода
    sos = cheby1(
        N=FILTER_ORDER,
        rp=FILTER_RIPPLE / 2,
        Wn=[FILTER_LOW_FREQ, FILTER_HIGH_FREQ],
        btype="bandpass",
        fs=fs,
        output="sos"
    )

    # Фильтрация без фазового сдвига
    # Минимальная длина сигнала для двухпроходной фильтрации
    padlen = 3 * (
            2 * len(sos) + 1
            - min(
        np.sum(sos[:, 2] == 0),
        np.sum(sos[:, 5] == 0)
    )
    )

    if len(raw_data) <= padlen:
        raise ValueError(
            f"Слишком короткий сигнал. "
            f"Необходимо минимум {padlen + 1} отсчетов"
        )
    filtered_data = sosfiltfilt(sos, raw_data)

    return filtered_data

def detect_r_peaks(
    filtered_data: np.ndarray,
    fs: float = DEFAULT_FS
) -> np.ndarray:

    # Минимальное расстояние между пиками
    min_distance = int(R_MIN_DISTANCE * fs)

    # Определяем характерный диапазон амплитуд
    signal_range = (
        np.percentile(filtered_data, 99)
        - np.percentile(filtered_data, 1)
    )

    # Рассчитываем порог выраженности пиков
    prominence = R_PROMINENCE_FACTOR * signal_range

    # Обнаруживаем R-пики
    r_peaks, properties = find_peaks(
        filtered_data,
        distance=min_distance,
        prominence=prominence
    )

    return r_peaks

def detect_t_peaks(
    filtered_data: np.ndarray,
    r_peaks: np.ndarray,
    fs: float = DEFAULT_FS
) -> list:

    # Перевод границ окна в отсчеты
    start_offset = int(np.ceil(T_WINDOW_START * fs))
    end_offset = int(np.floor(T_WINDOW_END * fs))

    # Список пар индексов R и T
    pairs = []

    for r in r_peaks:

        # Определяем границы окна поиска
        start = r + start_offset
        end = r + end_offset

        # Пропускаем неполные окна в конце записи
        if end >= len(filtered_data):
            continue

        # Выделяем участок сигнала
        window = filtered_data[start:end + 1]

        # Находим индекс максимума в окне
        t = start + np.argmax(window)

        # Сохраняем пару индексов
        pairs.append([int(r), int(t)])

    return pairs

def extract_features(
    filtered_data: np.ndarray,
    pairs: list,
    fs: float = DEFAULT_FS
) -> dict:

    # Проверяем наличие пар R и T
    if not pairs:
        raise ValueError("Не обнаружены пары R и T")

    # Получаем индексы зубцов R и T
    r_indices = np.array([pair[0] for pair in pairs])
    t_indices = np.array([pair[1] for pair in pairs])

    # Рассчитываем интервалы R-T в миллисекундах
    rt_intervals = (t_indices - r_indices) / fs * 1000

    # Получаем амплитуды зубцов R и T
    r_amplitudes = filtered_data[r_indices]
    t_amplitudes = filtered_data[t_indices]

    # Рассчитываем средние значения
    mean_rt = np.mean(rt_intervals)
    mean_r = np.mean(r_amplitudes)
    mean_t = np.mean(t_amplitudes)

    # Рассчитываем отношение амплитуд
    if np.isclose(mean_t, 0):
        ratio = None
    else:
        ratio = float(mean_r / mean_t)

    return {
        "mean_rt_ms": float(mean_rt),
        "mean_r_amplitude": float(mean_r),
        "mean_t_amplitude": float(mean_t),
        "r_t_amplitude_ratio": ratio
    }

def process_biosignal(
    raw_signal_list: list,
    fs: float = DEFAULT_FS
) -> dict:

    # Преобразование исходных данных в массив
    raw_data = np.asarray(raw_signal_list, dtype=float)

    # Фильтрация сигнала
    filtered_data = filter_signal(raw_data, fs)

    # Обнаружение R-пиков
    r_peaks = detect_r_peaks(filtered_data, fs)

    # Обнаружение зубцов T
    pairs = detect_t_peaks(filtered_data, r_peaks, fs)

    # Расчет параметров
    features = extract_features(filtered_data, pairs, fs)

    # Формирование результата
    return {
        "raw_signal": raw_data.tolist(),
        "filtered_signal": filtered_data.tolist(),
        "detected_events": pairs,
        "calculated_features": features
    }

