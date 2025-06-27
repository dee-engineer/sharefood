from sqlalchemy.orm import Session
from app.db import models
from app.schemas.media import MediaCreate
from datetime import datetime
from sqlalchemy import func, desc

class MediaService:
    @staticmethod
    def upload_media(db: Session, user_id: int, file_path: str, media_type: str, description: str = None, hashtags: str = None, location: str = None):
        media = models.Media(
            user_id=user_id,
            file_path=file_path,
            media_type=media_type,
            description=description,
            hashtags=hashtags,
            location=location,
            created_at=datetime.utcnow()
        )
        db.add(media)
        db.commit()
        db.refresh(media)
        return media

    @staticmethod
    def get_media(db: Session, media_id: int):
        return db.query(models.Media).filter(models.Media.id == media_id).first()

    @staticmethod
    def delete_media(db: Session, media_id: int, user_id: int):
        media = db.query(models.Media).filter(models.Media.id == media_id, models.Media.user_id == user_id).first()
        if media:
            db.delete(media)
            db.commit()
        return media

    @staticmethod
    def list_user_media(db: Session, user_id: int):
        return db.query(models.Media).filter(models.Media.user_id == user_id).all()

    @staticmethod
    def register_view(db: Session, media_id: int, user_id: int):
        view = models.View(media_id=media_id, user_id=user_id)
        db.add(view)
        db.commit()
        db.refresh(view)
        return view

    @staticmethod
    def count_views(db: Session, media_id: int):
        return db.query(models.View).filter(models.View.media_id == media_id).count()

    @staticmethod
    def register_share(db: Session, media_id: int, user_id: int):
        share = models.Share(media_id=media_id, user_id=user_id)
        db.add(share)
        db.commit()
        db.refresh(share)
        return share

    @staticmethod
    def count_shares(db: Session, media_id: int):
        return db.query(models.Share).filter(models.Share.media_id == media_id).count()

    @staticmethod
    def add_reaction(db: Session, media_id: int, user_id: int, reaction_type: str):
        reaction = models.Reaction(media_id=media_id, user_id=user_id, reaction_type=reaction_type)
        db.add(reaction)
        db.commit()
        db.refresh(reaction)
        return reaction

    @staticmethod
    def get_reactions(db: Session, media_id: int):
        return db.query(models.Reaction).filter(models.Reaction.media_id == media_id).all()

    @staticmethod
    def remove_reaction(db: Session, reaction_id: int, user_id: int):
        reaction = db.query(models.Reaction).filter(models.Reaction.id == reaction_id, models.Reaction.user_id == user_id).first()
        if reaction:
            db.delete(reaction)
            db.commit()
        return reaction

    @staticmethod
    def add_comment(db: Session, media_id: int, user_id: int, content: str, parent_id: int = None):
        comment = models.Comment(media_id=media_id, user_id=user_id, content=content, parent_id=parent_id)
        db.add(comment)
        db.commit()
        db.refresh(comment)
        return comment

    @staticmethod
    def get_comments(db: Session, media_id: int):
        comments = db.query(models.Comment).filter(models.Comment.media_id == media_id).order_by(models.Comment.created_at.asc()).all()
        # Build a tree structure
        comment_dict = {c.id: c for c in comments}
        tree = []
        for comment in comments:
            if comment.parent_id:
                parent = comment_dict.get(comment.parent_id)
                if not hasattr(parent, "replies"):
                    parent.replies = []
                parent.replies.append(comment)
            else:
                tree.append(comment)
        return tree

    @staticmethod
    def delete_comment(db: Session, comment_id: int, user_id: int):
        comment = db.query(models.Comment).filter(models.Comment.id == comment_id, models.Comment.user_id == user_id).first()
        if comment:
            db.delete(comment)
            db.commit()
        return comment

    @staticmethod
    def get_following_feed(db: Session, user_id: int, limit: int = 20, offset: int = 0):
        # Get user IDs the user follows
        following = db.query(models.Follow.followed_id).filter(models.Follow.follower_id == user_id).subquery()
        # Get media from those users, ordered by recency
        return db.query(models.Media).filter(models.Media.user_id.in_(following)).order_by(models.Media.created_at.desc()).offset(offset).limit(limit).all()

    @staticmethod
    def get_trending_feed(db: Session, limit: int = 20, offset: int = 0):
        # Get media from last 24 hours, order by (views + reactions)
        since = datetime.utcnow() - timedelta(days=1)
        media_query = db.query(models.Media).filter(models.Media.created_at >= since)
        # Annotate with view and reaction counts
        media_with_counts = media_query.outerjoin(models.View, models.Media.id == models.View.media_id)\
            .outerjoin(models.Reaction, models.Media.id == models.Reaction.media_id)\
            .group_by(models.Media.id)\
            .add_columns(
                func.count(models.View.id).label('view_count'),
                func.count(models.Reaction.id).label('reaction_count')
            )\
            .order_by(desc('view_count' + 'reaction_count'), models.Media.created_at.desc())\
            .offset(offset).limit(limit)
        # Return only Media objects
        return [row[0] for row in media_with_counts.all()]

    @staticmethod
    def search_media(db: Session, query: str = None, media_type: str = None, location: str = None, limit: int = 20, offset: int = 0):
        q = db.query(models.Media)
        if query:
            like_query = f"%{query}%"
            q = q.filter(
                (models.Media.description.ilike(like_query)) |
                (models.Media.hashtags.ilike(like_query))
            )
        if media_type:
            q = q.filter(models.Media.media_type == media_type)
        if location:
            q = q.filter(models.Media.location.ilike(f"%{location}%"))
        return q.order_by(models.Media.created_at.desc()).offset(offset).limit(limit).all()

    @staticmethod
    def add_favorite(db: Session, user_id: int, media_id: int):
        favorite = db.query(models.Favorite).filter(models.Favorite.user_id == user_id, models.Favorite.media_id == media_id).first()
        if favorite:
            return favorite
        favorite = models.Favorite(user_id=user_id, media_id=media_id)
        db.add(favorite)
        db.commit()
        db.refresh(favorite)
        return favorite

    @staticmethod
    def remove_favorite(db: Session, user_id: int, media_id: int):
        favorite = db.query(models.Favorite).filter(models.Favorite.user_id == user_id, models.Favorite.media_id == media_id).first()
        if favorite:
            db.delete(favorite)
            db.commit()
        return favorite

    @staticmethod
    def list_favorites(db: Session, user_id: int):
        return db.query(models.Favorite).filter(models.Favorite.user_id == user_id).all() 