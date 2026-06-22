from fastapi import FastAPI
from app.routes.books import router
from app.routes import users
from app.routes import auth
from app.tasks.scheduler import scheduler
from app.tasks.overdue_reminder import send_overdue_reminders
app = FastAPI()
scheduler.add_job(send_overdue_reminders, 'interval', minutes=1)
scheduler.start()

@app.get("/")
def home():
    return {"message": "Welcome to Library API"}


app.include_router(router)
app.include_router(users.router)
app.include_router(auth.router)
