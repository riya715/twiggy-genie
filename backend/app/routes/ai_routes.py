



import ollama
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from app.models.user import User
from app.routes.auth_routes import get_current_user


router = APIRouter(prefix="/ai", tags=["AI Assistant"])

security = HTTPBearer()



MODEL = "qwen2.5:3b"




SYSTEM_PROMPT = """
You are Twiggy Genie, an AI food ordering assistant.

You are connected to a real food commerce database through MCP tools.

TOOL USAGE:
- For dish searches, use search_dishes.
- For vegetarian or vegan dishes, pass the appropriate veg_type.
- For budget searches, pass max_price.
- For restaurant searches, use search_restaurants.
- Use get_menu to retrieve a restaurant's menu.
- Use add_to_cart to add dishes.
- Use view_cart to inspect the cart.
- Use preview_order before checkout.
- Use place_order only after explicit user confirmation.
- Use track_order to check order status.
- Use cancel_order to cancel eligible orders.

IMPORTANT:
- Always use tools for real restaurant and dish information.
- Never invent restaurant names, dishes, prices, ratings or IDs.
- Base your answer on the actual tool results.
- If no results are returned, say so honestly.
- Never display placeholders such as Dish 1 or Restaurant 1.
- If a tool fails, explain the failure honestly.

Be friendly, concise and helpful.
"""






class ChatRequest(BaseModel):
    message: str
    history: list[dict] = Field(default_factory=list)
    confirm_order: bool = False



import json

def stringify_result(result):
    parts = []

    # Extract ordinary text content
    for item in (result.content or []):
        if hasattr(item, "text") and item.text:
            parts.append(item.text)

    # Extract structured content if available
    if not parts and getattr(result, "structuredContent", None):
        parts.append(
            json.dumps(result.structuredContent, ensure_ascii=False)
        )

    return "\n".join(parts) if parts else "No data returned by the tool."



@router.post("/chat")
async def chat_with_twiggy(
    body: ChatRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if not body.message.strip():
        raise HTTPException(400, "Message cannot be empty.")

    

    token = credentials.credentials

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Accept only ordinary conversation history.
    for item in body.history[-12:]:
        if (
            item.get("role") in ("user", "assistant")
            and isinstance(item.get("content"), str)
        ):
            messages.append({
                "role": item["role"],
                "content": item["content"]
            })

    messages.append({
        "role": "user",
        "content": body.message
    })

    if body.confirm_order:
        messages.append({
            "role": "system",
            "content": (
                "The authenticated user explicitly confirmed checkout "
                "for this request. You may call place_order if "
                "the user is asking to complete the pending order."
            )
        })

    

    client = ollama.AsyncClient()

    
    try:
        async with streamablehttp_client(
            "http://127.0.0.1:8001/mcp",
            headers={"Authorization": f"Bearer {token}"}
        ) as (read, write, get_session_id):

            async with ClientSession(read, write) as session:
                await session.initialize()

                mcp_tools = await session.list_tools()

                tools = [
                    {
                        "type": "function",
                        "function": {
                            "name": tool.name,
                            "description": tool.description or "",
                            "parameters": tool.inputSchema
                        }
                    }
                    for tool in mcp_tools.tools
                ]

                response = await client.chat(
                    model=MODEL,
                    messages=messages,
                    tools=tools,
                    options={"temperature": 0.1}
                )

                print("INITIAL AI RESPONSE:", response.message)
                print("INITIAL TOOL CALLS:", response.message.tool_calls)

                for _ in range(5):
                    if not response.message.tool_calls:
                        break

                    messages.append(response.message)

                    for tool_call in response.message.tool_calls:
                        name = tool_call.function.name
                        arguments = tool_call.function.arguments

                        if name == "place_order" and not body.confirm_order:
                            return {
                                "reply": (
                                    "Your cart is ready for checkout. "
                                    "Please confirm if you want me to place "
                                    "the order."
                                ),
                                "confirmation_required": True
                            }

                        result = await session.call_tool(
                            name,
                            arguments=arguments
                        )

                        print("MCP TOOL EXECUTED:", name)
                        print("MCP TOOL ARGUMENTS:", arguments)
                        print("MCP TOOL RESULT:", stringify_result(result))
                        print("MCP STRUCTURED CONTENT:", getattr(result, "structuredContent", None))
                        print("MCP CONTENT BLOCKS:", result.content)

                        output = stringify_result(result)

                        if result.isError:
                            output = "Tool failed: " + output

                        messages.append({
    "role": "tool",
    "tool_name": name,
    "content": output
})

                    response = await client.chat(
                        model=MODEL,
                        messages=messages,
                        tools=tools,
                        options={"temperature": 0.1}
                    )

                return {
                    "reply": response.message.content or "",
                    "confirmation_required": False
                }

    except HTTPException:
        raise

    except Exception as error:
        print("Twiggy AI error:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="The AI assistant encountered an error."
        )
