from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

from auth.routes import router as auth_router
from notes.routes import router as notes_router
from database.connection import connect_db, disconnect_db

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Notes API",
    description="A simple notes API with JWT authentication",
    version="1.0.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React/Vite dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(notes_router, prefix="/notes", tags=["Notes"])

@app.on_event("startup")
async def startup():
    await connect_db()

@app.on_event("shutdown") 
async def shutdown():
    await disconnect_db()

@app.get("/")
async def root():
    return {
        "message": "Notes API is running!",
        "docs": "/docs",
        "redoc": "/redoc"
    }