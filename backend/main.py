from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import joblib
import os
from typing import List, Dict, Optional

from api.routes import router as api_router
from core.config import settings
from models.model_loader import ModelLoader


app = FastAPI(
    title="Smart Grid AI API",
    description="Advanced AI Smart Grid Management System",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model loader
model_loader = ModelLoader()

@app.on_event("startup")
async def startup_event():
    """Initialize models on startup"""
    print("🤖 Initializing AI Models...")
    model_loader.load_all_models()
    print("✅ AI Models initialized successfully")

# Include API routes
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "message": "Smart Grid AI API",
        "version": "2.0.0",
        "status": "operational",
        "models_loaded": model_loader.list_loaded_models()
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "models": {
            name: "loaded" if model is not None else "not_loaded" 
            for name, model in model_loader.models.items()
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)