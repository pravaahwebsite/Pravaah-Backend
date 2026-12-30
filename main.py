import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from src.users.router import user_routes
from src.fest.router import fest_routes

app = FastAPI(title="Pravaah 27")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv(
        "FRONTEND_ORIGINS", "https://pravaah27frontend.vercel.app"
    ).split(","),
    allow_methods=["GET", "POST", "PUT"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(user_routes)
app.include_router(fest_routes)


@app.exception_handler(IntegrityError)
async def conflict(request, exc):
    return JSONResponse({"detail": "Duplicate or invalid reference"}, 409)


@app.get("/health")
def health():
    return {"status": "ok"}
