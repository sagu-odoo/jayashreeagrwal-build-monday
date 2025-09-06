import os
from fastapi import FastAPI
import uvicorn
from functions.database import create_db_and_tables

from routes.auth import router as auth_router
from routes.projects import router as project_router
from routes.tasks import router as tasks_router

app = FastAPI(title="Build Monday Backend")

app.include_router(auth_router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(project_router, prefix="/api/v1/project", tags=["Project"])
app.include_router(tasks_router, prefix="/api/v1/task", tags=["Task"])


@app.on_event("startup")
def on_startup():
    """Event handler to create the database tables when the app starts."""
    create_db_and_tables()


if __name__ == "__main__":
    uvicorn.run(app, host='127.0.0.1', port=int(os.environ.get('PORT', 8000)))
