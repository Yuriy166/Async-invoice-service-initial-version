from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    preferred_currency: Mapped[str] = mapped_column(String(3), nullable=False, default="RUB")
