from fastapi import FastAPI

from app.api import cases
from app.db import models  # noqa: F401  (registers the tables)
from app.db.session import Base, engine

# Temporary: creates tables automatically. We'll replace this with Alembic migrations later.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="CA Intel")
app.include_router(cases.router)


@app.get("/health")
def health():
    return {"status": "ok"}
