from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import User, Comment
from ..schemas import CommentCreate, CommentResponse
from ..auth import get_current_active_user
from ..dependencies import get_question_or_404, get_answer_or_404

router = APIRouter(prefix="/api", tags=["Comments"])

@router.get("/questions/{question_id}/comments", response_model=List[CommentResponse])
def get_question_comments(
    question_id: int,
    db: Session = Depends(get_db)
):
    """Get all comments for a question"""
    comments = db.query(Comment).filter(
        Comment.question_id == question_id
    ).order_by(Comment.created_at).all()
    
    return comments

@router.get("/answers/{answer_id}/comments", response_model=List[CommentResponse])
def get_answer_comments(
    answer_id: int,
    db: Session = Depends(get_db)
):
    """Get all comments for an answer"""
    comments = db.query(Comment).filter(
        Comment.answer_id == answer_id
    ).order_by(Comment.created_at).all()
    
    return comments

@router.post("/questions/{question_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_question_comment(
    question_id: int,
    comment: CommentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add a comment to a question"""
    # Verify question exists
    get_question_or_404(question_id, db)
    
    db_comment = Comment(
        content=comment.content,
        question_id=question_id,
        author_id=current_user.id
    )
    
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    
    # Add reputation
    current_user.reputation += 2
    db.commit()
    
    return db_comment

@router.post("/answers/{answer_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_answer_comment(
    answer_id: int,
    comment: CommentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add a comment to an answer"""
    # Verify answer exists
    get_answer_or_404(answer_id, db)
    
    db_comment = Comment(
        content=comment.content,
        answer_id=answer_id,
        author_id=current_user.id
    )
    
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    
    # Add reputation
    current_user.reputation += 2
    db.commit()
    
    return db_comment

@router.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a comment"""
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )
    
    if comment.author_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this comment"
        )
    
    db.delete(comment)
    db.commit()
    
    return None
