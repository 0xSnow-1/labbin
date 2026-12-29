from sqlalchemy.schema import CreateTable
from sqlalchemy.dialects import postgresql
from app.support_models import Organization, User, Ticket, Comment

for table in (Organization, User, Ticket, Comment):
    print(CreateTable(table.__table__).compile(dialect=postgresql.dialect()))