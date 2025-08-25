from sqlmodel import create_engine, SQLModel
from app.config import settings
from app.models import * #noqa

engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))

def init_db():
    SQLModel.metadata.create_all(engine)