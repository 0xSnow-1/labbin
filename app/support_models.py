from datetime import datetime
from sqlalchemy import CheckConstraint, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class Organization(Base):
    __tablename__ = 'organizations'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    

class User(Base):
    __tablename__ = 'users'
    __table_args__ = (
        CheckConstraint("role IN ('customer', 'agent', 'admin')", name="ck_users_role"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    role: Mapped[str] 
    organization_id: Mapped[int | None] = mapped_column(ForeignKey('organizations.id'))


        

class Ticket(Base):
    __tablename__ = 'tickets'
    __table_args__ = (
        CheckConstraint("status IN ('open', 'in_progress', 'resolved')", name="ck_tickets_status"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    status: Mapped[str] = mapped_column(server_default='open')
    created_by: Mapped[int] = mapped_column(ForeignKey('users.id'))
    assigned_to: Mapped[int | None] = mapped_column(ForeignKey('users.id'))
    organization_id: Mapped[int] = mapped_column(ForeignKey('organizations.id'))
    created_at: Mapped[datetime] =  mapped_column(server_default=func.now())

class Comment(Base):
    __tablename__ = 'comments'
    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey('tickets.id'))
    author_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    text: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())














