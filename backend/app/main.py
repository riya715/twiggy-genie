from app.routes.ai_routes import router as ai_router
from app.routes.order_routes import router as order_router
from app.routes.cart_routes import router as cart_router
from app.routes.auth_routes import router as auth_router
from app.models import User
from app.routes.dish_routes import router as dish_router
from fastapi import FastAPI
from fastapi import Header
from app.database import Base, engine
from app.models import Restaurant, Dish
from app.routes.restaurant_routes import router as restaurant_router

Base.metadata.create_all(bind=engine)
Base.metadata.create_all(bind=engine)
app = FastAPI(
    title="Twiggy Commerce API",
    description="AI-powered food ordering platform",
    version="1.0.0"
)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://twiggy-genie-lac-xi.vercel.app"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register restaurant routes
app.include_router(restaurant_router)
app.include_router(dish_router)
app.include_router(auth_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(ai_router)
@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie!",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
@app.post("/admin/seed")
def seed_remote_database(x_seed_secret: str = Header(...)):
    import os
    import json
    from pathlib import Path
    from fastapi import HTTPException
    from app.database import SessionLocal
    from app.models import Restaurant, Dish

    expected_secret = os.getenv("SEED_SECRET")

    if not expected_secret or x_seed_secret != expected_secret:
        raise HTTPException(status_code=403, detail="Forbidden")

    db = SessionLocal()

    try:
        if db.query(Restaurant).first():
            return {"message": "Database already seeded"}

        dataset = Path(__file__).resolve().parents[2] / "dataset"

        with open(dataset / "restaurants.json") as f:
            restaurants = json.load(f)

        with open(dataset / "dishes.json") as f:
            dishes = json.load(f)

        db.add_all([Restaurant(**r) for r in restaurants])
        db.add_all([Dish(**d) for d in dishes])
        db.commit()

        return {
            "restaurants_imported": len(restaurants),
            "dishes_imported": len(dishes)
        }

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()