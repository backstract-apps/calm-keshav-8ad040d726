from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJmaXZlcnJfc2VsbGVyMjItMTIxQHlhaG9vLmNvbSIsICJ1c2VyX2lkIjogImIyOWYzNDIzMzFmNTQwZDY4ZDNkOGI2MjIyMjNiMzk1IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTQiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogImIyOWYzNDIzMzFmNTQwZDY4ZDNkOGI2MjIyMjNiMzk1IiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxMTg0MDIwLCAiZXhwaXJ5X3RpbWUiOiAxNzgxMTg0MDIwfZUqTvN_sdh7ZOfhI1hj26V4FPLSV4D7BDZy2QUIMj5u03l62iXpGY4M-2b6ykmZeK4yfOallDZtZvQZ316VJAQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_05811b2498484b8a84650663037ae3e9",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """rrstGTkeSPh2emAnL7fb_k_CSIEw69E0lQfVbBo9CJU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_shares(
    request: Request,
    db: Session,
):

    query = db.query(models.Shares)

    shares_all = query.all()
    shares_all = (
        [new_data.to_dict() for new_data in shares_all] if shares_all else shares_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shares_all": shares_all},
    }
    return res


async def get_flagged_articles(
    request: Request,
    db: Session,
):

    query = db.query(models.FlaggedArticles)

    flagged_articles_all = query.all()
    flagged_articles_all = (
        [new_data.to_dict() for new_data in flagged_articles_all]
        if flagged_articles_all
        else flagged_articles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flagged_articles_all": flagged_articles_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_articles(
    request: Request,
    db: Session,
):

    query = db.query(models.Articles)

    articles_all = query.all()
    articles_all = (
        [new_data.to_dict() for new_data in articles_all]
        if articles_all
        else articles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"articles_all": articles_all},
    }
    return res


async def get_news_sources(
    request: Request,
    db: Session,
):

    query = db.query(models.NewsSources)

    news_sources_all = query.all()
    news_sources_all = (
        [new_data.to_dict() for new_data in news_sources_all]
        if news_sources_all
        else news_sources_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"news_sources_all": news_sources_all},
    }
    return res


async def get_article_read_history(
    request: Request,
    db: Session,
):

    query = db.query(models.ArticleReadHistory)

    article_read_history_all = query.all()
    article_read_history_all = (
        [new_data.to_dict() for new_data in article_read_history_all]
        if article_read_history_all
        else article_read_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"article_read_history_all": article_read_history_all},
    }
    return res


async def get_article_read_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ArticleReadHistory)
    query = query.filter(and_(models.ArticleReadHistory.id == id))

    article_read_history_one = query.first()

    article_read_history_one = (
        (
            article_read_history_one.to_dict()
            if hasattr(article_read_history_one, "to_dict")
            else vars(article_read_history_one)
        )
        if article_read_history_one
        else article_read_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"article_read_history_one": article_read_history_one},
    }
    return res


async def post_article_read_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostArticleReadHistory,
):
    user_id: Union[int, float] = raw_data.user_id
    article_id: Union[int, float] = raw_data.article_id
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "article_id": article_id,
        "read_at_dt": read_at_dt,
    }
    new_article_read_history = models.ArticleReadHistory(**record_to_be_added)
    db.add(new_article_read_history)
    db.commit()
    db.refresh(new_article_read_history)
    article_read_history_inserted_record = new_article_read_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "article_read_history_inserted_record": article_read_history_inserted_record
        },
    }
    return res


async def put_article_read_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutArticleReadHistoryId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    article_id: Union[int, float] = raw_data.article_id
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    query = db.query(models.ArticleReadHistory)
    query = query.filter(and_(models.ArticleReadHistory.id == id))
    article_read_history_edited_record = query.first()

    if article_read_history_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "article_id": article_id,
            "read_at_dt": read_at_dt,
        }.items():
            setattr(article_read_history_edited_record, key, value)

        db.commit()

        db.refresh(article_read_history_edited_record)

        article_read_history_edited_record = (
            article_read_history_edited_record.to_dict()
            if hasattr(article_read_history_edited_record, "to_dict")
            else vars(article_read_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "article_read_history_edited_record": article_read_history_edited_record
        },
    }
    return res


async def get_trending_algorithm_config(
    request: Request,
    db: Session,
):

    query = db.query(models.TrendingAlgorithmConfig)

    trending_algorithm_config_all = query.all()
    trending_algorithm_config_all = (
        [new_data.to_dict() for new_data in trending_algorithm_config_all]
        if trending_algorithm_config_all
        else trending_algorithm_config_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trending_algorithm_config_all": trending_algorithm_config_all},
    }
    return res


async def get_trending_algorithm_config_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TrendingAlgorithmConfig)
    query = query.filter(and_(models.TrendingAlgorithmConfig.id == id))

    trending_algorithm_config_one = query.first()

    trending_algorithm_config_one = (
        (
            trending_algorithm_config_one.to_dict()
            if hasattr(trending_algorithm_config_one, "to_dict")
            else vars(trending_algorithm_config_one)
        )
        if trending_algorithm_config_one
        else trending_algorithm_config_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trending_algorithm_config_one": trending_algorithm_config_one},
    }
    return res


async def post_trending_algorithm_config(
    request: Request,
    db: Session,
    raw_data: schemas.PostTrendingAlgorithmConfig,
):
    config_key: str = raw_data.config_key
    config_value: float = raw_data.config_value
    description: str = raw_data.description
    updated_by_admin_id: Union[int, float] = raw_data.updated_by_admin_id
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "config_key": config_key,
        "description": description,
        "config_value": config_value,
        "updated_at_dt": updated_at_dt,
        "updated_by_admin_id": updated_by_admin_id,
    }
    new_trending_algorithm_config = models.TrendingAlgorithmConfig(**record_to_be_added)
    db.add(new_trending_algorithm_config)
    db.commit()
    db.refresh(new_trending_algorithm_config)
    trending_algorithm_config_inserted_record = new_trending_algorithm_config.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "trending_algorithm_config_inserted_record": trending_algorithm_config_inserted_record
        },
    }
    return res


async def put_trending_algorithm_config_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTrendingAlgorithmConfigId,
):
    id: str = raw_data.id
    config_key: str = raw_data.config_key
    config_value: float = raw_data.config_value
    description: str = raw_data.description
    updated_by_admin_id: Union[int, float] = raw_data.updated_by_admin_id
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.TrendingAlgorithmConfig)
    query = query.filter(and_(models.TrendingAlgorithmConfig.id == id))
    trending_algorithm_config_edited_record = query.first()

    if trending_algorithm_config_edited_record:
        for key, value in {
            "id": id,
            "config_key": config_key,
            "description": description,
            "config_value": config_value,
            "updated_at_dt": updated_at_dt,
            "updated_by_admin_id": updated_by_admin_id,
        }.items():
            setattr(trending_algorithm_config_edited_record, key, value)

        db.commit()

        db.refresh(trending_algorithm_config_edited_record)

        trending_algorithm_config_edited_record = (
            trending_algorithm_config_edited_record.to_dict()
            if hasattr(trending_algorithm_config_edited_record, "to_dict")
            else vars(trending_algorithm_config_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "trending_algorithm_config_edited_record": trending_algorithm_config_edited_record
        },
    }
    return res


async def get_user_notification_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.UserNotificationPreferences)

    user_notification_preferences_all = query.all()
    user_notification_preferences_all = (
        [new_data.to_dict() for new_data in user_notification_preferences_all]
        if user_notification_preferences_all
        else user_notification_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_notification_preferences_all": user_notification_preferences_all
        },
    }
    return res


async def get_articles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Articles)
    query = query.filter(and_(models.Articles.id == id))

    articles_one = query.first()

    articles_one = (
        (
            articles_one.to_dict()
            if hasattr(articles_one, "to_dict")
            else vars(articles_one)
        )
        if articles_one
        else articles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"articles_one": articles_one},
    }
    return res


async def get_shares_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Shares)
    query = query.filter(and_(models.Shares.id == id))

    shares_one = query.first()

    shares_one = (
        (shares_one.to_dict() if hasattr(shares_one, "to_dict") else vars(shares_one))
        if shares_one
        else shares_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shares_one": shares_one},
    }
    return res


async def get_user_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserNotificationPreferences)
    query = query.filter(and_(models.UserNotificationPreferences.id == id))

    user_notification_preferences_one = query.first()

    user_notification_preferences_one = (
        (
            user_notification_preferences_one.to_dict()
            if hasattr(user_notification_preferences_one, "to_dict")
            else vars(user_notification_preferences_one)
        )
        if user_notification_preferences_one
        else user_notification_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_notification_preferences_one": user_notification_preferences_one
        },
    }
    return res


async def get_engagements(
    request: Request,
    db: Session,
):

    query = db.query(models.Engagements)

    engagements_all = query.all()
    engagements_all = (
        [new_data.to_dict() for new_data in engagements_all]
        if engagements_all
        else engagements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"engagements_all": engagements_all},
    }
    return res


async def get_engagements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Engagements)
    query = query.filter(and_(models.Engagements.id == id))

    engagements_one = query.first()

    engagements_one = (
        (
            engagements_one.to_dict()
            if hasattr(engagements_one, "to_dict")
            else vars(engagements_one)
        )
        if engagements_one
        else engagements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"engagements_one": engagements_one},
    }
    return res


async def post_engagements(
    request: Request,
    db: Session,
    raw_data: schemas.PostEngagements,
):
    user_id: Union[int, float] = raw_data.user_id
    article_id: Union[int, float] = raw_data.article_id
    type: str = raw_data.type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "user_id": user_id,
        "article_id": article_id,
        "created_at_dt": created_at_dt,
    }
    new_engagements = models.Engagements(**record_to_be_added)
    db.add(new_engagements)
    db.commit()
    db.refresh(new_engagements)
    engagements_inserted_record = new_engagements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"engagements_inserted_record": engagements_inserted_record},
    }
    return res


async def put_engagements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEngagementsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    article_id: Union[int, float] = raw_data.article_id
    type: str = raw_data.type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Engagements)
    query = query.filter(and_(models.Engagements.id == id))
    engagements_edited_record = query.first()

    if engagements_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "user_id": user_id,
            "article_id": article_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(engagements_edited_record, key, value)

        db.commit()

        db.refresh(engagements_edited_record)

        engagements_edited_record = (
            engagements_edited_record.to_dict()
            if hasattr(engagements_edited_record, "to_dict")
            else vars(engagements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"engagements_edited_record": engagements_edited_record},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_flagged_articles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FlaggedArticles)
    query = query.filter(and_(models.FlaggedArticles.id == id))

    flagged_articles_one = query.first()

    flagged_articles_one = (
        (
            flagged_articles_one.to_dict()
            if hasattr(flagged_articles_one, "to_dict")
            else vars(flagged_articles_one)
        )
        if flagged_articles_one
        else flagged_articles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flagged_articles_one": flagged_articles_one},
    }
    return res


async def post_articles(
    request: Request,
    db: Session,
    raw_data: schemas.PostArticles,
):
    title: str = raw_data.title
    description: str = raw_data.description
    source_id: Union[int, float] = raw_data.source_id
    source_name: str = raw_data.source_name
    source_logo_url: str = raw_data.source_logo_url
    original_url: str = raw_data.original_url
    image_url: str = raw_data.image_url
    category: str = raw_data.category
    trending_score: float = raw_data.trending_score
    like_count: Union[int, float] = raw_data.like_count
    dislike_count: Union[int, float] = raw_data.dislike_count
    favorite_count: Union[int, float] = raw_data.favorite_count
    share_count: Union[int, float] = raw_data.share_count
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    fetched_at_dt: str = convert_to_datetime(raw_data.fetched_at_dt)

    record_to_be_added = {
        "title": title,
        "category": category,
        "image_url": image_url,
        "source_id": source_id,
        "like_count": like_count,
        "description": description,
        "share_count": share_count,
        "source_name": source_name,
        "original_url": original_url,
        "dislike_count": dislike_count,
        "fetched_at_dt": fetched_at_dt,
        "favorite_count": favorite_count,
        "trending_score": trending_score,
        "published_at_dt": published_at_dt,
        "source_logo_url": source_logo_url,
    }
    new_articles = models.Articles(**record_to_be_added)
    db.add(new_articles)
    db.commit()
    db.refresh(new_articles)
    articles_inserted_record = new_articles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"articles_inserted_record": articles_inserted_record},
    }
    return res


async def get_news_sources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NewsSources)
    query = query.filter(and_(models.NewsSources.id == id))

    news_sources_one = query.first()

    news_sources_one = (
        (
            news_sources_one.to_dict()
            if hasattr(news_sources_one, "to_dict")
            else vars(news_sources_one)
        )
        if news_sources_one
        else news_sources_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"news_sources_one": news_sources_one},
    }
    return res


async def post_news_sources(
    request: Request,
    db: Session,
    raw_data: schemas.PostNewsSources,
):
    name: str = raw_data.name
    logo_url: str = raw_data.logo_url
    feed_url: str = raw_data.feed_url
    country: str = raw_data.country
    authority_weight: float = raw_data.authority_weight
    is_active: Union[int, float] = raw_data.is_active
    last_fetched_at_dt: str = convert_to_datetime(raw_data.last_fetched_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "country": country,
        "feed_url": feed_url,
        "logo_url": logo_url,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "authority_weight": authority_weight,
        "last_fetched_at_dt": last_fetched_at_dt,
    }
    new_news_sources = models.NewsSources(**record_to_be_added)
    db.add(new_news_sources)
    db.commit()
    db.refresh(new_news_sources)
    news_sources_inserted_record = new_news_sources.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"news_sources_inserted_record": news_sources_inserted_record},
    }
    return res


async def put_news_sources_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNewsSourcesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    logo_url: str = raw_data.logo_url
    feed_url: str = raw_data.feed_url
    country: str = raw_data.country
    authority_weight: float = raw_data.authority_weight
    is_active: Union[int, float] = raw_data.is_active
    last_fetched_at_dt: str = convert_to_datetime(raw_data.last_fetched_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NewsSources)
    query = query.filter(and_(models.NewsSources.id == id))
    news_sources_edited_record = query.first()

    if news_sources_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "country": country,
            "feed_url": feed_url,
            "logo_url": logo_url,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "authority_weight": authority_weight,
            "last_fetched_at_dt": last_fetched_at_dt,
        }.items():
            setattr(news_sources_edited_record, key, value)

        db.commit()

        db.refresh(news_sources_edited_record)

        news_sources_edited_record = (
            news_sources_edited_record.to_dict()
            if hasattr(news_sources_edited_record, "to_dict")
            else vars(news_sources_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"news_sources_edited_record": news_sources_edited_record},
    }
    return res


async def delete_news_sources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NewsSources)
    query = query.filter(and_(models.NewsSources.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        news_sources_deleted = record_to_delete.to_dict()
    else:
        news_sources_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"news_sources_deleted": news_sources_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_flagged_articles(
    request: Request,
    db: Session,
    raw_data: schemas.PostFlaggedArticles,
):
    article_id: Union[int, float] = raw_data.article_id
    flagged_by_user_id: Union[int, float] = raw_data.flagged_by_user_id
    reason: str = raw_data.reason
    status: str = raw_data.status
    reviewed_by_admin_id: Union[int, float] = raw_data.reviewed_by_admin_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)

    record_to_be_added = {
        "reason": reason,
        "status": status,
        "article_id": article_id,
        "created_at_dt": created_at_dt,
        "reviewed_at_dt": reviewed_at_dt,
        "flagged_by_user_id": flagged_by_user_id,
        "reviewed_by_admin_id": reviewed_by_admin_id,
    }
    new_flagged_articles = models.FlaggedArticles(**record_to_be_added)
    db.add(new_flagged_articles)
    db.commit()
    db.refresh(new_flagged_articles)
    flagged_articles_inserted_record = new_flagged_articles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flagged_articles_inserted_record": flagged_articles_inserted_record},
    }
    return res


async def put_flagged_articles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFlaggedArticlesId,
):
    id: str = raw_data.id
    article_id: Union[int, float] = raw_data.article_id
    flagged_by_user_id: Union[int, float] = raw_data.flagged_by_user_id
    reason: str = raw_data.reason
    status: str = raw_data.status
    reviewed_by_admin_id: Union[int, float] = raw_data.reviewed_by_admin_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)

    query = db.query(models.FlaggedArticles)
    query = query.filter(and_(models.FlaggedArticles.id == id))
    flagged_articles_edited_record = query.first()

    if flagged_articles_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "status": status,
            "article_id": article_id,
            "created_at_dt": created_at_dt,
            "reviewed_at_dt": reviewed_at_dt,
            "flagged_by_user_id": flagged_by_user_id,
            "reviewed_by_admin_id": reviewed_by_admin_id,
        }.items():
            setattr(flagged_articles_edited_record, key, value)

        db.commit()

        db.refresh(flagged_articles_edited_record)

        flagged_articles_edited_record = (
            flagged_articles_edited_record.to_dict()
            if hasattr(flagged_articles_edited_record, "to_dict")
            else vars(flagged_articles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flagged_articles_edited_record": flagged_articles_edited_record},
    }
    return res


async def delete_flagged_articles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FlaggedArticles)
    query = query.filter(and_(models.FlaggedArticles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        flagged_articles_deleted = record_to_delete.to_dict()
    else:
        flagged_articles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flagged_articles_deleted": flagged_articles_deleted},
    }
    return res


async def post_shares(
    request: Request,
    db: Session,
    raw_data: schemas.PostShares,
):
    article_id: Union[int, float] = raw_data.article_id
    user_id: Union[int, float] = raw_data.user_id
    platform: str = raw_data.platform
    shared_at_dt: str = convert_to_datetime(raw_data.shared_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "platform": platform,
        "article_id": article_id,
        "shared_at_dt": shared_at_dt,
    }
    new_shares = models.Shares(**record_to_be_added)
    db.add(new_shares)
    db.commit()
    db.refresh(new_shares)
    shares_inserted_record = new_shares.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shares_inserted_record": shares_inserted_record},
    }
    return res


async def put_shares_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSharesId,
):
    id: str = raw_data.id
    article_id: Union[int, float] = raw_data.article_id
    user_id: Union[int, float] = raw_data.user_id
    platform: str = raw_data.platform
    shared_at_dt: str = convert_to_datetime(raw_data.shared_at_dt)

    query = db.query(models.Shares)
    query = query.filter(and_(models.Shares.id == id))
    shares_edited_record = query.first()

    if shares_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "platform": platform,
            "article_id": article_id,
            "shared_at_dt": shared_at_dt,
        }.items():
            setattr(shares_edited_record, key, value)

        db.commit()

        db.refresh(shares_edited_record)

        shares_edited_record = (
            shares_edited_record.to_dict()
            if hasattr(shares_edited_record, "to_dict")
            else vars(shares_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shares_edited_record": shares_edited_record},
    }
    return res


async def delete_shares_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Shares)
    query = query.filter(and_(models.Shares.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shares_deleted = record_to_delete.to_dict()
    else:
        shares_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shares_deleted": shares_deleted},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    role: str = raw_data.role
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    role: str = raw_data.role
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "username": username,
            "avatar_url": avatar_url,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def post_user_notification_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserNotificationPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    breaking_news_alerts: Union[int, float] = raw_data.breaking_news_alerts
    topic_alerts: Union[int, float] = raw_data.topic_alerts
    alert_topics: str = raw_data.alert_topics
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "alert_topics": alert_topics,
        "topic_alerts": topic_alerts,
        "updated_at_dt": updated_at_dt,
        "breaking_news_alerts": breaking_news_alerts,
    }
    new_user_notification_preferences = models.UserNotificationPreferences(
        **record_to_be_added
    )
    db.add(new_user_notification_preferences)
    db.commit()
    db.refresh(new_user_notification_preferences)
    user_notification_preferences_inserted_record = (
        new_user_notification_preferences.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_notification_preferences_inserted_record": user_notification_preferences_inserted_record
        },
    }
    return res


async def put_user_notification_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserNotificationPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    breaking_news_alerts: Union[int, float] = raw_data.breaking_news_alerts
    topic_alerts: Union[int, float] = raw_data.topic_alerts
    alert_topics: str = raw_data.alert_topics
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserNotificationPreferences)
    query = query.filter(and_(models.UserNotificationPreferences.id == id))
    user_notification_preferences_edited_record = query.first()

    if user_notification_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "alert_topics": alert_topics,
            "topic_alerts": topic_alerts,
            "updated_at_dt": updated_at_dt,
            "breaking_news_alerts": breaking_news_alerts,
        }.items():
            setattr(user_notification_preferences_edited_record, key, value)

        db.commit()

        db.refresh(user_notification_preferences_edited_record)

        user_notification_preferences_edited_record = (
            user_notification_preferences_edited_record.to_dict()
            if hasattr(user_notification_preferences_edited_record, "to_dict")
            else vars(user_notification_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_notification_preferences_edited_record": user_notification_preferences_edited_record
        },
    }
    return res


async def delete_user_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserNotificationPreferences)
    query = query.filter(and_(models.UserNotificationPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_notification_preferences_deleted = record_to_delete.to_dict()
    else:
        user_notification_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_notification_preferences_deleted": user_notification_preferences_deleted
        },
    }
    return res


async def put_articles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutArticlesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    source_id: Union[int, float] = raw_data.source_id
    source_name: str = raw_data.source_name
    source_logo_url: str = raw_data.source_logo_url
    original_url: str = raw_data.original_url
    image_url: str = raw_data.image_url
    category: str = raw_data.category
    trending_score: float = raw_data.trending_score
    like_count: Union[int, float] = raw_data.like_count
    dislike_count: Union[int, float] = raw_data.dislike_count
    favorite_count: Union[int, float] = raw_data.favorite_count
    share_count: Union[int, float] = raw_data.share_count
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    fetched_at_dt: str = convert_to_datetime(raw_data.fetched_at_dt)

    query = db.query(models.Articles)
    query = query.filter(and_(models.Articles.id == id))
    articles_edited_record = query.first()

    if articles_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "category": category,
            "image_url": image_url,
            "source_id": source_id,
            "like_count": like_count,
            "description": description,
            "share_count": share_count,
            "source_name": source_name,
            "original_url": original_url,
            "dislike_count": dislike_count,
            "fetched_at_dt": fetched_at_dt,
            "favorite_count": favorite_count,
            "trending_score": trending_score,
            "published_at_dt": published_at_dt,
            "source_logo_url": source_logo_url,
        }.items():
            setattr(articles_edited_record, key, value)

        db.commit()

        db.refresh(articles_edited_record)

        articles_edited_record = (
            articles_edited_record.to_dict()
            if hasattr(articles_edited_record, "to_dict")
            else vars(articles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"articles_edited_record": articles_edited_record},
    }
    return res


async def delete_articles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Articles)
    query = query.filter(and_(models.Articles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        articles_deleted = record_to_delete.to_dict()
    else:
        articles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"articles_deleted": articles_deleted},
    }
    return res


async def delete_trending_algorithm_config_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TrendingAlgorithmConfig)
    query = query.filter(and_(models.TrendingAlgorithmConfig.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        trending_algorithm_config_deleted = record_to_delete.to_dict()
    else:
        trending_algorithm_config_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "trending_algorithm_config_deleted": trending_algorithm_config_deleted
        },
    }
    return res


async def delete_article_read_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ArticleReadHistory)
    query = query.filter(and_(models.ArticleReadHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        article_read_history_deleted = record_to_delete.to_dict()
    else:
        article_read_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"article_read_history_deleted": article_read_history_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """rrstGTkeSPh2emAnL7fb_k_CSIEw69E0lQfVbBo9CJU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_engagements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Engagements)
    query = query.filter(and_(models.Engagements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        engagements_deleted = record_to_delete.to_dict()
    else:
        engagements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"engagements_deleted": engagements_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """rrstGTkeSPh2emAnL7fb_k_CSIEw69E0lQfVbBo9CJU=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
