from fastapi import FastAPI

app = FastAPI(title="일본어 회화 코치")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
