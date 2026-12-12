
import numpy as np
import uvicorn
from io import StringIO
from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from config import DEFAULT_FS, FILTER_HIGH_FREQ
from signal_processor import process_biosignal
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

app = FastAPI(
    title="ECG Signal Processing Server",
    description="REST API для фильтрации и анализа ЭКГ",
    version="1.0.0"
)
@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "detail": exc.detail
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=422,
        content={
            "status": "error",
            "detail": "Некорректные параметры запроса"
        }
    )

@app.get("/")
def root():
    return {"status": "success"}


@app.post("/analyze")
async def analyze_signal(
    file: UploadFile = File(...),
    fs: float = Query(DEFAULT_FS),
    channel: int = Query(0, ge=0)
):

    if not file.filename or not file.filename.lower().endswith(
        (".txt", ".csv")
    ):
        raise HTTPException(
            status_code=400,
            detail="Разрешены только файлы TXT и CSV"
        )

    if not np.isfinite(fs) or fs <= 2 * FILTER_HIGH_FREQ:
        raise HTTPException(
            status_code=400,
            detail="Частота дискретизации должна быть выше 90 Гц"
        )

    try:
        contents = await file.read()
        text = contents.decode("utf-8-sig")

        # Проверяем наличие данных
        if not text.strip():
            raise ValueError("Файл не содержит данных")

        # Определяем разделитель столбцов
        if "," in text:
            delimiter = ","
        elif ";" in text:
            delimiter = ";"
        else:
            delimiter = None

        # Считываем числовые данные
        data = np.loadtxt(
            StringIO(text),
            delimiter=delimiter,
            ndmin=2
        )

        # Проверяем номер канала
        if channel >= data.shape[1]:
            raise ValueError(
                f"Канал {channel} отсутствует. "
                f"Количество каналов: {data.shape[1]}"
            )

        # Выбираем нужный канал
        raw_signal = data[:, channel].tolist()

        if not raw_signal:
            raise ValueError("Файл не содержит данных")

        if not np.all(np.isfinite(raw_signal)):
            raise ValueError("Сигнал содержит NaN или Infinity")

        result = process_biosignal(raw_signal, fs)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    return {
        "status": "success",
        "fs": fs,
        **result
    }


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)
