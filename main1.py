from fastapi import FastAPI

from app import models,auth
from app.database import engine
from app.routers import post, user

app = FastAPI()

models.Base.metadata.create_all(bind=engine)

app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)




