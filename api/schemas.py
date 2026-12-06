from typing import Literal, Optional
from pydantic import BaseModel, Field


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    text: str = Field(default="", max_length=2000)


class CommandRequest(BaseModel):
    text: str = Field(default="", max_length=2000)
    image_b64: Optional[str] = Field(default=None, max_length=7_500_000)
    history: list[ChatTurn] = Field(default_factory=list, max_length=12)


ALLOWED_ACTIONS = {
    "send_email",
    "create_word_doc",
    "create_excel",
    "send_whatsapp",
    "whatsapp_call",
    "open_app",
    "web_search",
    "general_chat",
    "unknown",
}