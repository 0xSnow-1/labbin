from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import engine
from app.models import Author, Book, Member

with Session(engine) as db:
    # CREATE
    author = Author(name="Ursula K. Le Guin")
    author.books.append(Book(title="The Dispossessed"))   # link through the relationship
    db.add(author)
    db.commit()
    print("created author id", author.id, "and book id", author.books[0].id)

    # READ
    book = db.scalars(select(Book).where(Book.title == "The Dispossessed")).first()
    print("read:", book.title, "by", book.author.name)
    print("by id:", db.get(Book, book.id).title)
    print("all books:", [b.title for b in db.scalars(select(Book)).all()])
    print("missing id:", db.get(Book, 999))

    # UPDATE
    book.title = "The Dispossessed: An Ambiguous Utopia"
    db.commit()
    print("updated:", db.get(Book, book.id).title)

    # DELETE
    db.delete(book)
    db.commit()
    print("books left:", db.scalars(select(Book)).all())

    # ROLLBACK
    db.add(Member(email="sam@x.com"))
    db.commit()
    try:
        db.add(Member(email="new@x.com"))    # fine
        db.add(Member(email="sam@x.com"))    # duplicate: breaks UNIQUE
        db.commit()
    except IntegrityError:
        db.rollback()
        print("rolled back")
    print("members:", [m.email for m in db.scalars(select(Member)).all()])

    # clean up so the script can be rerun
    db.delete(author)
    for m in db.scalars(select(Member)).all():
        db.delete(m)
    db.commit()