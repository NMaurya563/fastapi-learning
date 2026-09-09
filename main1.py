from fastapi import FastAPI

from app import models,auth
from app.database import engine, ensure_schema
from app.routers import post, user, vote

app = FastAPI()

models.Base.metadata.create_all(bind=engine)
ensure_schema()

app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(vote.router)




