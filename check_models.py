from sqlalchemy.schema import CreateTable
from sqlalchemy.dialects import postgresql
from app.models import Author, Book, Loan, Member


for table in (Author, Book, Loan, Member):
    print(CreateTable(table.__table__).compile(dialect=postgresql.dialect()))





