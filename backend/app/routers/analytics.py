from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta

from ..database import get_db
from ..models import User, Question, Answer, Comment, Tag
from ..schemas import AnalyticsOverview, PopularTag, TopUser

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])

@router.get("/overview", response_model=AnalyticsOverview)
def get_analytics_overview(db: Session = Depends(get_db)):
    """Get platform analytics overview"""
    total_users = db.query(func.count(User.id)).scalar()
    total_questions = db.query(func.count(Question.id)).scalar()
    total_answers = db.query(func.count(Answer.id)).scalar()
    total_comments = db.query(func.count(Comment.id)).scalar()
    resolved_questions = db.query(func.count(Question.id)).filter(Question.is_resolved == True).scalar()
    
    # Questions created today
    today = datetime.utcnow().date()
    questions_today = db.query(func.count(Question.id)).filter(
        func.date(Question.created_at) == today
    ).scalar()
    
    return {
        "total_users": total_users or 0,
        "total_questions": total_questions or 0,
        "total_answers": total_answers or 0,
        "total_comments": total_comments or 0,
        "resolved_questions": resolved_questions or 0,
        "questions_today": questions_today or 0
    }

@router.get("/popular-tags")
def get_popular_tags(limit: int = 10, db: Session = Depends(get_db)):
    """Get most popular tags by question count"""
    popular_tags = db.query(
        Tag.name,
        func.count(Question.id).label('question_count')
    ).join(Tag.questions).group_by(Tag.name).order_by(
        desc('question_count')
    ).limit(limit).all()
    
    return [
        {"name": tag.name, "question_count": tag.question_count}
        for tag in popular_tags
    ]

@router.get("/top-users")
def get_top_users(limit: int = 10, db: Session = Depends(get_db)):
    """Get top users by reputation"""
    top_users = db.query(
        User.id,
        User.username,
        User.reputation,
        func.count(Question.id).label('question_count'),
        func.count(Answer.id).label('answer_count')
    ).outerjoin(Question, User.id == Question.author_id
    ).outerjoin(Answer, User.id == Answer.author_id
    ).group_by(User.id).order_by(desc(User.reputation)).limit(limit).all()
    
    return [
        {
            "id": user.id,
            "username": user.username,
            "reputation": user.reputation,
            "question_count": user.question_count or 0,
            "answer_count": user.answer_count or 0
        }
        for user in top_users
    ]

@router.get("/activity")
def get_activity_stats(days: int = 7, db: Session = Depends(get_db)):
    """Get activity statistics for the past N days"""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    questions_per_day = db.query(
        func.date(Question.created_at).label('date'),
        func.count(Question.id).label('count')
    ).filter(Question.created_at >= start_date).group_by(
        func.date(Question.created_at)
    ).all()
    
    answers_per_day = db.query(
        func.date(Answer.created_at).label('date'),
        func.count(Answer.id).label('count')
    ).filter(Answer.created_at >= start_date).group_by(
        func.date(Answer.created_at)
    ).all()
    
    return {
        "questions": [{"date": str(q.date), "count": q.count} for q in questions_per_day],
        "answers": [{"date": str(a.date), "count": a.count} for a in answers_per_day]
    }
