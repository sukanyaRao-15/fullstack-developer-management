# Developer Management System

A full-stack web application built using **Angular 17** and **Python FastAPI** to manage developer information, user authentication, and file uploads.

## Project Overview

This application allows users to register, log in securely, and manage developer records through an interactive dashboard. It includes role-based access control, token-based authentication, and file management.

## Technologies Used

**Frontend**
- Angular 17
- TypeScript
- HTML5
- CSS3
- RxJS

**Backend**
- Python
- FastAPI
- SQLAlchemy
- SQLite
- JWT Authentication

**Testing**
- Pytest
- Angular testing tools

## Features

### Authentication and Security
- User registration and login
- JWT access and refresh tokens
- Refresh token rotation and revocation
- Protected API endpoints
- Role-based access control
- Admin-only developer deletion

### Developer Management
- Create and manage developer records
- Search developers by name or skill
- Pagination
- Sorting by different fields
- Edit and delete developer records

### File Management
- Upload PDF, PNG, and JPEG files
- 5 MB file size limit
- File type and content validation
- Unique filenames for uploaded files
- View uploaded files
- Download uploaded files

### User Interface
- Responsive dashboard
- Login and registration pages
- Success and error messages
- Mobile-friendly layout

## Project Structure

```text
python/
├── developers-frontend/
│   └── src/
│       └── app/
├── uploads/
├── auth.py
├── models.py
├── schemas.py
├── security.py
├── database.py
├── main.py
├── tests/
└── README.md
```

## Getting Started


### Backend Setup

Navigate to the main project directory:

```bash
cd python
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the required environment variables in a `.env` file. Do not commit secrets to GitHub.

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

Backend API documentation:

http://127.0.0.1:8000/docs


### Frontend Setup

Navigate to the frontend directory:

```bash
cd developers-frontend
npm install
ng serve
```

Open:

http://localhost:4200/

## Running Backend Tests

From the backend project directory, run:

```bash
pytest -v
```

## Database

The application uses SQLite with SQLAlchemy ORM for database operations.

## Future Improvements

- Cloud deployment
- Automated frontend and backend testing
- Improved application monitoring

## Author

Full-Stack Developer | Angular | Python | FastAPI