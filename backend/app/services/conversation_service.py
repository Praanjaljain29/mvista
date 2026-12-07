from datetime import datetime

from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message

_AI_REPLY = (
    "AI conversational intelligence is not yet configured for this platform. "
    "Your message has been saved."
)


def create_conversation(
    db: Session, session_id: int, title: str | None = None
) -> Conversation:
    conv = Conversation(session_id=session_id, title=title)
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


def get_conversations(db: Session, session_id: int) -> list[Conversation]:
    return (
        db.query(Conversation)
        .filter(Conversation.session_id == session_id)
        .order_by(Conversation.created_at.asc())
        .all()
    )


def get_conversation(db: Session, conv_id: int) -> Conversation | None:
    return db.query(Conversation).filter(Conversation.id == conv_id).first()


def add_message(
    db: Session, conv_id: int, role: str, content: str
) -> list[Message]:
    user_msg = Message(
        conversation_id=conv_id,
        role=role,
        content=content,
        created_at=datetime.utcnow(),
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    messages = [user_msg]

    if role == "user":
        assistant_msg = Message(
            conversation_id=conv_id,
            role="assistant",
            content=_AI_REPLY,
            created_at=datetime.utcnow(),
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(assistant_msg)
        messages.append(assistant_msg)

    # Update conversation updated_at
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if conv:
        conv.updated_at = datetime.utcnow()
        db.commit()

    return messages


def get_messages(db: Session, conv_id: int) -> list[Message]:
    return (
        db.query(Message)
        .filter(Message.conversation_id == conv_id)
        .order_by(Message.created_at.asc())
        .all()
    )
