
import requests

URL = "http://127.0.0.1:8001/analyze"

# Тестовые случаи
tests = [
    ("Пустой файл", "empty.txt", b"", 360),
    ("Текст вместо чисел", "text.txt", b"hello", 360),
    ("Неверное расширение", "signal.jpg", b"1\n2\n3", 360),
    ("Неверная частота", "signal.txt", b"1\n2\n3", 50),
    ("Отрицательная частота", "signal.txt", b"1\n2\n3", -100),
    ("Недопустимые значения", "signal.txt", b"1\nNaN\n3", 360),
    ("Слишком короткий сигнал", "signal.txt", b"1\n2\n3", 360)
]

passed = 0

for name, filename, content, fs in tests:

    response = requests.post(
        URL,
        params={"fs": fs},
        files={"file": (filename, content)},
        timeout=30
    )

    print("\nТест:", name)
    print("HTTP-код:", response.status_code)
    print("Ответ:", response.text)

    if response.status_code == 400:
        print("Тест пройден")
        passed += 1
    else:
        print("Тест не пройден")

print(f"\nПройдено тестов: {passed} из {len(tests)}")
