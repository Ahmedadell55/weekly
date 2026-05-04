from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
import logging

from schemas import MentalHealthInput
from mental_model import MentalHealthModel

# ==============================
# Logging
# ==============================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==============================
# App
# ==============================
app = FastAPI(
    title="Mental Health Assessment API",
    description="نظام تقييم الصحة النفسية باستخدام PHQ-9 & GAD-7",
    version="4.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ==============================
# CORS
# ==============================
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==============================
# Model (Singleton)
# ==============================
model = MentalHealthModel()

# ==============================
# Error Handlers
# ==============================
@app.exception_handler(ValidationError)
async def validation_error_handler(request: Request, exc: ValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "message": "Invalid input"},
    )

@app.exception_handler(Exception)
async def general_error_handler(request: Request, exc: Exception):
    logger.error(f"Unexpected error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"message": "Internal server error"},
    )

# ==============================
# Routes
# ==============================
@app.get("/", tags=["General"])
def home():
    return {
        "message": "🧠 Mental Health Assessment API",
        "version": "4.0.0",
        "endpoints": {
            "POST /predict": "تحليل الاستبيان",
            "GET  /health":  "حالة الـ API",
            "GET  /docs":    "Swagger UI",
        },
        "emergency": "🚨 في حالة الطوارئ اتصل 123",
    }

@app.get("/health", tags=["General"])
def health():
    return {"status": "ok", "version": "4.0.0"}

@app.post("/predict", tags=["Assessment"])
def predict(data: MentalHealthInput):
    """
    يحلل الاستبيان ويرجع:
    - critical_message (أول حاجة — رسالة طوارئ لو في خطر انتحاري)
    - PHQ-9 score & severity
    - GAD-7 score & severity
    - alerts & emergency flag
    - depression & anxiety advice
    """
    try:
        result = model.predict(data)
        return result
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail="Prediction failed")

# ==============================
# Run
# ==============================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)