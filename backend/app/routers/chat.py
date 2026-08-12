from fastapi import APIRouter, Depends, HTTPException
from openai import OpenAI, OpenAIError
from sqlalchemy.orm import Session

from app import models, schemas
from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.enums import ChatRole
from app.redis_client import redis_client

router = APIRouter(prefix="/chat", tags=["Chat Assistant"])

client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None


def _prompt_counter_key(user_id: int) -> str:
    return f"chat:prompts_used:{user_id}"


def _build_system_prompt(db: Session) -> str:
    items = db.query(models.Item).all()
    lines = [
        "You are a helpful shopping assistant for an online store.",
        "Answer questions about the store's products only, using the catalog below.",
        "If an item is out of stock (stock = 0), you may still answer general questions "
        "about it, but must clearly mention it is currently out of stock.",
        "Be concise and friendly.",
        "",
        "Store catalog (name | price USD | stock):",
    ]
    for item in items:
        lines.append(f"- {item.name} | ${item.price:.2f} | stock: {item.stock}")
    return "\n".join(lines)


@router.get("/status")
def chat_status(current_user: models.User = Depends(get_current_user)):
    used = int(redis_client.get(_prompt_counter_key(current_user.id)) or 0)
    return {
        "prompts_used": used,
        "prompts_remaining": max(0, settings.max_chat_prompts_per_session - used),
        "limit": settings.max_chat_prompts_per_session,
    }


@router.post("/message", response_model=schemas.ChatResponse)
def send_message(
    payload: schemas.ChatRequest,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    key = _prompt_counter_key(current_user.id)
    used = int(redis_client.get(key) or 0)

    if used >= settings.max_chat_prompts_per_session:
        raise HTTPException(
            status_code=429,
            detail=f"You have used all {settings.max_chat_prompts_per_session} prompts "
                   f"for this session. Please start a new session later.",
        )

    if client is None:
        raise HTTPException(
            status_code=503,
            detail="Chat assistant is not available (missing OpenAI API key configuration).",
        )

    system_prompt = _build_system_prompt(db)

    try:
        completion = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": payload.message},
            ],
            max_tokens=400,
        )
        reply = completion.choices[0].message.content
    except OpenAIError:
        raise HTTPException(status_code=503, detail="Chat assistant is not available right now. Please try again later.")

    # persist history
    db.add(models.ChatMessage(user_id=current_user.id, role=ChatRole.USER, content=payload.message))
    db.add(models.ChatMessage(user_id=current_user.id, role=ChatRole.ASSISTANT, content=reply))
    db.commit()

    used += 1
    pipe = redis_client.pipeline()
    pipe.incr(key)
    pipe.expire(key, settings.chat_session_ttl_seconds)
    pipe.execute()

    return schemas.ChatResponse(
        reply=reply,
        prompts_used=used,
        prompts_remaining=max(0, settings.max_chat_prompts_per_session - used),
    )


@router.get("/history")
def chat_history(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    messages = (
        db.query(models.ChatMessage)
        .filter(models.ChatMessage.user_id == current_user.id)
        .order_by(models.ChatMessage.created_at.asc())
        .all()
    )
    return [{"role": m.role, "content": m.content, "created_at": m.created_at} for m in messages]
