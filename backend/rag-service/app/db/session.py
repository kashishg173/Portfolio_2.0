import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv()

# Serverless Postgres (Neon) closes idle connections, and Cloud Run instances
# sit idle between visits — so test a connection before using it (pre_ping)
# and retire old ones (recycle), instead of failing the first request after
# a quiet period. Small pool: at most a couple of instances run at once.
engine = create_engine(
    os.environ["DATABASE_URL"],
    pool_pre_ping=True,
    pool_recycle=240,
    pool_size=3,
    max_overflow=2,
    connect_args={"connect_timeout": 10},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
