\# Full-Stack Developer Management System



A full-stack web application built using FastAPI and Angular to manage developer records securely.



The application includes user authentication, role-based access control, developer management, and file uploads with backend validation.





Technologies Used



&#x20;Backend

\- Python

\- FastAPI

\- SQLAlchemy

\- SQLite

\- JWT Authentication

\- Pytest



Frontend

\- Angular

\- TypeScript

\- HTML

\- CSS

\- RxJS



Tools

\- Git and GitHub

\- Visual Studio Code





Features



\- User registration and login

\- JWT-based authentication

\- Access and refresh token management

\- Role-based access control (Admin and User)

\- Create, view, update, and delete developer records

\- Search developers by name or skill

\- Pagination and sorting

\- Secure file uploads

\- File type, size, extension, and content validation

\- Backend API testing using Pytest

\- Angular frontend integration with FastAPI





Project Structure



python/

│

├── main.py

├── auth.py

├── security.py

├── database.py

├── models.py

├── schemas.py

├── uploads.py

├── test\_main.py

├── test\_security.py

├── requirements.txt

├── .gitignore

├── README.md

│

└── developers-frontend/

&#x20;   ├── src/

&#x20;   │   └── app/

&#x20;   │       ├── components/

&#x20;   │       ├── file-upload/

&#x20;   │       ├── interceptors/

&#x20;   │       └── services/

&#x20;   ├── package.json

&#x20;   └── angular.json





Installation and Setup



1\. Clone the repository



git clone https://github.com/sukanyaRao-15/fullstack-developer-management.git

cd fullstack-developer-management





&#x20;2. Backend setup



Create and activate a virtual environment:



python -m venv .venv

.venv\\Scripts\\activate



Install dependencies:





pip install -r requirements.txt



Create a `.env` file in the project root and configure your JWT secret:





SECRET\_KEY=your-own-secure-secret-key





Start the FastAPI server:





uvicorn main:app --reload





Open the API documentation:



http://127.0.0.1:8000/docs



3\. Frontend setup



Open a second terminal:





cd developers-frontend

npm install

ng serve





Open the Angular application:



http://localhost:4200



4\. Run backend tests



From the project root:



pytest -v





API Endpoints



Authentication

\- `POST /auth/register` - Register a user

\- `POST /auth/login` - Login

\- `POST /auth/refresh` - Refresh access token

\- `GET /auth/me` - Get current user details



Developer Management

\- `GET /db/developers` - Get developer records

\- `POST /db/developers` - Add a developer

\- `GET /db/developers/{id}` - Get developer details

\- `PUT /db/developers/{id}` - Update a developer

\- `DELETE /db/developers/{id}` - Delete a developer (Admin only)



File Upload

\- `POST /uploads/` - Upload a file



Note: Protected endpoints require a valid access token.



Testing



The backend includes automated tests using Pytest.



To run the test suite:





pytest -v





The project test suite currently contains 60 passing tests covering authentication, developer management, role-based access, security, and file uploads.



Author



Developed as a full-stack learning project using FastAPI and Angular.

