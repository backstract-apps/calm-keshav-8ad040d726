

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-05811b2498484b8a84650663037ae3e9-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA1NzkxODYsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU5MmNhLTJlMDEtNzBhMC05ODFlLTFlM2JjNjU5MjVjZiJdfSwicnciOnsibnMiOlsiMDE5ZTkyY2EtMmUwMS03MGEwLTk4MWUtMWUzYmM2NTkyNWNmIl19fSwicmlkIjoiYjQ0NzU2MzItMzg1MC00ZGI4LTg3MDYtYjNhZDA1YzUxZThmIn0.k8NlygjWoXbFCfs941BeDKl5vd-GZq5-VnbJZjTcrDGUcq98rR3851yP_1Q6RKEx5m-X2_HmiMiWOFnqnmWyAQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

