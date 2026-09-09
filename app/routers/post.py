from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.orm import selectinload
from typing import Optional
from sqlalchemy import func

from app import Oauth2, models, schemas
from app.database import get_db
from app.schemas import PostCreate, PostResponse

router = APIRouter()

@router.post("/posts", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(
    post: PostCreate,
    db: Session = Depends(get_db),
    current_user: int = Depends(Oauth2.get_current_user),
):
    new_post = models.Post(**post.model_dump(), owner_id=current_user.id)

    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post



@router.get("/posts", response_model=list[schemas.PostOut])
def get_posts(db: Session = Depends(get_db), current_user: int = Depends(Oauth2.get_current_user), limit: int = 10, skip: int = 0, search: Optional[str] = ""):
    result = (
        db.query(models.Post, func.count(models.Vote.post_id).label("vote_count"))
        .options(selectinload(models.Post.owner))
        .join(models.User, models.Post.owner_id == models.User.id)
        .outerjoin(models.Vote, models.Post.id == models.Vote.post_id)
        .filter(models.Post.title.contains(search))
        .group_by(models.Post.id)
        .limit(limit)
        .offset(skip)
        .all()
    )
    return [
        schemas.PostOut(
            title=post.title,
            content=post.content,
            published=post.published,
            Post=post,
            votes=vote_count,
        )
        for post, vote_count in result
    ]


@router.get("/posts/{post_id}", response_model=PostResponse)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: int = Depends(Oauth2.get_current_user)
):
    post = (
        db.query(models.Post)
        .options(selectinload(models.Post.owner))
        .filter(models.Post.id == post_id)
        .first()
    )
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    if post.owner_id is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post author not found")
    if post.owner_id is not None and post.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this post")
    return post


@router.put("/posts/{post_id}", response_model=PostResponse)
def update_post(
    post_id: int,
    post: PostCreate,
    db: Session = Depends(get_db),
    current_user: int = Depends(Oauth2.get_current_user)
):
    existing_post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not existing_post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    if existing_post.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this post")

    for field, value in post.model_dump().items():
        setattr(existing_post, field, value)

    db.commit()
    db.refresh(existing_post)
    return existing_post


@router.delete("/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: int = Depends(Oauth2.get_current_user)
):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    if post.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this post")

    db.delete(post)
    db.commit()