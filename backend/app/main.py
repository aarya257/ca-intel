from fastapi import FastAPI

app = FastAPI(title="CA Intel")

@app.get("/health")
def health():
    return {"status": "ok"}
