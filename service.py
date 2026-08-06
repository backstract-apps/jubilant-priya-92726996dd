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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_service_bookings(
    request: Request,
    db: Session,
):

    query = db.query(models.ServiceBookings)

    service_bookings_all = query.all()
    service_bookings_all = (
        [new_data.to_dict() for new_data in service_bookings_all]
        if service_bookings_all
        else service_bookings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bookings_all": service_bookings_all},
    }
    return res


async def get_laborer_portfolio_images(
    request: Request,
    db: Session,
):

    query = db.query(models.LaborerPortfolioImages)

    laborer_portfolio_images_all = query.all()
    laborer_portfolio_images_all = (
        [new_data.to_dict() for new_data in laborer_portfolio_images_all]
        if laborer_portfolio_images_all
        else laborer_portfolio_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"laborer_portfolio_images_all": laborer_portfolio_images_all},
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


async def get_laborer_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.LaborerProfiles)

    laborer_profiles_all = query.all()
    laborer_profiles_all = (
        [new_data.to_dict() for new_data in laborer_profiles_all]
        if laborer_profiles_all
        else laborer_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"laborer_profiles_all": laborer_profiles_all},
    }
    return res


async def get_service_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.ServiceReviews)

    service_reviews_all = query.all()
    service_reviews_all = (
        [new_data.to_dict() for new_data in service_reviews_all]
        if service_reviews_all
        else service_reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_reviews_all": service_reviews_all},
    }
    return res


async def get_service_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceReviews)
    query = query.filter(and_(models.ServiceReviews.id == id))

    service_reviews_one = query.first()

    service_reviews_one = (
        (
            service_reviews_one.to_dict()
            if hasattr(service_reviews_one, "to_dict")
            else vars(service_reviews_one)
        )
        if service_reviews_one
        else service_reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_reviews_one": service_reviews_one},
    }
    return res


async def post_service_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostServiceReviews,
):
    booking_id: Union[int, float] = raw_data.booking_id
    rating_score: Union[int, float] = raw_data.rating_score
    review_text: str = raw_data.review_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "booking_id": booking_id,
        "review_text": review_text,
        "rating_score": rating_score,
        "created_at_dt": created_at_dt,
    }
    new_service_reviews = models.ServiceReviews(**record_to_be_added)
    db.add(new_service_reviews)
    db.commit()
    db.refresh(new_service_reviews)
    service_reviews_inserted_record = new_service_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_reviews_inserted_record": service_reviews_inserted_record},
    }
    return res


async def put_service_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServiceReviewsId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    rating_score: Union[int, float] = raw_data.rating_score
    review_text: str = raw_data.review_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ServiceReviews)
    query = query.filter(and_(models.ServiceReviews.id == id))
    service_reviews_edited_record = query.first()

    if service_reviews_edited_record:
        for key, value in {
            "id": id,
            "booking_id": booking_id,
            "review_text": review_text,
            "rating_score": rating_score,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(service_reviews_edited_record, key, value)

        db.commit()

        db.refresh(service_reviews_edited_record)

        service_reviews_edited_record = (
            service_reviews_edited_record.to_dict()
            if hasattr(service_reviews_edited_record, "to_dict")
            else vars(service_reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_reviews_edited_record": service_reviews_edited_record},
    }
    return res


async def delete_service_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceReviews)
    query = query.filter(and_(models.ServiceReviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        service_reviews_deleted = record_to_delete.to_dict()
    else:
        service_reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_reviews_deleted": service_reviews_deleted},
    }
    return res


async def get_laborer_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LaborerProfiles)
    query = query.filter(and_(models.LaborerProfiles.id == id))

    laborer_profiles_one = query.first()

    laborer_profiles_one = (
        (
            laborer_profiles_one.to_dict()
            if hasattr(laborer_profiles_one, "to_dict")
            else vars(laborer_profiles_one)
        )
        if laborer_profiles_one
        else laborer_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"laborer_profiles_one": laborer_profiles_one},
    }
    return res


async def post_laborer_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostLaborerProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    profession: str = raw_data.profession
    experience_years: Union[int, float] = raw_data.experience_years
    hourly_rate: Union[int, float] = raw_data.hourly_rate
    city: str = raw_data.city
    rating_avg: float = raw_data.rating_avg
    jobs_completed: Union[int, float] = raw_data.jobs_completed
    bio: str = raw_data.bio
    languages: str = raw_data.languages
    is_available: Union[int, float] = raw_data.is_available
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "city": city,
        "user_id": user_id,
        "languages": languages,
        "profession": profession,
        "rating_avg": rating_avg,
        "hourly_rate": hourly_rate,
        "is_available": is_available,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "jobs_completed": jobs_completed,
        "experience_years": experience_years,
    }
    new_laborer_profiles = models.LaborerProfiles(**record_to_be_added)
    db.add(new_laborer_profiles)
    db.commit()
    db.refresh(new_laborer_profiles)
    laborer_profiles_inserted_record = new_laborer_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"laborer_profiles_inserted_record": laborer_profiles_inserted_record},
    }
    return res


async def put_laborer_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLaborerProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    profession: str = raw_data.profession
    experience_years: Union[int, float] = raw_data.experience_years
    hourly_rate: Union[int, float] = raw_data.hourly_rate
    city: str = raw_data.city
    rating_avg: float = raw_data.rating_avg
    jobs_completed: Union[int, float] = raw_data.jobs_completed
    bio: str = raw_data.bio
    languages: str = raw_data.languages
    is_available: Union[int, float] = raw_data.is_available
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.LaborerProfiles)
    query = query.filter(and_(models.LaborerProfiles.id == id))
    laborer_profiles_edited_record = query.first()

    if laborer_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "city": city,
            "user_id": user_id,
            "languages": languages,
            "profession": profession,
            "rating_avg": rating_avg,
            "hourly_rate": hourly_rate,
            "is_available": is_available,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "jobs_completed": jobs_completed,
            "experience_years": experience_years,
        }.items():
            setattr(laborer_profiles_edited_record, key, value)

        db.commit()

        db.refresh(laborer_profiles_edited_record)

        laborer_profiles_edited_record = (
            laborer_profiles_edited_record.to_dict()
            if hasattr(laborer_profiles_edited_record, "to_dict")
            else vars(laborer_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"laborer_profiles_edited_record": laborer_profiles_edited_record},
    }
    return res


async def delete_laborer_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LaborerProfiles)
    query = query.filter(and_(models.LaborerProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        laborer_profiles_deleted = record_to_delete.to_dict()
    else:
        laborer_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"laborer_profiles_deleted": laborer_profiles_deleted},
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

    secret_key = """bkuLY9ajEU359BKdj6wo-KtMGEvhQI_vetn-im5BKbU="""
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


async def get_laborer_portfolio_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LaborerPortfolioImages)
    query = query.filter(and_(models.LaborerPortfolioImages.id == id))

    laborer_portfolio_images_one = query.first()

    laborer_portfolio_images_one = (
        (
            laborer_portfolio_images_one.to_dict()
            if hasattr(laborer_portfolio_images_one, "to_dict")
            else vars(laborer_portfolio_images_one)
        )
        if laborer_portfolio_images_one
        else laborer_portfolio_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"laborer_portfolio_images_one": laborer_portfolio_images_one},
    }
    return res


async def post_laborer_portfolio_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostLaborerPortfolioImages,
):
    laborer_id: Union[int, float] = raw_data.laborer_id
    image_url: str = raw_data.image_url
    caption: str = raw_data.caption
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "caption": caption,
        "image_url": image_url,
        "laborer_id": laborer_id,
        "created_at_dt": created_at_dt,
    }
    new_laborer_portfolio_images = models.LaborerPortfolioImages(**record_to_be_added)
    db.add(new_laborer_portfolio_images)
    db.commit()
    db.refresh(new_laborer_portfolio_images)
    laborer_portfolio_images_inserted_record = new_laborer_portfolio_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "laborer_portfolio_images_inserted_record": laborer_portfolio_images_inserted_record
        },
    }
    return res


async def put_laborer_portfolio_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLaborerPortfolioImagesId,
):
    id: str = raw_data.id
    laborer_id: Union[int, float] = raw_data.laborer_id
    image_url: str = raw_data.image_url
    caption: str = raw_data.caption
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LaborerPortfolioImages)
    query = query.filter(and_(models.LaborerPortfolioImages.id == id))
    laborer_portfolio_images_edited_record = query.first()

    if laborer_portfolio_images_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "image_url": image_url,
            "laborer_id": laborer_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(laborer_portfolio_images_edited_record, key, value)

        db.commit()

        db.refresh(laborer_portfolio_images_edited_record)

        laborer_portfolio_images_edited_record = (
            laborer_portfolio_images_edited_record.to_dict()
            if hasattr(laborer_portfolio_images_edited_record, "to_dict")
            else vars(laborer_portfolio_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "laborer_portfolio_images_edited_record": laborer_portfolio_images_edited_record
        },
    }
    return res


async def delete_laborer_portfolio_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LaborerPortfolioImages)
    query = query.filter(and_(models.LaborerPortfolioImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        laborer_portfolio_images_deleted = record_to_delete.to_dict()
    else:
        laborer_portfolio_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"laborer_portfolio_images_deleted": laborer_portfolio_images_deleted},
    }
    return res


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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzYWJvb3JraGFuMjIyNUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI5ODEzMTJhNjYxNDk0ZTA0OTEwYTU5NWEwNjY0M2ZlNiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJJbnN0YWdyYW1GdWNrIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg2NjU2OTAwLCAiZXhwaXJ5X3RpbWUiOiAxNzg2NjU2OTAwfXFh-srpB_Xk8_i3L4iithggK_fACBd8oirNgTUMEFfymqpUu-PZiUDR8laco_3QljdNufOlaz4TgIRnIH_nNQk",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_e81e8e2968f940b8b8aa727c9b2512be",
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


async def get_service_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceBookings)
    query = query.filter(and_(models.ServiceBookings.id == id))

    service_bookings_one = query.first()

    service_bookings_one = (
        (
            service_bookings_one.to_dict()
            if hasattr(service_bookings_one, "to_dict")
            else vars(service_bookings_one)
        )
        if service_bookings_one
        else service_bookings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bookings_one": service_bookings_one},
    }
    return res


async def post_service_bookings(
    request: Request,
    db: Session,
    raw_data: schemas.PostServiceBookings,
):
    customer_id: Union[int, float] = raw_data.customer_id
    laborer_id: Union[int, float] = raw_data.laborer_id
    scheduled_start_dt: str = convert_to_datetime(raw_data.scheduled_start_dt)
    work_address: str = raw_data.work_address
    work_description: str = raw_data.work_description
    otp_code: str = raw_data.otp_code
    booking_status: str = raw_data.booking_status
    payment_status: str = raw_data.payment_status
    booking_fee_amount: Union[int, float] = raw_data.booking_fee_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "otp_code": otp_code,
        "laborer_id": laborer_id,
        "customer_id": customer_id,
        "work_address": work_address,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "booking_status": booking_status,
        "payment_status": payment_status,
        "work_description": work_description,
        "booking_fee_amount": booking_fee_amount,
        "scheduled_start_dt": scheduled_start_dt,
    }
    new_service_bookings = models.ServiceBookings(**record_to_be_added)
    db.add(new_service_bookings)
    db.commit()
    db.refresh(new_service_bookings)
    service_bookings_inserted_record = new_service_bookings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bookings_inserted_record": service_bookings_inserted_record},
    }
    return res


async def put_service_bookings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServiceBookingsId,
):
    id: str = raw_data.id
    customer_id: Union[int, float] = raw_data.customer_id
    laborer_id: Union[int, float] = raw_data.laborer_id
    scheduled_start_dt: str = convert_to_datetime(raw_data.scheduled_start_dt)
    work_address: str = raw_data.work_address
    work_description: str = raw_data.work_description
    otp_code: str = raw_data.otp_code
    booking_status: str = raw_data.booking_status
    payment_status: str = raw_data.payment_status
    booking_fee_amount: Union[int, float] = raw_data.booking_fee_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ServiceBookings)
    query = query.filter(and_(models.ServiceBookings.id == id))
    service_bookings_edited_record = query.first()

    if service_bookings_edited_record:
        for key, value in {
            "id": id,
            "otp_code": otp_code,
            "laborer_id": laborer_id,
            "customer_id": customer_id,
            "work_address": work_address,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "booking_status": booking_status,
            "payment_status": payment_status,
            "work_description": work_description,
            "booking_fee_amount": booking_fee_amount,
            "scheduled_start_dt": scheduled_start_dt,
        }.items():
            setattr(service_bookings_edited_record, key, value)

        db.commit()

        db.refresh(service_bookings_edited_record)

        service_bookings_edited_record = (
            service_bookings_edited_record.to_dict()
            if hasattr(service_bookings_edited_record, "to_dict")
            else vars(service_bookings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bookings_edited_record": service_bookings_edited_record},
    }
    return res


async def delete_service_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceBookings)
    query = query.filter(and_(models.ServiceBookings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        service_bookings_deleted = record_to_delete.to_dict()
    else:
        service_bookings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bookings_deleted": service_bookings_deleted},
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

    secret_key = """bkuLY9ajEU359BKdj6wo-KtMGEvhQI_vetn-im5BKbU="""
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
            """bkuLY9ajEU359BKdj6wo-KtMGEvhQI_vetn-im5BKbU=""",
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
