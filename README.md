# Community Q&A Platform

A full-stack question and answer platform built with FastAPI and vanilla JavaScript.

## Features

- 🔐 User Authentication (JWT)
- ❓ Questions and Answers
- 👍 Upvote/Downvote System
- 💬 Comments
- 🏷️ Tag System
- 🔍 Search Functionality
- 📊 Analytics Dashboard
- 🏆 Reputation System
- 👤 User Profiles

## Tech Stack

**Backend:**
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- JWT Authentication

**Frontend:**
- HTML5, CSS3
- Vanilla JavaScript
- Chart.js (for analytics)

## Project Structure

```
qa-platform/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── auth.py
│   │   ├── dependencies.py
│   │   └── routers/
│   │       ├── __init__.py
│   │       ├── users.py
│   │       ├── questions.py
│   │       ├── answers.py
│   │       ├── comments.py
│   │       ├── tags.py
│   │       └── analytics.py
│   ├── alembic/
│   ├── tests/
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── question.html
│   ├── ask-question.html
│   ├── profile.html
│   ├── analytics.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── main.js
│       ├── auth.js
│       ├── questions.js
│       └── analytics.js
├── docker-compose.yml
├── Dockerfile
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.9+
- PostgreSQL
- Node.js (optional, for live server)

### Backend Setup

1. **Clone and navigate to project:**
```bash
cd qa-platform/backend
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Create `.env` file:**
```bash
cp .env.example .env
# Edit .env with your database credentials
```

5. **Initialize database:**
```bash
alembic upgrade head
```

6. **Run the application:**
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`
API documentation at `http://localhost:8000/docs`

### Frontend Setup

1. **Navigate to frontend:**
```bash
cd ../frontend
```

2. **Serve with Python:**
```bash
python -m http.server 8080
```

Or use any static file server. The frontend will be available at `http://localhost:8080`

### Docker Setup (Alternative)

```bash
docker-compose up --build
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user

### Questions
- `GET /api/questions` - List all questions
- `GET /api/questions/{id}` - Get question details
- `POST /api/questions` - Create question
- `PUT /api/questions/{id}` - Update question
- `DELETE /api/questions/{id}` - Delete question
- `POST /api/questions/{id}/vote` - Vote on question

### Answers
- `GET /api/questions/{id}/answers` - Get answers for question
- `POST /api/questions/{id}/answers` - Create answer
- `PUT /api/answers/{id}` - Update answer
- `DELETE /api/answers/{id}` - Delete answer
- `POST /api/answers/{id}/vote` - Vote on answer
- `POST /api/answers/{id}/accept` - Accept answer

### Comments
- `GET /api/questions/{id}/comments` - Get comments
- `GET /api/answers/{id}/comments` - Get comments
- `POST /api/questions/{id}/comments` - Add comment
- `POST /api/answers/{id}/comments` - Add comment

### Tags
- `GET /api/tags` - List all tags
- `GET /api/tags/{name}/questions` - Get questions by tag

### Users
- `GET /api/users/{id}` - Get user profile
- `PUT /api/users/{id}` - Update profile
- `GET /api/users/{id}/questions` - User's questions
- `GET /api/users/{id}/answers` - User's answers

### Analytics
- `GET /api/analytics/overview` - Platform statistics
- `GET /api/analytics/popular-tags` - Popular tags
- `GET /api/analytics/top-users` - Top users by reputation

## Environment Variables

Create a `.env` file in the backend directory:

```
DATABASE_URL=postgresql://user:password@localhost/qa_platform
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## Testing

```bash
cd backend
pytest
```

## Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## Future Enhancements

- [ ] Real-time notifications (WebSockets)
- [ ] Email verification
- [ ] Image upload for questions/answers
- [ ] Advanced search with filters
- [ ] Markdown preview
- [ ] Mobile responsive design
- [ ] Dark mode
- [ ] API rate limiting
- [ ] Pagination optimization
- [ ] Redis caching

## License

MIT License

## Contact

Your Name - ashokkumar
