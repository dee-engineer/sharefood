from sqlalchemy.orm import Session
from app.db import models
from app.schemas.user import UserCreate, UserUpdate
from sqlalchemy.exc import SQLAlchemyError
from passlib.context import CryptContext
import logging

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
logger = logging.getLogger(__name__)

class UserService:
    @staticmethod
    def create_user(db: Session, user_create: UserCreate):
        try:
            # Check for existing user by username or email
            existing_user = db.query(models.User).filter(
                (models.User.username == user_create.username) |
                (models.User.email == user_create.email)
            ).first()
            if existing_user:
                logger.warning(f"Attempt to create duplicate user: {user_create.username}, {user_create.email}")
                raise ValueError("Username or email already exists")
            hashed_password = pwd_context.hash(user_create.password)
            db_user = models.User(
                username=user_create.username,
                email=user_create.email,
                hashed_password=hashed_password
            )
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            logger.info(f"User created: {db_user.username} ({db_user.email})")
            return db_user
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Database error during user creation: {e}")
            raise
        except Exception as e:
            db.rollback()
            logger.error(f"Unexpected error during user creation: {e}")
            raise

    @staticmethod
    def get_user_by_id(db: Session, user_id: int):
        try:
            return db.query(models.User).filter(models.User.id == user_id).first()
        except SQLAlchemyError as e:
            logger.error(f"Database error during get_user_by_id: {e}")
            raise

    @staticmethod
    def update_user(db: Session, user, user_update: UserUpdate):
        try:
            for key, value in user_update.dict(exclude_unset=True).items():
                setattr(user, key, value)
            db.commit()
            db.refresh(user)
            logger.info(f"User updated: {user.username} ({user.email})")
            return user
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Database error during user update: {e}")
            raise
        except Exception as e:
            db.rollback()
            logger.error(f"Unexpected error during user update: {e}")
            raise

    @staticmethod
    def delete_user(db: Session, user):
        try:
            db.delete(user)
            db.commit()
            logger.info(f"User deleted: {user.username} ({user.email})")
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Database error during user deletion: {e}")
            raise
        except Exception as e:
            db.rollback()
            logger.error(f"Unexpected error during user deletion: {e}")
            raise

    @staticmethod
    def verify_password(plain_password, hashed_password):
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def authenticate_user(db: Session, email: str, password: str):
        try:
            user = db.query(models.User).filter(models.User.email == email).first()
            if not user:
                return None
            if not UserService.verify_password(password, user.hashed_password):
                return None
            return user
        except Exception as e:
            logger.error(f"Error during authentication: {e}")
            return None

    @staticmethod
    def follow_user(db: Session, follower_id: int, followed_id: int):
        from app.db import models
        follow = models.Follow(follower_id=follower_id, followed_id=followed_id)
        db.add(follow)
        db.commit()
        db.refresh(follow)
        return follow

    @staticmethod
    def unfollow_user(db: Session, follower_id: int, followed_id: int):
        from app.db import models
        follow = db.query(models.Follow).filter(models.Follow.follower_id == follower_id, models.Follow.followed_id == followed_id).first()
        if follow:
            db.delete(follow)
            db.commit()
        return follow

    @staticmethod
    def get_followers(db: Session, user_id: int):
        from app.db import models
        return db.query(models.Follow).filter(models.Follow.followed_id == user_id).all()

    @staticmethod
    def get_following(db: Session, user_id: int):
        from app.db import models
        return db.query(models.Follow).filter(models.Follow.follower_id == user_id).all()

    @staticmethod
    def get_activity(db: Session, user_id: int, limit: int = 20):
        from app.db import models
        # Recent uploads
        uploads = db.query(models.Media).filter(models.Media.user_id == user_id).order_by(models.Media.created_at.desc()).limit(limit).all()
        # Recent reactions
        reactions = db.query(models.Reaction).filter(models.Reaction.user_id == user_id).order_by(models.Reaction.created_at.desc()).limit(limit).all()
        # Recent comments
        comments = db.query(models.Comment).filter(models.Comment.user_id == user_id).order_by(models.Comment.created_at.desc()).limit(limit).all()
        # Recent follows (who this user followed)
        follows = db.query(models.Follow).filter(models.Follow.follower_id == user_id).order_by(models.Follow.id.desc()).limit(limit).all()
        return {
            "uploads": uploads,
            "reactions": reactions,
            "comments": comments,
            "follows": follows
        }

    @staticmethod
    def get_profile(db: Session, user_id: int):
        from app.db import models
        user = db.query(models.User).filter(models.User.id == user_id).first()
        if not user:
            return None
        uploads = db.query(models.Media).filter(models.Media.user_id == user_id).order_by(models.Media.created_at.desc()).all()
        followers = db.query(models.Follow).filter(models.Follow.followed_id == user_id).count()
        following = db.query(models.Follow).filter(models.Follow.follower_id == user_id).count()
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "bio": user.bio,
            "profile_picture": user.profile_picture,
            "uploads": uploads,
            "followers": followers,
            "following": following
        }

    @staticmethod
    def update_profile(db: Session, user_id: int, bio: str = None, profile_picture: str = None):
        from app.db import models
        user = db.query(models.User).filter(models.User.id == user_id).first()
        if not user:
            return None
        if bio is not None:
            user.bio = bio
        if profile_picture is not None:
            user.profile_picture = profile_picture
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def create_notification(db: Session, recipient_id: int, actor_id: int, type: str, media_id: int = None, comment_id: int = None):
        from app.db import models
        notification = models.Notification(
            recipient_id=recipient_id,
            actor_id=actor_id,
            type=type,
            media_id=media_id,
            comment_id=comment_id
        )
        db.add(notification)
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def list_notifications(db: Session, user_id: int, limit: int = 20):
        from app.db import models
        return db.query(models.Notification).filter(models.Notification.recipient_id == user_id).order_by(models.Notification.created_at.desc()).limit(limit).all()

    @staticmethod
    def search_users(db: Session, query: str = None, limit: int = 20, offset: int = 0):
        from app.db import models
        q = db.query(models.User)
        if query:
            like_query = f"%{query}%"
            q = q.filter((models.User.username.ilike(like_query)) | (models.User.email.ilike(like_query)))
        return q.order_by(models.User.username.asc()).offset(offset).limit(limit).all()

    @staticmethod
    def list_users(db: Session, limit: int = 20, offset: int = 0):
        from app.db import models
        return db.query(models.User).order_by(models.User.username.asc()).offset(offset).limit(limit).all()

    @staticmethod
    def start_chat(db: Session, user1_id: int, user2_id: int):
        from app.db import models
        # Check if chat already exists
        chat = db.query(models.ChatRoom).filter(
            ((models.ChatRoom.user1_id == user1_id) & (models.ChatRoom.user2_id == user2_id)) |
            ((models.ChatRoom.user1_id == user2_id) & (models.ChatRoom.user2_id == user1_id))
        ).first()
        if chat:
            return chat
        chat = models.ChatRoom(user1_id=user1_id, user2_id=user2_id)
        db.add(chat)
        db.commit()
        db.refresh(chat)
        return chat

    @staticmethod
    def get_chat_rooms(db: Session, user_id: int):
        from app.db import models
        return db.query(models.ChatRoom).filter(
            (models.ChatRoom.user1_id == user_id) | (models.ChatRoom.user2_id == user_id)
        ).order_by(models.ChatRoom.created_at.desc()).all()

    @staticmethod
    def get_messages(db: Session, room_id: int, limit: int = 50, offset: int = 0):
        from app.db import models
        return db.query(models.Message).filter(models.Message.room_id == room_id).order_by(models.Message.created_at.asc()).offset(offset).limit(limit).all()

    @staticmethod
    def send_message(db: Session, room_id: int, sender_id: int, content: str):
        from app.db import models
        message = models.Message(room_id=room_id, sender_id=sender_id, content=content)
        db.add(message)
        db.commit()
        db.refresh(message)
        # Notify the other user in the chat room
        chat = db.query(models.ChatRoom).filter(models.ChatRoom.id == room_id).first()
        if chat:
            recipient_id = chat.user1_id if chat.user2_id == sender_id else chat.user2_id
            if recipient_id != sender_id:
                UserService.create_notification(db, recipient_id=recipient_id, actor_id=sender_id, type="chat_message", media_id=None, comment_id=None)
        return message 