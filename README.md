
# Full-Stack Developer Management System

A responsive full-stack web application built with **Angular 17, Python and FastAPI** to manage developer records, user authentication and file uploads.

The application demonstrates frontend and backend integration, secure authentication, role-based access control, database operations and file management.

## Application Highlights

- Responsive Angular dashboard
- User registration and login
- JWT access and refresh token authentication
- Admin and User roles
- Developer CRUD operations
- Search, sorting and pagination
- Secure file upload and download
- Automated backend testing with Pytest
- Cloudinary integration for persistent file storage
- Secure PDF, PNG and JPEG file uploads and downloads
- File validation for file types, extensions and file signatures
- Maximum file upload size of 5 MB
- Unique filenames to prevent file conflicts


## File Storage

The application uses Cloudinary for persistent file storage.

Features:
- Cloud-based storage for uploaded documents and images
- Supports PDF, PNG and JPEG files
- Authenticated upload and download endpoints
- Unique public IDs for uploaded files
- Original filenames preserved in the application
- File metadata stored in PostgreSQL
- Cloudinary credentials managed through environment variables


## Technologies Used

### Backend
- Python 3.12
- FastAPI
- SQLAlchemy
- SQLite (local development)
- PostgreSQL (production)
- Cloudinary (file storage)
- JWT Authentication
- Pytest

### Frontend
- Angular 17
- TypeScript
- HTML5
- CSS3
- RxJS

### Tools
- Git and GitHub
- Visual Studio Code
- VS Code Terminal



## Features

### Authentication and Security
- User registration and login
- JWT access and refresh token authentication
- Refresh token rotation and revocation
- Password hashing
- Role-based access control (Admin and User)
- Protected API endpoints

### Developer Management
- Create, view, update and delete developer records
- Search by developer name or skill
- Pagination and sorting
- Admin-only delete permissions

### File Management
- Upload PDF, PNG and JPEG files
- Maximum file size of 5 MB
- File extension, MIME type and content validation
- Unique filenames for uploaded files
- View uploaded files
- Download uploaded files

### Frontend
- Responsive Angular dashboard
- Login and registration pages
- Mobile-friendly layout
- Success and error messages
- Integration with FastAPI backend


## Project Structure

```text
fullstack-developer-management/
│
├── developers-frontend/
│   ├── src/
│   │   └── app/
│   │       ├── components/
│   │       │   ├── login/
│   │       │   └── register/
│   │       ├── file-upload/
│   │       ├── interceptors/
│   │       └── services/
│   ├── package.json
│   └── angular.json
│
├── main.py
├── auth.py
├── security.py
├── database.py
├── models.py
├── schemas.py
├── uploads.py
├── create_admin.py
├── test_main.py
├── test_security.py
├── requirements.txt
├── .gitignore
└── README.md
```






## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/sukanyaRao-15/fullstack-developer-management.git
cd fullstack-developer-management
```

### 2. Backend Setup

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

Create a `.env` file in the project root:

```env
DATABASE_URL=your_database_url
SECRET_KEY=your_secret_key
FRONTEND_URL=http://localhost:4200

CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

Open API documentation:

http://127.0.0.1:8000/docs

### 3. Frontend Setup

Open a second terminal:

```bash
cd developers-frontend
npm install
ng serve
```

Open the Angular application:

http://localhost:4200/

### 4. Run Backend Tests

From the project root:

```bash
pytest -v
```

### Testing
- Backend automated tests using Pytest
- Authentication and authorization tests
- Developer API tests
- File upload validation tests




## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Authenticate user |
| POST | `/auth/refresh` | Refresh access token |
| GET | `/auth/me` | Get current user details |

### Developer Management

| Method | Endpoint | Description |
|---|---|---|
| GET | `/db/developers` | Get developer records |
| POST | `/db/developers` | Add a developer |
| GET | `/db/developers/{id}` | Get developer details |
| PUT | `/db/developers/{id}` | Update developer details |
| DELETE | `/db/developers/{id}` | Delete developer (Admin only) |

### File Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/uploads/` | Upload a file |
| GET | `/uploads/` | List uploaded files |
| GET | `/uploads/download/{saved_filename}` | Download a file |

**Note:** Protected endpoints require a valid access token.


## Application Screenshots

Screenshots of the application will be added here.

### Login Page

![Login Page](screenshots/login.png)

### Registration Page

![Registration Page](screenshots/register.png)

### Developer Dashboard

![Developer Dashboard](screenshots/dashboard.png)

### Add Developer

![Add Developer](screenshots/add-developer.png)

### File Upload and Download

![File Upload and Download](screenshots/file-upload.png)


## Author

Full-Stack Developer | Angular | TypeScript | Python | FastAPI

Developed as a full-stack project to demonstrate frontend development, backend API design, authentication, database management and file handling.



