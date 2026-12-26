
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Dish

router = APIRouter(
    prefix="/dishes",
    tags=["Dishes"]
)


@router.get("/")
def search_dishes(
    name: str = None,
    veg_type: str = None,
    jain_friendly: bool = None,
    max_price: float = None,
    max_spice: int = None,
    exclude_allergen: str = None,
    db: Session = Depends(get_db)
):
    query = db.query(Dish)

    if name:
        query = query.filter(Dish.name.ilike(f"%{name}%"))

    if veg_type:
        query = query.filter(Dish.veg_type == veg_type.lower())

    if jain_friendly is not None:
        query = query.filter(Dish.jain_friendly == jain_friendly)

    if max_price is not None:
        query = query.filter(Dish.price <= max_price)

    if max_spice is not None:
        query = query.filter(Dish.spice_level <= max_spice)

    dishes = query.all()

    if exclude_allergen:
        allergen = exclude_allergen.lower()
        dishes = [
            dish for dish in dishes
            if allergen not in [
                item.lower() for item in (dish.allergens or [])
            ]
        ]

    return dishes
@router.get("/{dish_id}")
def get_dish_details(
    dish_id: str,
    db: Session = Depends(get_db)
):
    dish = db.query(Dish).filter(
        Dish.id == dish_id
    ).first()

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    return {
        "id": dish.id,
        "name": dish.name,
        "restaurant_id": dish.restaurant_id,
        "veg_type": dish.veg_type,
        "jain_friendly": dish.jain_friendly,
        "spice_level": dish.spice_level,
        "allergens": dish.allergens,
        "price": dish.price,
        "prep_minutes": dish.prep_minutes,
        "rating": dish.rating
    }