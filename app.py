from fastapi import FastAPI
app = FastAPI(
    title="ECG Signal Processing Server",
    description="Сервер фильтрации и анализа ЭКГ",
    version="1.0.0"
)
@app.get("/")
def root():
    return {"status": "success"}
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)