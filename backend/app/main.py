from fastapi import FastAPI

app = FastAPI(title="English Song Lyrics Search")


@app.get("/api/health")
def health():
    return {"status": "ok"}
