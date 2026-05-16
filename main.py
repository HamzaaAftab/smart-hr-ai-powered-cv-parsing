import os
from fastapi import FastAPI
import uvicorn

# Importing our database connection to ensure it initializes when server starts
from app.config.firebase_cfg import db
from app.api.routes import router as api_router

app = FastAPI(
    title="Smart HR API",
    description="AI-Powered CV Screening System Backend",
    version="1.0.0"
)

# Include API routes
app.include_router(api_router, prefix="/api", tags=["CV Analysis"])

@app.get("/health")
async def health_check():
    """
    Health check endpoint to verify server and DB status.
    """
    db_status = "connected" if db is not None else "disconnected"
    return {
        "status": "ok",
        "message": "Smart HR Backend is running!",
        "database": db_status
    }

if __name__ == "__main__":
    port = int(os.getenv("PORT", "7860"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
