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




class ArticleReadHistory(Base):
    __tablename__ = "article_read_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    article_id = Column(Integer)
    read_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Articles(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    description = Column(String, nullable=True)
    source_id = Column(Integer)
    source_name = Column(String, nullable=True)
    source_logo_url = Column(String, nullable=True)
    original_url = Column(String)
    image_url = Column(String, nullable=True)
    category = Column(String, nullable=True)
    trending_score = Column(Float, nullable=True)
    like_count = Column(Integer, nullable=True)
    dislike_count = Column(Integer, nullable=True)
    favorite_count = Column(Integer, nullable=True)
    share_count = Column(Integer, nullable=True)
    published_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    fetched_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Engagements(Base):
    __tablename__ = "engagements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    article_id = Column(Integer)
    type = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FlaggedArticles(Base):
    __tablename__ = "flagged_articles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    article_id = Column(Integer)
    flagged_by_user_id = Column(Integer, nullable=True)
    reason = Column(String, nullable=True)
    status = Column(String, nullable=True)
    reviewed_by_admin_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    reviewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NewsSources(Base):
    __tablename__ = "news_sources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    logo_url = Column(String, nullable=True)
    feed_url = Column(String)
    country = Column(String, nullable=True)
    authority_weight = Column(Float, nullable=True)
    is_active = Column(Integer, nullable=True)
    last_fetched_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Shares(Base):
    __tablename__ = "shares"

    id = Column(Integer, primary_key=True, autoincrement=True)
    article_id = Column(Integer)
    user_id = Column(Integer, nullable=True)
    platform = Column(String)
    shared_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TrendingAlgorithmConfig(Base):
    __tablename__ = "trending_algorithm_config"

    id = Column(Integer, primary_key=True, autoincrement=True)
    config_key = Column(String)
    config_value = Column(Float)
    description = Column(String, nullable=True)
    updated_by_admin_id = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserNotificationPreferences(Base):
    __tablename__ = "user_notification_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    breaking_news_alerts = Column(Integer, nullable=True)
    topic_alerts = Column(Integer, nullable=True)
    alert_topics = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    username = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    role = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


