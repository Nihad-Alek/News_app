import math
import re
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session, joinedload
from app.database_models import get_db, Article, Category

router = APIRouter(prefix="/api/news", tags=["news"])

def ok(data, pagination=None):
    body = {"success": True, "message": "OK", "data": data}
    if pagination is not None:
        body["pagination"] = pagination
    return body

def category_full(c):
    return {"id": c.id, "name": c.name, "slug": c.slug, "badge_color": c.badge_color}


def category_short(c):
    return {"id": c.id, "name": c.name, "badge_color": c.badge_color}


def author_obj(a):
    return {"id": a.id, "name": a.name}


def stats_obj(s):
    return {
        "likes_count": s.likes_count if s else 0,
        "shares_count": s.shares_count if s else 0,
        "bookmarks_count": s.bookmarks_count if s else 0,
    }


def parse_id(raw_id: str):
    if not re.fullmatch(r"\d+", raw_id, flags=re.ASCII):
        raise HTTPException(status_code=400, detail="Id written wrong")
    return int(raw_id)

@router.get("/featured")
def get_featured(db: Session = Depends(get_db)):
    stmt = (
        select(Article)
        .options(
            joinedload(Article.category),
            joinedload(Article.author),
            joinedload(Article.stats),
        )
        .where(Article.is_featured.is_(True))
        .order_by(Article.created_at.desc())
        .limit(1)
    )
    a = db.execute(stmt).unique().scalars().first()
    if a is None:
        return ok(None)

    return ok({
        "id": a.id,
        "title": a.title,
        "short_description": a.short_description,
        "image_url": a.image_url,
        "created_at": a.created_at,
        "read_time_minutes": a.read_time_minutes,
        "is_trending": a.is_trending,
        "category": category_full(a.category),
        "author": author_obj(a.author),
        "stats": stats_obj(a.stats),
    })


@router.get("/breaking")
def get_breaking(db: Session = Depends(get_db)):
    stmt = (
        select(Article.id, Article.title)
        .where(Article.is_breaking.is_(True))
        .order_by(Article.created_at.desc())
    )
    rows = db.execute(stmt).all()
    return ok([{"id": r.id, "title": r.title} for r in rows])


@router.get("/articles")
def get_articles(
    tab: Literal["latest", "think", "health"] = "latest",
    page: int = Query(1, ge=1),
    limit: int = Query(4, ge=1, le=50),
    db: Session = Depends(get_db),
):
    conditions = []
    if tab in ("think", "health"):
        conditions.append(Article.category.has(Category.slug == tab))

    total = db.scalar(select(func.count()).select_from(Article).where(*conditions)) or 0

    stmt = (
        select(Article)
        .options(
            joinedload(Article.category),
            joinedload(Article.author),
            joinedload(Article.stats),
        )
        .where(*conditions)
        .order_by(Article.created_at.desc())
        .limit(limit)
        .offset((page - 1) * limit)
    )
    articles = db.execute(stmt).unique().scalars().all()

    data = [
        {
            "id": a.id,
            "title": a.title,
            "short_description": a.short_description,
            "image_url": a.image_url,
            "created_at": a.created_at,
            "read_time_minutes": a.read_time_minutes,
            "category": category_full(a.category),
            "author": author_obj(a.author),
            "stats": stats_obj(a.stats),
        }
        for a in articles
    ]
    pagination = {
        "current_page": page,
        "total_pages": math.ceil(total / limit),
        "total_items": total,
        "limit": limit,
    }
    return ok(data, pagination)


@router.get("/live")
def get_live(db: Session = Depends(get_db)):
    stmt = (
        select(Article)
        .options(joinedload(Article.category))
        .where(Article.is_live.is_(True))
        .order_by(Article.created_at.desc())
        .limit(1)
    )
    a = db.execute(stmt).unique().scalars().first()
    if a is None:
        return ok(None)

    return ok({
        "id": a.id,
        "title": a.title,
        "image_url": a.image_url,
        "category": {"name": a.category.name},
    })


@router.get("/editors-picks")
def get_editors_picks(db: Session = Depends(get_db)):
    stmt = (
        select(Article)
        .options(joinedload(Article.category), joinedload(Article.stats))
        .where(Article.is_editors_pick.is_(True))
        .order_by(Article.created_at.desc())
    )
    articles = db.execute(stmt).unique().scalars().all()
    return ok([
        {
            "id": a.id,
            "title": a.title,
            "image_url": a.image_url,
            "category": category_short(a.category),
            "stats": stats_obj(a.stats),
        }
        for a in articles
    ])


@router.get("/{id}")
def get_news(id: str, db: Session = Depends(get_db)):
    news_id = parse_id(id)

    stmt = (
        select(Article)
        .options(
            joinedload(Article.category),
            joinedload(Article.author),
            joinedload(Article.stats),
        )
        .where(Article.id == news_id)
    )
    a = db.execute(stmt).unique().scalar_one_or_none()
    if a is None:
        raise HTTPException(status_code=404, detail="Information not found")

    s = a.stats
    return ok({
        "id": a.id,
        "title": a.title,
        "short_description": a.short_description,
        "content": a.content,
        "image_url": a.image_url,
        "created_at": a.created_at,
        "read_time_minutes": a.read_time_minutes,
        "is_trending": a.is_trending,
        "is_breaking": a.is_breaking,
        "is_live": a.is_live,
        "category": category_full(a.category),
        "author": author_obj(a.author),
        "stats": {**stats_obj(s), "comments_count": s.comments_count if s else 0},
    })


@router.get("/{id}/related")
def get_news_related(
    id: str,
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
):
    news_id = parse_id(id)

    category_id = db.scalar(select(Article.category_id).where(Article.id == news_id))
    if category_id is None:
        raise HTTPException(status_code=404, detail="Information not found")

    stmt = (
        select(Article)
        .options(joinedload(Article.category), joinedload(Article.stats))
        .where(Article.category_id == category_id, Article.id != news_id)
        .order_by(Article.created_at.desc())
        .limit(limit)
    )
    articles = db.execute(stmt).unique().scalars().all()
    return ok([
        {
            "id": a.id,
            "title": a.title,
            "short_description": a.short_description,
            "image_url": a.image_url,
            "category": category_full(a.category),
            "stats": stats_obj(a.stats),
        }
        for a in articles
    ])
