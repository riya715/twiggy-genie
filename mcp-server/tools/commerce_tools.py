import httpx
import os
BASE_URL = "http://127.0.0.1:8000"


async def search_restaurants(city: str, cuisine: str = ""):
    params = {"city": city}

    if cuisine:
        params["cuisine"] = cuisine

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/restaurants/",
            params=params
        )
        response.raise_for_status()
        return response.json()


async def get_menu(restaurant_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/restaurants/{restaurant_id}/menu"
        )
        response.raise_for_status()
        return response.json()


async def search_dishes(
    name: str = "",
    veg_type: str = "",
    max_price: float = None
):
    params = {}

    if name:
        params["name"] = name

    if veg_type:
        veg_mapping = {
        "vegetarian": "veg",
        "vegan": "veg",
        "non-vegetarian": "nonveg",
        "non vegetarian": "nonveg",
        "egg": "egg"
    }

    params["veg_type"] = veg_mapping.get(
        veg_type.lower().strip(),
        veg_type.lower().strip()
    )

    if max_price is not None:
        params["max_price"] = max_price

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/dishes/",
            params=params
        )
        response.raise_for_status()
        return response.json()


async def get_dish_details(dish_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/dishes/{dish_id}"
        )
        response.raise_for_status()
        return response.json()





def get_auth_headers():
    token = os.getenv("TWIGGY_ACCESS_TOKEN")

    if not token:
        raise RuntimeError("Please log in to Twiggy Genie first.")

    return {"Authorization": f"Bearer {token}"}



async def add_to_cart(
    dish_id: str,
    quantity: int,
    access_token: str
):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/cart/add/{dish_id}",
            params={"quantity": quantity},
            headers={
                "Authorization": f"Bearer {access_token}"
            }
        )
        response.raise_for_status()
        return response.json()



async def view_cart(access_token: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/cart/",
            headers={
                "Authorization": f"Bearer {access_token}"
            }
        )
        response.raise_for_status()
        return response.json()


async def place_order():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/orders/checkout",
            headers=get_auth_headers()
        )
        response.raise_for_status()
        return response.json()


async def preview_order(access_token: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/orders/preview",
            headers={
                "Authorization": f"Bearer {access_token}"
            }
        )
        response.raise_for_status()
        return response.json()


async def track_order(order_id: int):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/orders/track/{order_id}",
            headers=get_auth_headers()
        )
        response.raise_for_status()
        return response.json()


async def cancel_order(order_id: int):
    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{BASE_URL}/orders/cancel/{order_id}",
            headers=get_auth_headers()
        )
        response.raise_for_status()
        return response.json()
