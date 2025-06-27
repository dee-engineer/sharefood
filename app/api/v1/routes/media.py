from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.services.media_service import MediaService
from app.schemas.media import MediaCreate, MediaRead, FavoriteRead
from app.core.config import settings
import os
import shutil
from app.core.deps import get_current_user, get_db
from app.services.user_service import UserService

router = APIRouter()

UPLOAD_DIR = settings.UPLOAD_DIR
os.makedirs(UPLOAD_DIR, exist_ok=True)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/upload", response_model=MediaRead)
def upload_media(
    media_type: str = Form(...),
    file: UploadFile = File(...),
    description: str = Form(None),
    hashtags: str = Form(None),
    location: str = Form(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    file_location = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    media = MediaService.upload_media(
        db,
        user_id=current_user.id,
        file_path=file_location,
        media_type=media_type,
        description=description,
        hashtags=hashtags,
        location=location
    )
    return media

@router.get("/{media_id}", response_model=MediaRead)
def get_media(media_id: int, db: Session = Depends(get_db)):
    media = MediaService.get_media(db, media_id)
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")
    return media

@router.delete("/{media_id}")
def delete_media(media_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    media = MediaService.delete_media(db, media_id, current_user.id)
    if not media:
        raise HTTPException(status_code=404, detail="Media not found or not owned by user")
    return {"message": "Media deleted successfully"}

@router.get("/user/{user_id}", response_model=list[MediaRead])
def list_user_media(user_id: int, db: Session = Depends(get_db)):
    media_list = MediaService.list_user_media(db, user_id)
    return media_list

@router.post("/{media_id}/view")
def register_view(media_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    view = MediaService.register_view(db, media_id, current_user.id)
    return {"message": "View registered", "view_id": view.id}

@router.get("/{media_id}/views")
def get_views(media_id: int, db: Session = Depends(get_db)):
    count = MediaService.count_views(db, media_id)
    return {"media_id": media_id, "count": count}

@router.post("/{media_id}/reaction")
def add_reaction(media_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    reaction = MediaService.add_reaction(db, media_id, current_user.id, reaction_type)
    # Notify media owner
    media = MediaService.get_media(db, media_id)
    if media and media.user_id != current_user.id:
        UserService.create_notification(db, recipient_id=media.user_id, actor_id=current_user.id, type="like", media_id=media_id)
    return reaction

@router.get("/{media_id}/reactions")
def get_reactions(media_id: int, db: Session = Depends(get_db)):
    reactions = MediaService.get_reactions(db, media_id)
    return reactions

@router.delete("/{media_id}/reaction/{reaction_id}")
def remove_reaction(media_id: int, reaction_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    reaction = MediaService.remove_reaction(db, reaction_id, current_user.id)
    if not reaction:
        raise HTTPException(status_code=404, detail="Reaction not found or not owned by user")
    return {"message": "Reaction removed"}

@router.post("/{media_id}/comment")
def add_comment(media_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    comment = MediaService.add_comment(db, media_id, current_user.id, content, parent_id)
    # Notify media owner or parent comment owner
    media = MediaService.get_media(db, media_id)
    if parent_id:
        parent_comment = db.query(Comment).filter(Comment.id == parent_id).first()
        if parent_comment and parent_comment.user_id != current_user.id:
            UserService.create_notification(db, recipient_id=parent_comment.user_id, actor_id=current_user.id, type="reply", media_id=media_id, comment_id=comment.id)
    elif media and media.user_id != current_user.id:
        UserService.create_notification(db, recipient_id=media.user_id, actor_id=current_user.id, type="comment", media_id=media_id, comment_id=comment.id)
    return comment

@router.get("/{media_id}/comments")
def get_comments(media_id: int, db: Session = Depends(get_db)):
    comments = MediaService.get_comments(db, media_id)
    return comments

@router.delete("/comment/{comment_id}")
def delete_comment(comment_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    comment = MediaService.delete_comment(db, comment_id, current_user.id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found or not owned by user")
    return {"message": "Comment deleted"}

@router.post("/{media_id}/share")
def register_share(media_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    share = MediaService.register_share(db, media_id, current_user.id)
    # Notify media owner
    media = MediaService.get_media(db, media_id)
    if media and media.user_id != current_user.id:
        UserService.create_notification(db, recipient_id=media.user_id, actor_id=current_user.id, type="share", media_id=media_id)
    return {"message": "Share registered", "share_id": share.id}

@router.get("/{media_id}/share-count")
def get_share_count(media_id: int, db: Session = Depends(get_db)):
    count = MediaService.count_shares(db, media_id)
    return {"media_id": media_id, "count": count}

@router.get("/feed/following", response_model=list[MediaRead])
def get_following_feed(user_id: int, limit: int = 20, offset: int = 0, db: Session = Depends(get_db)):
    feed = MediaService.get_following_feed(db, user_id, limit, offset)
    return feed

@router.get("/feed/trending", response_model=list[MediaRead])
def get_trending_feed(limit: int = 20, offset: int = 0, db: Session = Depends(get_db)):
    feed = MediaService.get_trending_feed(db, limit, offset)
    return feed

@router.get("/search", response_model=list[MediaRead])
def search_media(query: str = None, media_type: str = None, location: str = None, limit: int = 20, offset: int = 0, db: Session = Depends(get_db)):
    results = MediaService.search_media(db, query, media_type, location, limit, offset)
    return results

@router.post("/{media_id}/favorite", response_model=FavoriteRead)
def add_favorite(media_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    favorite = MediaService.add_favorite(db, current_user.id, media_id)
    return favorite

@router.delete("/{media_id}/favorite")
def remove_favorite(media_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    favorite = MediaService.remove_favorite(db, current_user.id, media_id)
    if not favorite:
        raise HTTPException(status_code=404, detail="Favorite not found")
    return {"message": "Favorite removed"}

@router.get("/user/{user_id}/favorites", response_model=list[FavoriteRead])
def list_favorites(user_id: int, db: Session = Depends(get_db)):
    favorites = MediaService.list_favorites(db, user_id)
    return favorites 