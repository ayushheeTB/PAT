from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import uvicorn
from routes import upload, analyze, portfolio, health, query

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="MCP Portfolio Analysis Server",
    description="Upload portfolio CSV files and get desired analysis",
    version="1.0.0"
)

# Add CORS middleware for web frontend compatibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(analyze.router) 
app.include_router(portfolio.router)
app.include_router(health.router)
app.include_router(query.router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)