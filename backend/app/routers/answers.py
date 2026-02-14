from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import User, Question, Answer, AnswerVote
from ..schemas import AnswerCreate, AnswerResponse, AnswerUpdate, VoteCreate
from ..auth import get_current_active_user
from ..dependencies import get_question_or_404, get_answer_or_404, verify_answer_owner

router = APIRouter(prefix="/api", tags=["Answers"])

@router.get("/questions/{question_id}/answers", response_model=List[AnswerResponse])
def get_answers(
    question: Question = Depends(get_question_or_404),
    db: Session = Depends(get_db)
):
    """Get all answers for a question"""
    answers = db.query(Answer).filter(
        Answer.question_id == question.id
    ).order_by(Answer.is_accepted.desc(), Answer.vote_count.desc()).all()
    
    return answers

@router.post("/questions/{question_id}/answers", response_model=AnswerResponse, status_code=status.HTTP_201_CREATED)
def create_answer(
    question_id: int,
    answer: AnswerCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new answer"""
    # Verify question exists
    question = get_question_or_404(question_id, db)
    
    # Create answer
    db_answer = Answer(
        content=answer.content,
        question_id=question_id,
        author_id=current_user.id
    )
    
    db.add(db_answer)
    db.commit()
    db.refresh(db_answer)
    
    # Add reputation to user
    current_user.reputation += 10
    db.commit()
    
    return db_answer

@router.put("/answers/{answer_id}", response_model=AnswerResponse)
def update_answer(
    answer_update: AnswerUpdate,
    answer: Answer = Depends(verify_answer_owner),
    db: Session = Depends(get_db)
):
    """Update an answer"""
    for key, value in answer_update.dict(exclude_unset=True).items():
        setattr(answer, key, value)
    
    db.commit()
    db.refresh(answer)
    
    return answer

@router.delete("/answers/{answer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_answer(
    answer: Answer = Depends(verify_answer_owner),
    db: Session = Depends(get_db)
):
    """Delete an answer"""
    db.delete(answer)
    db.commit()
    return None

@router.post("/answers/{answer_id}/vote", response_model=dict)
def vote_answer(
    answer_id: int,
    vote: VoteCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Vote on an answer"""
    answer = get_answer_or_404(answer_id, db)
    
    # Check if user already voted
    existing_vote = db.query(AnswerVote).filter(
        AnswerVote.answer_id == answer_id,
        AnswerVote.user_id == current_user.id
    ).first()
    
    if vote.vote_type == 0:  # Remove vote
        if existing_vote:
            answer.vote_count -= existing_vote.vote_type
            answer.author.reputation -= (existing_vote.vote_type * 10)
            db.delete(existing_vote)
    else:
        if existing_vote:
            # Update existing vote
            answer.vote_count -= existing_vote.vote_type
            answer.author.reputation -= (existing_vote.vote_type * 10)
            existing_vote.vote_type = vote.vote_type
            answer.vote_count += vote.vote_type
            answer.author.reputation += (vote.vote_type * 10)
        else:
            # Create new vote
            new_vote = AnswerVote(
                answer_id=answer_id,
                user_id=current_user.id,
                vote_type=vote.vote_type
            )
            db.add(new_vote)
            answer.vote_count += vote.vote_type
            answer.author.reputation += (vote.vote_type * 10)
    
    db.commit()
    
    return {"message": "Vote recorded", "vote_count": answer.vote_count}

@router.post("/answers/{answer_id}/accept", response_model=AnswerResponse)
def accept_answer(
    answer_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Accept an answer (only question author can do this)"""
    answer = get_answer_or_404(answer_id, db)
    question = answer.question
    
    # Check if user is the question author
    if question.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the question author can accept answers"
        )
    
    # Unaccept any previously accepted answer
    previous_accepted = db.query(Answer).filter(
        Answer.question_id == question.id,
        Answer.is_accepted == True
    ).first()
    
    if previous_accepted:
        previous_accepted.is_accepted = False
        previous_accepted.author.reputation -= 15
    
    # Accept this answer
    answer.is_accepted = True
    question.is_resolved = True
    question.accepted_answer_id = answer_id
    
    # Add reputation to answer author
    answer.author.reputation += 15
    
    db.commit()
    db.refresh(answer)
    
    return answer
