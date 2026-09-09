from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker
from app.config import settings

SQLALCHEMY_DATABASE_URL = f'postgresql+psycopg://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}'

engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False,autoflush=False,bind=engine)

Base = declarative_base()


def ensure_schema():
    if "posts" not in inspect(engine).get_table_names():
        return

    columns = {column["name"] for column in inspect(engine).get_columns("posts")}
    if "owner_id" not in columns:
        with engine.begin() as connection:
            connection.execute(
                text("ALTER TABLE posts ADD COLUMN owner_id INTEGER REFERENCES users(id)")
            )

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()