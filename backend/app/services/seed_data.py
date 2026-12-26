
import json
from pathlib import Path

from app.database import SessionLocal, engine, Base
from app.models import Restaurant, Dish

# Dataset location
DATASET_DIR = Path(__file__).resolve().parents[3] / "dataset"

def load_json(filename):
    file_path = DATASET_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def seed_database():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Avoid duplicate imports
        if db.query(Restaurant).first():
            print("Database already contains restaurants.")
            return

        restaurants = load_json("restaurants.json")
        dishes = load_json("dishes.json")

        for item in restaurants:
            db.add(Restaurant(**item))

        db.commit()
        print(f"Imported {len(restaurants)} restaurants.")

        for item in dishes:
            db.add(Dish(**item))

        db.commit()
        print(f"Imported {len(dishes)} dishes.")

        print("Dataset imported successfully!")

    except Exception as error:
        db.rollback()
        print("Import failed:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
