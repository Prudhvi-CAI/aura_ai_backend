# ComplaintAI Backend

Production-ready FastAPI backend for the Complaint Categorizer & Smart Response System.

## Features
- FastAPI with OpenAPI/Swagger docs
- Async MongoDB persistence via Motor
- Complaint analysis endpoint with Gemini integration
- Complaint history CRUD
- Dashboard metrics endpoint
- File upload support for PDF, DOCX, images
- Global validation and exception handling

## Setup
1. Create a virtual environment
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and update values
4. Start the server: `uvicorn app.main:app --reload`

## Endpoints
- POST `/api/complaints/analyze`
- GET `/api/history`
- GET `/api/history/{id}`
- PATCH `/api/history/{id}`
- DELETE `/api/history/{id}`
- GET `/api/dashboard`
- GET `/api/health`

## Environment
- `MONGO_URI`
- `MONGO_DB_NAME`
- `GEMINI_API_KEY`
- `GEMINI_MODEL`
- `CORS_ORIGINS`

## API Docs
- Swagger UI: `/docs`
- ReDoc: `/redoc`
