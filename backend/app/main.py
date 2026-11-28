import json
import logging
import os
from typing import Literal

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from mistralai import Mistral
from pydantic import BaseModel, Field

import app.function_calling_tools as tools
from app.conversation import build_messages

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Mistral AI Chat API",
    description="API pour interagir avec Mistral AI",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Mistral client
mistral_api_key = os.getenv("MISTRAL_API_KEY")
google_api_key = os.getenv("GOOGLE_API_KEY")
if not mistral_api_key:
    raise ValueError("MISTRAL_API_KEY environment variable is not set")
client = Mistral(api_key=mistral_api_key)
logger = logging.getLogger(__name__)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=8000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    model: str = Field(default="mistral-small-latest", min_length=1, max_length=100)
    history: list[ChatMessage] = Field(default_factory=list, max_length=20)


class ChatResponse(BaseModel):
    response: str


@app.get("/")
async def root():
    return {
        "message": "Bienvenue sur l'API Mistral AI Chat",
        "documentation": "/docs",
        "endpoints": {"chat": "/api/chat", "models": "/api/models"},
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        # Keep conversation history in the caller's request, not shared server state.
        messages = build_messages(
            [item.model_dump() for item in request.history], request.message
        )

        chat_response = client.chat.complete(
            model=request.model,
            messages=messages,
            tools=tools.tools,
            tool_choice="auto",
            parallel_tool_calls=False,
        )

        tool_calls = chat_response.choices[0].message.tool_calls
        if tool_calls:
            tool_call = tool_calls[0]
            function_name = tool_call.function.name
            function_params = json.loads(tool_call.function.arguments)
            function = tools.names_to_functions.get(function_name)
            if function is None:
                raise ValueError("The model requested an unsupported tool")
            function_result = function(**function_params)

            messages.append(
                {
                    "role": "assistant",
                    "tool_calls": tool_calls,
                    "content": chat_response.choices[0].message.content,
                }
            )
            messages.append(
                {
                    "role": "tool",
                    "name": function_name,
                    "content": str(function_result),
                    "tool_call_id": tool_call.id,
                }
            )

            chat_response = client.chat.complete(
                model=request.model, messages=messages
            )

        return ChatResponse(response=chat_response.choices[0].message.content or "")
    except Exception as exc:
        logger.exception("Chat request failed")
        raise HTTPException(
            status_code=502,
            detail="The model request failed. Please retry.",
        ) from exc


@app.get("/api/models")
async def get_models():
    try:
        models = client.models.list()
        return {"models": [model.id for model in models.data]}
    except Exception as exc:
        logger.exception("Model list request failed")
        raise HTTPException(
            status_code=502,
            detail="Could not load models. Please retry.",
        ) from exc


@app.get("/api/weather")
async def get_weather(latitude: float, longitude: float):
    try:
        url = "https://weather.googleapis.com/v1/currentConditions:lookup"

        params = {
            "key": google_api_key,
            "location.latitude": latitude,
            "location.longitude": longitude,
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()

    except Exception as exc:
        logger.exception("Weather request failed")
        raise HTTPException(
            status_code=502,
            detail="Weather lookup failed. Please retry.",
        ) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
