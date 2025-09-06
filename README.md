## Build Monday Backend API

This repository contains a RESTful API for build monday project built for the ODOO NMIT Hackathon. The backend is built with FastAPI and SQLModel, providing a robust and efficient foundation for managing users, projects, and tasks.

🚀 Features
User Authentication: Secure user registration and login with hashed passwords.

Project Management: Create, view, update, and delete projects.

Task Handling: Create, manage, and track tasks with assignees and deadlines.

Member Management: Add and remove members from projects with different roles.

Database: Uses a local SQLite database for development, with a schema designed for a relational database like PostgreSQL.

API Documentation: Automatic interactive API documentation (Swagger UI) for all endpoints.

🛠️ Tech Stack
Framework: FastAPI

ORM: SQLModel

Web Server: Uvicorn

Database: SQLite

Authentication: Passlib for password hashing

📦 Getting Started
Prerequisites
You need Python 3.8+ installed on your system.

Installation
Clone the repository:

cd your-project-folder

Create a virtual environment and activate it:

python -m venv venv
# For Windows
venv\Scripts\activate
# For macOS/Linux
source venv/bin/activate

Install the dependencies:

pip install -r requirements.txt

Run the application:

uvicorn main:app --reload

The --reload flag is for development, as it will automatically restart the server on code changes.

The API will be available at http://127.0.0.1:8000.

📄 API Documentation
All API endpoints are automatically documented by FastAPI. You can access the interactive documentation at the following URL: https://img-169528297296.us-central1.run.app/docs

☁️ Deployment on Google Cloud Platform (GCP)
This application is deployed on GCP Cloud Run

The frontend for the project at https://github.com/jayashreeagrwal/build-monday
