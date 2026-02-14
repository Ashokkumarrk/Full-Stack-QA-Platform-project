# Quick Start Guide

## Option 1: Using Docker (Recommended)

This is the easiest way to get started!

### Prerequisites
- Docker and Docker Compose installed

### Steps

1. **Navigate to project directory:**
```bash
cd qa-platform
```

2. **Start all services:**
```bash
docker-compose up --build
```

This will:
- Start PostgreSQL database
- Run database migrations
- Start FastAPI backend on port 8000
- Serve frontend on port 8080

3. **Access the application:**
- Frontend: http://localhost:8080
- API Documentation: http://localhost:8000/docs

4. **Stop the services:**
```bash
docker-compose down
```

---

## Option 2: Manual Setup

### Prerequisites
- Python 3.9+
- PostgreSQL
- Node.js (for serving frontend)

### Backend Setup

1. **Create PostgreSQL database:**
```sql
CREATE DATABASE qa_platform;
```

2. **Navigate to backend directory:**
```bash
cd qa-platform/backend
```

3. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

4. **Install dependencies:**
```bash
pip install -r requirements.txt
```

5. **Create .env file:**
```bash
cp .env.example .env
```

Edit `.env` with your database credentials:
```
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/qa_platform
SECRET_KEY=your-super-secret-key-here
```

6. **Run migrations:**
```bash
alembic upgrade head
```

7. **Start the backend:**
```bash
uvicorn app.main:app --reload
```

Backend will run on http://localhost:8000

### Frontend Setup

1. **Open new terminal, navigate to frontend:**
```bash
cd qa-platform/frontend
```

2. **Serve with Python:**
```bash
python -m http.server 8080
```

Or use any static file server you prefer.

Frontend will be available at http://localhost:8080

---

## First Steps After Installation

1. **Register an account:**
   - Go to http://localhost:8080/register.html
   - Create your first user account

2. **Ask a question:**
   - Click "Ask Question" button
   - Fill in title, description, and tags
   - Submit your question

3. **Explore features:**
   - Browse questions
   - Vote on questions/answers
   - View analytics dashboard
   - Check user profiles

---

## API Documentation

Once the backend is running, visit:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## Troubleshooting

### Database connection error
- Make sure PostgreSQL is running
- Check your DATABASE_URL in .env
- Verify database exists: `psql -U postgres -l`

### Port already in use
- Backend: Change port in uvicorn command: `--port 8001`
- Frontend: Use different port: `python -m http.server 8081`

### Alembic migration errors
```bash
# Reset migrations (development only)
alembic downgrade base
alembic upgrade head
```

### CORS errors
- Check that FRONTEND_URL in .env matches your frontend URL
- Restart backend after changing .env

---

## Default Test Data

You can create some test data manually or use the API to:
1. Register multiple users
2. Create questions with various tags
3. Add answers and comments
4. Vote on content

This will populate the analytics dashboard with meaningful data.

---

## Next Steps

- Customize the styling in `frontend/css/style.css`
- Add more features (notifications, advanced search, etc.)
- Deploy to production (see README.md for deployment guide)
- Set up CI/CD pipeline
- Add more comprehensive tests

Enjoy building your Q&A platform! 🚀
