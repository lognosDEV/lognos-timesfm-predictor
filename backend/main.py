from __future__ import annotations

from fastapi import FastAPI

from backend.app.api.endpoints.predict import router as predict_router

app = FastAPI(title="Lognos TimesFM Predictive Engine")
app.include_router(predict_router)
