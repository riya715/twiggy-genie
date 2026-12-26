
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.cart import CartItem
from app.models.order import Order, OrderItem
from app.models.restaurant import Restaurant
from app.models.user import User
from app.routes.auth_routes import get_current_user

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


@router.post("/checkout")
def checkout(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_items = db.query(CartItem).filter(
        CartItem.user_id == current_user.id
    ).all()

    if not cart_items:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty"
        )

    if not current_user.address or not current_user.address.strip():
        raise HTTPException(
            status_code=400,
            detail="Please add a delivery address before checkout"
        )

    total_amount = 0

    for item in cart_items:
        restaurant = db.query(Restaurant).join(
            Restaurant.dishes
        ).filter(
            Restaurant.dishes.any(id=item.dish_id)
        ).first()

        if not restaurant or not restaurant.is_open:
            raise HTTPException(
                status_code=400,
                detail=f"Restaurant for dish {item.dish_id} is closed or unavailable"
            )

        total_amount += item.dish.price * item.quantity

    try:
        new_order = Order(
            user_id=current_user.id,
            total_amount=total_amount,
            delivery_address=current_user.address,
            status="placed"
        )

        db.add(new_order)
        db.flush()

        for item in cart_items:
            order_item = OrderItem(
                order_id=new_order.id,
                dish_id=item.dish_id,
                quantity=item.quantity,
                price=item.dish.price
            )
            db.add(order_item)

        for item in cart_items:
            db.delete(item)

        db.commit()
        db.refresh(new_order)

        return {
            "message": "Order placed successfully",
            "order_id": new_order.id,
            "total_amount": new_order.total_amount,
            "status": new_order.status
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to place order"
        )


@router.get("/my-orders")
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    orders = db.query(Order).filter(
        Order.user_id == current_user.id
    ).order_by(Order.created_at.desc()).all()

    return [
        {
            "order_id": order.id,
            "total_amount": order.total_amount,
            "delivery_address": order.delivery_address,
            "status": order.status,
            "items": [
                {
                    "dish_id": item.dish_id,
                    "dish_name": item.dish.name,
                    "quantity": item.quantity,
                    "price": item.price
                }
                for item in order.items
            ]
        }
        for order in orders
    ]
@router.get("/preview")
def preview_order(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_items = db.query(CartItem).filter(
        CartItem.user_id == current_user.id
    ).all()

    if not cart_items:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty"
        )

    items = []
    total_amount = 0

    for item in cart_items:
        item_total = item.dish.price * item.quantity
        total_amount += item_total

        items.append({
            "dish_id": item.dish_id,
            "dish_name": item.dish.name,
            "quantity": item.quantity,
            "price": item.dish.price,
            "item_total": item_total
        })

    return {
        "items": items,
        "total_amount": total_amount,
        "delivery_address": current_user.address
    }


@router.get("/track/{order_id}")
def track_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return {
        "order_id": order.id,
        "status": order.status,
        "created_at": order.created_at,
        "total_amount": order.total_amount
    }


@router.put("/cancel/{order_id}")
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status != "placed":
        raise HTTPException(
            status_code=400,
            detail="Only placed orders can be cancelled"
        )

    order.status = "cancelled"
    db.commit()
    db.refresh(order)

    return {
        "message": "Order cancelled successfully",
        "order_id": order.id,
        "status": order.status
    }