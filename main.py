from fastapi import FastAPI
import uvicorn

# Importing our database connection to ensure it initializes when server starts
from app.config.firebase_cfg import db

app = FastAPI(
    title="Smart HR API",
    description="AI-Powered CV Screening System Backend",
    version="1.0.0"
)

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
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
