from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

# User Schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None

class UserResponse(UserBase):
    id: int
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    reputation: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Tag Schemas
class TagBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = None

class TagCreate(TagBase):
    pass

class TagResponse(TagBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Question Schemas
class QuestionBase(BaseModel):
    title: str = Field(..., min_length=10, max_length=255)
    content: str = Field(..., min_length=20)

class QuestionCreate(QuestionBase):
    tag_names: List[str] = []

class QuestionUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=10, max_length=255)
    content: Optional[str] = Field(None, min_length=20)
    tag_names: Optional[List[str]] = None

class QuestionResponse(QuestionBase):
    id: int
    author_id: int
    author: UserResponse
    view_count: int
    vote_count: int
    is_resolved: bool
    accepted_answer_id: Optional[int] = None
    tags: List[TagResponse]
    created_at: datetime
    updated_at: datetime
    answer_count: Optional[int] = 0
    
    class Config:
        from_attributes = True

# Answer Schemas
class AnswerBase(BaseModel):
    content: str = Field(..., min_length=20)

class AnswerCreate(AnswerBase):
    pass

class AnswerUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=20)

class AnswerResponse(AnswerBase):
    id: int
    question_id: int
    author_id: int
    author: UserResponse
    vote_count: int
    is_accepted: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Comment Schemas
class CommentBase(BaseModel):
    content: str = Field(..., min_length=5, max_length=500)

class CommentCreate(CommentBase):
    pass

class CommentResponse(CommentBase):
    id: int
    author_id: int
    author: UserResponse
    question_id: Optional[int] = None
    answer_id: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Vote Schemas
class VoteCreate(BaseModel):
    vote_type: int = Field(..., ge=-1, le=1)  # -1, 0 (remove), or 1

# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# Analytics Schemas
class AnalyticsOverview(BaseModel):
    total_users: int
    total_questions: int
    total_answers: int
    total_comments: int
    resolved_questions: int
    questions_today: int
    
class PopularTag(BaseModel):
    name: str
    question_count: int
    
class TopUser(BaseModel):
    id: int
    username: str
    reputation: int
    question_count: int
    answer_count: int
