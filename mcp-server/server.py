
from mcp.server.fastmcp import FastMCP, Context

from tools.commerce_tools import (
    search_restaurants as search_restaurants_api,
    get_menu as get_menu_api,
    search_dishes as search_dishes_api,
    add_to_cart as add_to_cart_api,
    view_cart as view_cart_api,
    preview_order as preview_order_api,
    place_order as place_order_api,
    track_order as track_order_api,
    cancel_order as cancel_order_api,
)

# Initialize Streamable HTTP MCP server
mcp = FastMCP(
    "Twiggy Genie",
    host="0.0.0.0",
    port=8001,
    streamable_http_path="/mcp",
    stateless_http=True
)


@mcp.tool()
async def search_restaurants(city: str, cuisine: str = ""):
    """Search restaurants by city and optional cuisine."""
    return await search_restaurants_api(city, cuisine)


@mcp.tool()
async def get_menu(restaurant_id: str):
    """Get a restaurant's menu."""
    return await get_menu_api(restaurant_id)


@mcp.tool()
async def search_dishes(
    name: str = "",
    veg_type: str = "",
    max_price: float = None
):
    """Search dishes by name, dietary preference and maximum price."""
    return await search_dishes_api(name, veg_type, max_price)


@mcp.tool()
async def add_to_cart(
    dish_id: str,
    quantity: int,
    ctx: Context
):
    """Add a dish to the authenticated user's cart."""
    request = ctx.request_context.request
    print("MCP REQUEST:", request)
    print("MCP AUTH HEADER PRESENT:", bool(
    request and request.headers.get("authorization")
))
    if request is None:
        raise RuntimeError("Unable to access authentication context.")

    auth_header = request.headers.get("authorization", "")

    if not auth_header.startswith("Bearer "):
        raise RuntimeError("User authentication token is missing.")

    access_token = auth_header.replace("Bearer ", "", 1)

    return await add_to_cart_api(
        dish_id,
        quantity,
        access_token
    )


@mcp.tool()
async def view_cart(ctx: Context):
    """View the authenticated user's cart."""
    request = ctx.request_context.request
    print("MCP REQUEST:", request)
    print("MCP AUTH HEADER PRESENT:", bool(
    request and request.headers.get("authorization")
))
    if request is None:
        raise RuntimeError("Unable to access authentication context.")

    auth_header = request.headers.get("authorization", "")

    if not auth_header.startswith("Bearer "):
        raise RuntimeError("User authentication token is missing.")

    access_token = auth_header.replace("Bearer ", "", 1)

    return await view_cart_api(access_token)


@mcp.tool()
async def preview_order(ctx: Context):
    request = ctx.request_context.request
    auth_header = request.headers.get("authorization", "")

    if not auth_header.startswith("Bearer "):
        raise ValueError("User authentication token is missing.")

    access_token = auth_header.replace("Bearer ", "", 1)

    return await preview_order_api(access_token)


@mcp.tool()
async def place_order():
    """Place the authenticated user's order."""
    return await place_order_api()


@mcp.tool()
async def track_order(order_id: int):
    """Track an existing order belonging to the user."""
    return await track_order_api(order_id)


@mcp.tool()
async def cancel_order(order_id: int):
    """Cancel an eligible order belonging to the user."""
    return await cancel_order_api(order_id)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")

from mcp.server.fastmcp import FastMCP

from tools.commerce_tools import (
    search_restaurants as search_restaurants_api,
    get_menu as get_menu_api,
    search_dishes as search_dishes_api,
    add_to_cart as add_to_cart_api,
    view_cart as view_cart_api,
    preview_order as preview_order_api,
    place_order as place_order_api,
    track_order as track_order_api,
    cancel_order as cancel_order_api,
)

# Initialize Streamable HTTP MCP server
mcp = FastMCP(
    "Twiggy Genie",
    host="0.0.0.0",
    port=8001,
    streamable_http_path="/mcp",
    stateless_http=True
)


@mcp.tool()
async def search_restaurants(city: str, cuisine: str = ""):
    """Search restaurants by city and optional cuisine."""
    return await search_restaurants_api(city, cuisine)


@mcp.tool()
async def get_menu(restaurant_id: str):
    """Get a restaurant's menu."""
    return await get_menu_api(restaurant_id)


import json

@mcp.tool()
async def search_dishes(name: str = "", veg_type: str = "", max_price: float = None):
    result = await search_dishes_api(name, veg_type, max_price)
    return json.dumps(result, ensure_ascii=False, default=str)


@mcp.tool()
async def add_to_cart(dish_id: str, quantity: int):
    """Add a dish to the authenticated user's cart."""
    return await add_to_cart_api(dish_id, quantity)


@mcp.tool()
async def view_cart():
    """View the authenticated user's cart."""
    return await view_cart_api()


@mcp.tool()
async def preview_order(ctx: Context):
    """Preview the cart before placing an order."""

    request = ctx.request_context.request

    if request is None:
        raise RuntimeError("Unable to access authentication context.")

    auth_header = request.headers.get("authorization", "")

    if not auth_header.startswith("Bearer "):
        raise RuntimeError("User authentication token is missing.")

    access_token = auth_header.replace("Bearer ", "", 1)

    return await preview_order_api(access_token)


@mcp.tool()
async def place_order():
    """Place the authenticated user's order."""
    return await place_order_api()


@mcp.tool()
async def track_order(order_id: int):
    """Track an existing order belonging to the user."""
    return await track_order_api(order_id)


@mcp.tool()
async def cancel_order(order_id: int):
    """Cancel an eligible order belonging to the user."""
    return await cancel_order_api(order_id)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
