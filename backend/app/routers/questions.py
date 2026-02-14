from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional

from ..database import get_db
from ..models import User, Question, Tag, QuestionVote, Answer
from ..schemas import QuestionCreate, QuestionResponse, QuestionUpdate, VoteCreate
from ..auth import get_current_active_user
from ..dependencies import get_question_or_404, verify_question_owner

router = APIRouter(prefix="/api/questions", tags=["Questions"])

@router.get("", response_model=List[QuestionResponse])
def get_questions(
    skip: int = 0,
    limit: int = 20,
    tag: Optional[str] = None,
    search: Optional[str] = None,
    sort: str = Query("recent", regex="^(recent|votes|views)$"),
    db: Session = Depends(get_db)
):
    """Get all questions with optional filters"""
    query = db.query(Question)
    
    # Filter by tag
    if tag:
        query = query.join(Question.tags).filter(Tag.name == tag)
    
    # Search in title and content
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Question.title.ilike(search_term)) | (Question.content.ilike(search_term))
        )
    
    # Sorting
    if sort == "votes":
        query = query.order_by(desc(Question.vote_count))
    elif sort == "views":
        query = query.order_by(desc(Question.view_count))
    else:  # recent
        query = query.order_by(desc(Question.created_at))
    
    questions = query.offset(skip).limit(limit).all()
    
    # Add answer count to each question
    for question in questions:
        question.answer_count = db.query(Answer).filter(Answer.question_id == question.id).count()
    
    return questions

@router.get("/{question_id}", response_model=QuestionResponse)
def get_question(question: Question = Depends(get_question_or_404), db: Session = Depends(get_db)):
    """Get a specific question by ID"""
    # Increment view count
    question.view_count += 1
    db.commit()
    
    # Add answer count
    question.answer_count = db.query(Answer).filter(Answer.question_id == question.id).count()
    
    return question

@router.post("", response_model=QuestionResponse, status_code=status.HTTP_201_CREATED)
def create_question(
    question: QuestionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new question"""
    # Create question
    db_question = Question(
        title=question.title,
        content=question.content,
        author_id=current_user.id
    )
    
    # Handle tags
    for tag_name in question.tag_names:
        tag = db.query(Tag).filter(Tag.name == tag_name.lower()).first()
        if not tag:
            tag = Tag(name=tag_name.lower())
            db.add(tag)
        db_question.tags.append(tag)
    
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    
    # Add reputation to user
    current_user.reputation += 5
    db.commit()
    
    db_question.answer_count = 0
    
    return db_question

@router.put("/{question_id}", response_model=QuestionResponse)
def update_question(
    question_update: QuestionUpdate,
    question: Question = Depends(verify_question_owner),
    db: Session = Depends(get_db)
):
    """Update a question"""
    # Update basic fields
    for key, value in question_update.dict(exclude_unset=True, exclude={'tag_names'}).items():
        setattr(question, key, value)
    
    # Update tags if provided
    if question_update.tag_names is not None:
        question.tags.clear()
        for tag_name in question_update.tag_names:
            tag = db.query(Tag).filter(Tag.name == tag_name.lower()).first()
            if not tag:
                tag = Tag(name=tag_name.lower())
                db.add(tag)
            question.tags.append(tag)
    
    db.commit()
    db.refresh(question)
    
    question.answer_count = db.query(Answer).filter(Answer.question_id == question.id).count()
    
    return question

@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question(
    question: Question = Depends(verify_question_owner),
    db: Session = Depends(get_db)
):
    """Delete a question"""
    db.delete(question)
    db.commit()
    return None

@router.post("/{question_id}/vote", response_model=dict)
def vote_question(
    question_id: int,
    vote: VoteCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Vote on a question (upvote or downvote)"""
    question = get_question_or_404(question_id, db)
    
    # Check if user already voted
    existing_vote = db.query(QuestionVote).filter(
        QuestionVote.question_id == question_id,
        QuestionVote.user_id == current_user.id
    ).first()
    
    if vote.vote_type == 0:  # Remove vote
        if existing_vote:
            question.vote_count -= existing_vote.vote_type
            question.author.reputation -= (existing_vote.vote_type * 10)
            db.delete(existing_vote)
    else:
        if existing_vote:
            # Update existing vote
            question.vote_count -= existing_vote.vote_type
            question.author.reputation -= (existing_vote.vote_type * 10)
            existing_vote.vote_type = vote.vote_type
            question.vote_count += vote.vote_type
            question.author.reputation += (vote.vote_type * 10)
        else:
            # Create new vote
            new_vote = QuestionVote(
                question_id=question_id,
                user_id=current_user.id,
                vote_type=vote.vote_type
            )
            db.add(new_vote)
            question.vote_count += vote.vote_type
            question.author.reputation += (vote.vote_type * 10)
    
    db.commit()
    
    return {"message": "Vote recorded", "vote_count": question.vote_count}
