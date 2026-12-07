from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.schemas.conversation import (
    ConversationCreate,
    ConversationListResponse,
    ConversationResponse,
    MessageCreate,
    MessageListResponse,
    QAEvidenceItem,
)
from app.services import conversation_service

router = APIRouter(tags=["conversations"])


@router.post(
    "/api/sessions/{session_id}/conversations",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation(
    session_id: int, payload: ConversationCreate, db: DBSession = Depends(get_db)
):
    return conversation_service.create_conversation(db, session_id, payload.title)


@router.get(
    "/api/sessions/{session_id}/conversations",
    response_model=ConversationListResponse,
)
def list_conversations(session_id: int, db: DBSession = Depends(get_db)):
    items = conversation_service.get_conversations(db, session_id)
    return ConversationListResponse(items=items, total=len(items))


@router.get(
    "/api/conversations/{conv_id}",
    response_model=ConversationResponse,
)
def get_conversation(conv_id: int, db: DBSession = Depends(get_db)):
    conv = conversation_service.get_conversation(db, conv_id)
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conv


@router.post(
    "/api/conversations/{conv_id}/messages",
    response_model=MessageListResponse,
    status_code=status.HTTP_201_CREATED,
)
def send_message(
    conv_id: int, payload: MessageCreate, db: DBSession = Depends(get_db)
):
    conv = conversation_service.get_conversation(db, conv_id)
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = conversation_service.add_message(
        db,
        conv_id,
        payload.role,
        payload.content,
        video_id=payload.video_id,
    )
    return MessageListResponse(items=messages, total=len(messages))


@router.get(
    "/api/conversations/{conv_id}/messages",
    response_model=MessageListResponse,
)
def get_messages(conv_id: int, db: DBSession = Depends(get_db)):
    conv = conversation_service.get_conversation(db, conv_id)
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = conversation_service.get_messages(db, conv_id)
    return MessageListResponse(items=messages, total=len(messages))


@router.get(
    "/api/conversations/{conv_id}/evidence",
    response_model=list[QAEvidenceItem],
)
def get_evidence(conv_id: int, db: DBSession = Depends(get_db)):
    """Return the last 10 evidence items logged for this conversation."""
    import json

    from app.models.ai_memory import AIQALog

    conv = conversation_service.get_conversation(db, conv_id)
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")

    logs = (
        db.query(AIQALog)
        .filter(AIQALog.conversation_id == conv_id)
        .order_by(AIQALog.created_at.desc())
        .limit(10)
        .all()
    )

    evidence_items: list[QAEvidenceItem] = []
    for log in logs:
        if not log.evidence_json:
            continue
        try:
            items = json.loads(log.evidence_json)
            for item in items:
                evidence_items.append(
                    QAEvidenceItem(
                        source_type=item.get("source_type", ""),
                        timestamp=item.get("timestamp"),
                        text_content=item.get("text_content", ""),
                        score=float(item.get("score", 0.0)),
                    )
                )
        except (json.JSONDecodeError, KeyError):
            continue

    return evidence_items[:10]
