from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import cases
from app.db import models  # noqa: F401  (registers the tables)
from app.db.session import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="CA Intel")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(cases.router)


@app.get("/health")
def health():
    return {"status": "ok"}