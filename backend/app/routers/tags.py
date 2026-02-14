from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from ..database import get_db
from ..models import Tag, Question
from ..schemas import TagCreate, TagResponse

router = APIRouter(prefix="/api/tags", tags=["Tags"])

@router.get("", response_model=List[dict])
def get_tags(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get all tags with question counts"""
    tags = db.query(
        Tag.id,
        Tag.name,
        Tag.description,
        func.count(Question.id).label('question_count')
    ).outerjoin(Tag.questions).group_by(Tag.id).offset(skip).limit(limit).all()
    
    return [
        {
            "id": tag.id,
            "name": tag.name,
            "description": tag.description,
            "question_count": tag.question_count
        }
        for tag in tags
    ]

@router.get("/{tag_name}/questions", response_model=List)
def get_questions_by_tag(
    tag_name: str,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all questions with a specific tag"""
    tag = db.query(Tag).filter(Tag.name == tag_name.lower()).first()
    
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tag not found"
        )
    
    questions = db.query(Question).join(Question.tags).filter(
        Tag.id == tag.id
    ).offset(skip).limit(limit).all()
    
    return questions

@router.post("", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
def create_tag(
    tag: TagCreate,
    db: Session = Depends(get_db)
):
    """Create a new tag (admin only in production)"""
    existing_tag = db.query(Tag).filter(Tag.name == tag.name.lower()).first()
    
    if existing_tag:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tag already exists"
        )
    
    db_tag = Tag(
        name=tag.name.lower(),
        description=tag.description
    )
    
    db.add(db_tag)
    db.commit()
    db.refresh(db_tag)
    
    return db_tag
