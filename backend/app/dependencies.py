from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from .database import get_db
from .models import User, Question, Answer
from .auth import get_current_active_user

def get_question_or_404(question_id: int, db: Session = Depends(get_db)) -> Question:
    """Get question by ID or raise 404"""
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    return question

def get_answer_or_404(answer_id: int, db: Session = Depends(get_db)) -> Answer:
    """Get answer by ID or raise 404"""
    answer = db.query(Answer).filter(Answer.id == answer_id).first()
    if not answer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Answer not found"
        )
    return answer

def verify_question_owner(
    question: Question = Depends(get_question_or_404),
    current_user: User = Depends(get_current_active_user)
) -> Question:
    """Verify that current user owns the question"""
    if question.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify this question"
        )
    return question

def verify_answer_owner(
    answer: Answer = Depends(get_answer_or_404),
    current_user: User = Depends(get_current_active_user)
) -> Answer:
    """Verify that current user owns the answer"""
    if answer.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify this answer"
        )
    return answer
