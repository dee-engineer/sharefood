from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserUpdate, NotificationRead, UserRead, ChatRoomRead, MessageRead
import logging
from app.core.deps import get_current_user, get_db
from app.db.models import Message

router = APIRouter()
logger = logging.getLogger(__name__)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    profile = UserService.get_profile(db, user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User not found")
    return profile

@router.put("/{user_id}")
def update_user(user_id: int, bio: str = None, profile_picture: str = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    if user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this profile")
    user = UserService.update_profile(db, user_id, bio, profile_picture)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "Profile updated", "user_id": user.id}

@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    if user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this profile")
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    UserService.delete_user(db, user)
    return {"message": "User deleted successfully"}

@router.post("/{user_id}/follow")
def follow_user(user_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    follow = UserService.follow_user(db, current_user.id, user_id)
    return {"message": "Followed user", "follow_id": follow.id}

@router.delete("/{user_id}/unfollow")
def unfollow_user(user_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    follow = UserService.unfollow_user(db, current_user.id, user_id)
    if not follow:
        raise HTTPException(status_code=404, detail="Follow relationship not found")
    return {"message": "Unfollowed user"}

@router.get("/{user_id}/followers")
def get_followers(user_id: int, db: Session = Depends(get_db)):
    followers = UserService.get_followers(db, user_id)
    return followers

@router.get("/{user_id}/following")
def get_following(user_id: int, db: Session = Depends(get_db)):
    following = UserService.get_following(db, user_id)
    return following

@router.get("/{user_id}/activity")
def get_activity(user_id: int, db: Session = Depends(get_db)):
    activity = UserService.get_activity(db, user_id)
    return activity

@router.get("/{user_id}/notifications", response_model=list[NotificationRead])
def list_notifications(user_id: int, db: Session = Depends(get_db)):
    notifications = UserService.list_notifications(db, user_id)
    return notifications

@router.get("/search", response_model=list[UserRead])
def search_users(query: str = None, limit: int = 20, offset: int = 0, db: Session = Depends(get_db)):
    users = UserService.search_users(db, query, limit, offset)
    return users

@router.get("/all", response_model=list[UserRead])
def list_users(limit: int = 20, offset: int = 0, db: Session = Depends(get_db)):
    users = UserService.list_users(db, limit, offset)
    return users

@router.post("/chat/start", response_model=ChatRoomRead)
def start_chat(other_user_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    chat = UserService.start_chat(db, current_user.id, other_user_id)
    return chat

@router.get("/chat/rooms", response_model=list[ChatRoomRead])
def get_chat_rooms(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    rooms = UserService.get_chat_rooms(db, current_user.id)
    # Add unread count for each room
    result = []
    for room in rooms:
        last_read = getattr(room, f"last_read_{current_user.id}", None) if hasattr(room, f"last_read_{current_user.id}") else None
        unread_count = db.query(Message).filter(
            Message.room_id == room.id,
            Message.sender_id != current_user.id,
            Message.created_at > (last_read or room.created_at)
        ).count()
        room_dict = room.__dict__.copy()
        room_dict["unread_count"] = unread_count
        result.append(room_dict)
    return result

@router.get("/chat/room/{room_id}/messages", response_model=list[MessageRead])
def get_messages(room_id: int, limit: int = 50, offset: int = 0, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    # Optionally, check if user is in the room
    messages = UserService.get_messages(db, room_id, limit, offset)
    return messages

@router.post("/chat/room/{room_id}/message", response_model=MessageRead)
def send_message(room_id: int, content: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    # Optionally, check if user is in the room
    message = UserService.send_message(db, room_id, current_user.id, content)
    return message 