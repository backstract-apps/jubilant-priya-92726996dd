from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class LaborerPortfolioImages(Base):
    __tablename__ = "laborer_portfolio_images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    laborer_id = Column(Integer, nullable=True)
    image_url = Column(String, nullable=True)
    caption = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LaborerProfiles(Base):
    __tablename__ = "laborer_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    profession = Column(String)
    experience_years = Column(Integer, nullable=True)
    hourly_rate = Column(Integer, nullable=True)
    city = Column(String, nullable=True)
    rating_avg = Column(Float, nullable=True)
    jobs_completed = Column(Integer, nullable=True)
    bio = Column(String, nullable=True)
    languages = Column(String, nullable=True)
    is_available = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ServiceBookings(Base):
    __tablename__ = "service_bookings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer, nullable=True)
    laborer_id = Column(Integer, nullable=True)
    scheduled_start_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    work_address = Column(String, nullable=True)
    work_description = Column(String, nullable=True)
    otp_code = Column(String, nullable=True)
    booking_status = Column(String, nullable=True)
    payment_status = Column(String, nullable=True)
    booking_fee_amount = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ServiceReviews(Base):
    __tablename__ = "service_reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer, nullable=True)
    rating_score = Column(Integer, nullable=True)
    review_text = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


