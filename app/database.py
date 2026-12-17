from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from app.config import settings

engine = create_engine(settings.database_url)

class base(declarative_base):
    pass