from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ArticleReadHistory(BaseModel):
    user_id: int
    article_id: int
    read_at_dt: Optional[Any]=None


class ReadArticleReadHistory(BaseModel):
    user_id: int
    article_id: int
    read_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Articles(BaseModel):
    title: str
    description: Optional[str]=None
    source_id: int
    source_name: Optional[str]=None
    source_logo_url: Optional[str]=None
    original_url: str
    image_url: Optional[str]=None
    category: Optional[str]=None
    trending_score: Optional[float]=None
    like_count: Optional[Union[int, float]]=None
    dislike_count: Optional[Union[int, float]]=None
    favorite_count: Optional[Union[int, float]]=None
    share_count: Optional[Union[int, float]]=None
    published_at_dt: Optional[Any]=None
    fetched_at_dt: Optional[Any]=None


class ReadArticles(BaseModel):
    title: str
    description: Optional[str]=None
    source_id: int
    source_name: Optional[str]=None
    source_logo_url: Optional[str]=None
    original_url: str
    image_url: Optional[str]=None
    category: Optional[str]=None
    trending_score: Optional[float]=None
    like_count: Optional[Union[int, float]]=None
    dislike_count: Optional[Union[int, float]]=None
    favorite_count: Optional[Union[int, float]]=None
    share_count: Optional[Union[int, float]]=None
    published_at_dt: Optional[Any]=None
    fetched_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Engagements(BaseModel):
    user_id: int
    article_id: int
    type: str
    created_at_dt: Optional[Any]=None


class ReadEngagements(BaseModel):
    user_id: int
    article_id: int
    type: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FlaggedArticles(BaseModel):
    article_id: int
    flagged_by_user_id: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    status: Optional[str]=None
    reviewed_by_admin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    reviewed_at_dt: Optional[Any]=None


class ReadFlaggedArticles(BaseModel):
    article_id: int
    flagged_by_user_id: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    status: Optional[str]=None
    reviewed_by_admin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    reviewed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NewsSources(BaseModel):
    name: str
    logo_url: Optional[str]=None
    feed_url: str
    country: Optional[str]=None
    authority_weight: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    last_fetched_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadNewsSources(BaseModel):
    name: str
    logo_url: Optional[str]=None
    feed_url: str
    country: Optional[str]=None
    authority_weight: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    last_fetched_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Shares(BaseModel):
    article_id: int
    user_id: Optional[Union[int, float]]=None
    platform: str
    shared_at_dt: Optional[Any]=None


class ReadShares(BaseModel):
    article_id: int
    user_id: Optional[Union[int, float]]=None
    platform: str
    shared_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TrendingAlgorithmConfig(BaseModel):
    config_key: str
    config_value: float
    description: Optional[str]=None
    updated_by_admin_id: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadTrendingAlgorithmConfig(BaseModel):
    config_key: str
    config_value: float
    description: Optional[str]=None
    updated_by_admin_id: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserNotificationPreferences(BaseModel):
    user_id: int
    breaking_news_alerts: Optional[Union[int, float]]=None
    topic_alerts: Optional[Union[int, float]]=None
    alert_topics: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadUserNotificationPreferences(BaseModel):
    user_id: int
    breaking_news_alerts: Optional[Union[int, float]]=None
    topic_alerts: Optional[Union[int, float]]=None
    alert_topics: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    username: Optional[str]=None
    avatar_url: Optional[str]=None
    role: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    username: Optional[str]=None
    avatar_url: Optional[str]=None
    role: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostArticleReadHistory(BaseModel):
    user_id: int = Field(...)
    article_id: int = Field(...)
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutArticleReadHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    article_id: int = Field(...)
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTrendingAlgorithmConfig(BaseModel):
    config_key: str = Field(..., max_length=100)
    config_value: Any = Field(...)
    description: Optional[str]=None
    updated_by_admin_id: Optional[int]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTrendingAlgorithmConfigId(BaseModel):
    id: str = Field(..., max_length=100)
    config_key: str = Field(..., max_length=100)
    config_value: Any = Field(...)
    description: Optional[str]=None
    updated_by_admin_id: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEngagements(BaseModel):
    user_id: Union[int, float] = Field(...)
    article_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEngagementsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    article_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostArticles(BaseModel):
    title: str = Field(..., max_length=100)
    description: Optional[str]=None
    source_id: Union[int, float] = Field(...)
    source_name: Optional[str]=None
    source_logo_url: Optional[str]=None
    original_url: str = Field(..., max_length=100)
    image_url: Optional[str]=None
    category: Optional[str]=None
    trending_score: Optional[Any]=None
    like_count: Optional[Union[int, float]]=None
    dislike_count: Optional[Union[int, float]]=None
    favorite_count: Optional[Union[int, float]]=None
    share_count: Optional[Union[int, float]]=None
    published_at_dt: Optional[str]=None
    fetched_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNewsSources(BaseModel):
    name: str = Field(..., max_length=100)
    logo_url: Optional[str]=None
    feed_url: str = Field(..., max_length=100)
    country: Optional[str]=None
    authority_weight: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    last_fetched_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNewsSourcesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    logo_url: Optional[str]=None
    feed_url: str = Field(..., max_length=100)
    country: Optional[str]=None
    authority_weight: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    last_fetched_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFlaggedArticles(BaseModel):
    article_id: Union[int, float] = Field(...)
    flagged_by_user_id: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    status: Optional[str]=None
    reviewed_by_admin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    reviewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFlaggedArticlesId(BaseModel):
    id: str = Field(..., max_length=100)
    article_id: Union[int, float] = Field(...)
    flagged_by_user_id: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    status: Optional[str]=None
    reviewed_by_admin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    reviewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShares(BaseModel):
    article_id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    platform: str = Field(..., max_length=30)
    shared_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSharesId(BaseModel):
    id: str = Field(..., max_length=100)
    article_id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    platform: str = Field(..., max_length=30)
    shared_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    username: Optional[str]=None
    avatar_url: Optional[str]=None
    role: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: Optional[str]=None
    avatar_url: Optional[str]=None
    role: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUserNotificationPreferences(BaseModel):
    user_id: Union[int, float] = Field(...)
    breaking_news_alerts: Optional[Union[int, float]]=None
    topic_alerts: Optional[Union[int, float]]=None
    alert_topics: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserNotificationPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    breaking_news_alerts: Optional[Union[int, float]]=None
    topic_alerts: Optional[Union[int, float]]=None
    alert_topics: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutArticlesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=100)
    description: Optional[str]=None
    source_id: Union[int, float] = Field(...)
    source_name: Optional[str]=None
    source_logo_url: Optional[str]=None
    original_url: str = Field(..., max_length=100)
    image_url: Optional[str]=None
    category: Optional[str]=None
    trending_score: Optional[Any]=None
    like_count: Optional[Union[int, float]]=None
    dislike_count: Optional[Union[int, float]]=None
    favorite_count: Optional[Union[int, float]]=None
    share_count: Optional[Union[int, float]]=None
    published_at_dt: Optional[str]=None
    fetched_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetArticleReadHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_article_read_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTrendingAlgorithmConfigIdQueryParams(BaseModel):
    """Query parameter validation for get_trending_algorithm_config_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetArticlesIdQueryParams(BaseModel):
    """Query parameter validation for get_articles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSharesIdQueryParams(BaseModel):
    """Query parameter validation for get_shares_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEngagementsIdQueryParams(BaseModel):
    """Query parameter validation for get_engagements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFlaggedArticlesIdQueryParams(BaseModel):
    """Query parameter validation for get_flagged_articles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNewsSourcesIdQueryParams(BaseModel):
    """Query parameter validation for get_news_sources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNewsSourcesIdQueryParams(BaseModel):
    """Query parameter validation for delete_news_sources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFlaggedArticlesIdQueryParams(BaseModel):
    """Query parameter validation for delete_flagged_articles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSharesIdQueryParams(BaseModel):
    """Query parameter validation for delete_shares_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteArticlesIdQueryParams(BaseModel):
    """Query parameter validation for delete_articles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTrendingAlgorithmConfigIdQueryParams(BaseModel):
    """Query parameter validation for delete_trending_algorithm_config_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteArticleReadHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_article_read_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEngagementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_engagements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
