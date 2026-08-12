from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine, SessionLocal
from app.seed_data import seed_items_if_empty
from app.routers import auth, items, favorites, orders, chat, ml

app = FastAPI(
    title="AI Shopping Website API",
    description="Backend API for the AI-powered shopping website final project.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(items.router)
app.include_router(favorites.router)
app.include_router(orders.router)
app.include_router(chat.router)
app.include_router(ml.router)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_items_if_empty(db)
    finally:
        db.close()


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "AI Shopping Website API"}
