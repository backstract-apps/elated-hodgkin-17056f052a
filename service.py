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


async def get_newsletter_subscriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.NewsletterSubscriptions)

    newsletter_subscriptions_all = query.all()
    newsletter_subscriptions_all = (
        [new_data.to_dict() for new_data in newsletter_subscriptions_all]
        if newsletter_subscriptions_all
        else newsletter_subscriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"newsletter_subscriptions_all": newsletter_subscriptions_all},
    }
    return res


async def get_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def get_post_species(
    request: Request,
    db: Session,
):

    query = db.query(models.PostSpecies)

    post_species_all = query.all()
    post_species_all = (
        [new_data.to_dict() for new_data in post_species_all]
        if post_species_all
        else post_species_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_species_all": post_species_all},
    }
    return res


async def get_gallery_photos(
    request: Request,
    db: Session,
):

    query = db.query(models.GalleryPhotos)

    gallery_photos_all = query.all()
    gallery_photos_all = (
        [new_data.to_dict() for new_data in gallery_photos_all]
        if gallery_photos_all
        else gallery_photos_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_photos_all": gallery_photos_all},
    }
    return res


async def get_species(
    request: Request,
    db: Session,
):

    query = db.query(models.Species)

    species_all = query.all()
    species_all = (
        [new_data.to_dict() for new_data in species_all] if species_all else species_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"species_all": species_all},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJndW5hdGhpbGFrZTQxMEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJmNDM3Yzk2MTFkYjE0Njg0ODA0NjVhMGI1ODQ1YzgxMiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJHdW5hdGhpbGFrZSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MjQ1NzI3NywgImV4cGlyeV90aW1lIjogMTc4MjQ1NzI3N33-1CRutMPQkLHQz9qMoQbSThKH6eUUqy2mN_8FovLIEjvOyWEwh7ox_vjHw6_S2dnPeZOplFCcbN7eUD4Ym7cA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_60a83200de394a1e853c074762fa7433",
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


async def get_posts(
    request: Request,
    db: Session,
):

    query = db.query(models.Posts)

    posts_all = query.all()
    posts_all = (
        [new_data.to_dict() for new_data in posts_all] if posts_all else posts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_all": posts_all},
    }
    return res


async def get_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    posts_one = query.first()

    posts_one = (
        (posts_one.to_dict() if hasattr(posts_one, "to_dict") else vars(posts_one))
        if posts_one
        else posts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_one": posts_one},
    }
    return res


async def post_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostPosts,
):
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    title: str = raw_data.title
    slug: str = raw_data.slug
    content: str = raw_data.content
    excerpt: str = raw_data.excerpt
    featured_image_url: str = raw_data.featured_image_url
    author_name: str = raw_data.author_name
    status: str = raw_data.status
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "slug": slug,
        "title": title,
        "status": status,
        "content": content,
        "excerpt": excerpt,
        "user_id": user_id,
        "author_name": author_name,
        "category_id": category_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "published_at_dt": published_at_dt,
        "featured_image_url": featured_image_url,
    }
    new_posts = models.Posts(**record_to_be_added)
    db.add(new_posts)
    db.commit()
    db.refresh(new_posts)
    posts_inserted_record = new_posts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_inserted_record": posts_inserted_record},
    }
    return res


async def get_post_species_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostSpecies)
    query = query.filter(and_(models.PostSpecies.id == id))

    post_species_one = query.first()

    post_species_one = (
        (
            post_species_one.to_dict()
            if hasattr(post_species_one, "to_dict")
            else vars(post_species_one)
        )
        if post_species_one
        else post_species_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_species_one": post_species_one},
    }
    return res


async def post_post_species(
    request: Request,
    db: Session,
    raw_data: schemas.PostPostSpecies,
):
    post_id: Union[int, float] = raw_data.post_id
    species_id: Union[int, float] = raw_data.species_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "species_id": species_id,
        "created_at_dt": created_at_dt,
    }
    new_post_species = models.PostSpecies(**record_to_be_added)
    db.add(new_post_species)
    db.commit()
    db.refresh(new_post_species)
    post_species_inserted_record = new_post_species.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_species_inserted_record": post_species_inserted_record},
    }
    return res


async def put_post_species_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostSpeciesId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    species_id: Union[int, float] = raw_data.species_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PostSpecies)
    query = query.filter(and_(models.PostSpecies.id == id))
    post_species_edited_record = query.first()

    if post_species_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "species_id": species_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(post_species_edited_record, key, value)

        db.commit()

        db.refresh(post_species_edited_record)

        post_species_edited_record = (
            post_species_edited_record.to_dict()
            if hasattr(post_species_edited_record, "to_dict")
            else vars(post_species_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_species_edited_record": post_species_edited_record},
    }
    return res


async def delete_post_species_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostSpecies)
    query = query.filter(and_(models.PostSpecies.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        post_species_deleted = record_to_delete.to_dict()
    else:
        post_species_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_species_deleted": post_species_deleted},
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

    secret_key = """Uy5MijIPlsfJ179aqQT0Hzc24GT-vU9Dtu8IwX73VZM="""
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


async def get_newsletter_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NewsletterSubscriptions)
    query = query.filter(and_(models.NewsletterSubscriptions.id == id))

    newsletter_subscriptions_one = query.first()

    newsletter_subscriptions_one = (
        (
            newsletter_subscriptions_one.to_dict()
            if hasattr(newsletter_subscriptions_one, "to_dict")
            else vars(newsletter_subscriptions_one)
        )
        if newsletter_subscriptions_one
        else newsletter_subscriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"newsletter_subscriptions_one": newsletter_subscriptions_one},
    }
    return res


async def post_newsletter_subscriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostNewsletterSubscriptions,
):
    email: str = raw_data.email
    status: str = raw_data.status
    subscribed_at_dt: str = convert_to_datetime(raw_data.subscribed_at_dt)
    confirmed_at_dt: str = convert_to_datetime(raw_data.confirmed_at_dt)

    record_to_be_added = {
        "email": email,
        "status": status,
        "confirmed_at_dt": confirmed_at_dt,
        "subscribed_at_dt": subscribed_at_dt,
    }
    new_newsletter_subscriptions = models.NewsletterSubscriptions(**record_to_be_added)
    db.add(new_newsletter_subscriptions)
    db.commit()
    db.refresh(new_newsletter_subscriptions)
    newsletter_subscriptions_inserted_record = new_newsletter_subscriptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "newsletter_subscriptions_inserted_record": newsletter_subscriptions_inserted_record
        },
    }
    return res


async def put_newsletter_subscriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNewsletterSubscriptionsId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    status: str = raw_data.status
    subscribed_at_dt: str = convert_to_datetime(raw_data.subscribed_at_dt)
    confirmed_at_dt: str = convert_to_datetime(raw_data.confirmed_at_dt)

    query = db.query(models.NewsletterSubscriptions)
    query = query.filter(and_(models.NewsletterSubscriptions.id == id))
    newsletter_subscriptions_edited_record = query.first()

    if newsletter_subscriptions_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "status": status,
            "confirmed_at_dt": confirmed_at_dt,
            "subscribed_at_dt": subscribed_at_dt,
        }.items():
            setattr(newsletter_subscriptions_edited_record, key, value)

        db.commit()

        db.refresh(newsletter_subscriptions_edited_record)

        newsletter_subscriptions_edited_record = (
            newsletter_subscriptions_edited_record.to_dict()
            if hasattr(newsletter_subscriptions_edited_record, "to_dict")
            else vars(newsletter_subscriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "newsletter_subscriptions_edited_record": newsletter_subscriptions_edited_record
        },
    }
    return res


async def delete_newsletter_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NewsletterSubscriptions)
    query = query.filter(and_(models.NewsletterSubscriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        newsletter_subscriptions_deleted = record_to_delete.to_dict()
    else:
        newsletter_subscriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"newsletter_subscriptions_deleted": newsletter_subscriptions_deleted},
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

    secret_key = """Uy5MijIPlsfJ179aqQT0Hzc24GT-vU9Dtu8IwX73VZM="""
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


async def get_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "slug": slug,
        "icon_url": icon_url,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "icon_url": icon_url,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def delete_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res


async def get_gallery_photos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GalleryPhotos)
    query = query.filter(and_(models.GalleryPhotos.id == id))

    gallery_photos_one = query.first()

    gallery_photos_one = (
        (
            gallery_photos_one.to_dict()
            if hasattr(gallery_photos_one, "to_dict")
            else vars(gallery_photos_one)
        )
        if gallery_photos_one
        else gallery_photos_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_photos_one": gallery_photos_one},
    }
    return res


async def post_gallery_photos(
    request: Request,
    db: Session,
    raw_data: schemas.PostGalleryPhotos,
):
    species_id: Union[int, float] = raw_data.species_id
    image_url: str = raw_data.image_url
    caption: str = raw_data.caption
    photographer_credit: str = raw_data.photographer_credit
    region: str = raw_data.region
    season: str = raw_data.season
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)

    record_to_be_added = {
        "region": region,
        "season": season,
        "caption": caption,
        "image_url": image_url,
        "species_id": species_id,
        "uploaded_at_dt": uploaded_at_dt,
        "photographer_credit": photographer_credit,
    }
    new_gallery_photos = models.GalleryPhotos(**record_to_be_added)
    db.add(new_gallery_photos)
    db.commit()
    db.refresh(new_gallery_photos)
    gallery_photos_inserted_record = new_gallery_photos.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_photos_inserted_record": gallery_photos_inserted_record},
    }
    return res


async def put_gallery_photos_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGalleryPhotosId,
):
    id: str = raw_data.id
    species_id: Union[int, float] = raw_data.species_id
    image_url: str = raw_data.image_url
    caption: str = raw_data.caption
    photographer_credit: str = raw_data.photographer_credit
    region: str = raw_data.region
    season: str = raw_data.season
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)

    query = db.query(models.GalleryPhotos)
    query = query.filter(and_(models.GalleryPhotos.id == id))
    gallery_photos_edited_record = query.first()

    if gallery_photos_edited_record:
        for key, value in {
            "id": id,
            "region": region,
            "season": season,
            "caption": caption,
            "image_url": image_url,
            "species_id": species_id,
            "uploaded_at_dt": uploaded_at_dt,
            "photographer_credit": photographer_credit,
        }.items():
            setattr(gallery_photos_edited_record, key, value)

        db.commit()

        db.refresh(gallery_photos_edited_record)

        gallery_photos_edited_record = (
            gallery_photos_edited_record.to_dict()
            if hasattr(gallery_photos_edited_record, "to_dict")
            else vars(gallery_photos_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_photos_edited_record": gallery_photos_edited_record},
    }
    return res


async def delete_gallery_photos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GalleryPhotos)
    query = query.filter(and_(models.GalleryPhotos.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        gallery_photos_deleted = record_to_delete.to_dict()
    else:
        gallery_photos_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_photos_deleted": gallery_photos_deleted},
    }
    return res


async def get_species_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Species)
    query = query.filter(and_(models.Species.id == id))

    species_one = query.first()

    species_one = (
        (
            species_one.to_dict()
            if hasattr(species_one, "to_dict")
            else vars(species_one)
        )
        if species_one
        else species_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"species_one": species_one},
    }
    return res


async def post_species(
    request: Request,
    db: Session,
    raw_data: schemas.PostSpecies,
):
    common_name: str = raw_data.common_name
    scientific_name: str = raw_data.scientific_name
    family: str = raw_data.family
    habitat: str = raw_data.habitat
    region: str = raw_data.region
    description: str = raw_data.description
    identification_tips: str = raw_data.identification_tips
    cover_image_url: str = raw_data.cover_image_url
    conservation_status: str = raw_data.conservation_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "family": family,
        "region": region,
        "habitat": habitat,
        "common_name": common_name,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "cover_image_url": cover_image_url,
        "scientific_name": scientific_name,
        "conservation_status": conservation_status,
        "identification_tips": identification_tips,
    }
    new_species = models.Species(**record_to_be_added)
    db.add(new_species)
    db.commit()
    db.refresh(new_species)
    species_inserted_record = new_species.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"species_inserted_record": species_inserted_record},
    }
    return res


async def put_species_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSpeciesId,
):
    id: str = raw_data.id
    common_name: str = raw_data.common_name
    scientific_name: str = raw_data.scientific_name
    family: str = raw_data.family
    habitat: str = raw_data.habitat
    region: str = raw_data.region
    description: str = raw_data.description
    identification_tips: str = raw_data.identification_tips
    cover_image_url: str = raw_data.cover_image_url
    conservation_status: str = raw_data.conservation_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Species)
    query = query.filter(and_(models.Species.id == id))
    species_edited_record = query.first()

    if species_edited_record:
        for key, value in {
            "id": id,
            "family": family,
            "region": region,
            "habitat": habitat,
            "common_name": common_name,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "cover_image_url": cover_image_url,
            "scientific_name": scientific_name,
            "conservation_status": conservation_status,
            "identification_tips": identification_tips,
        }.items():
            setattr(species_edited_record, key, value)

        db.commit()

        db.refresh(species_edited_record)

        species_edited_record = (
            species_edited_record.to_dict()
            if hasattr(species_edited_record, "to_dict")
            else vars(species_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"species_edited_record": species_edited_record},
    }
    return res


async def delete_species_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Species)
    query = query.filter(and_(models.Species.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        species_deleted = record_to_delete.to_dict()
    else:
        species_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"species_deleted": species_deleted},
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


async def put_posts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    title: str = raw_data.title
    slug: str = raw_data.slug
    content: str = raw_data.content
    excerpt: str = raw_data.excerpt
    featured_image_url: str = raw_data.featured_image_url
    author_name: str = raw_data.author_name
    status: str = raw_data.status
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))
    posts_edited_record = query.first()

    if posts_edited_record:
        for key, value in {
            "id": id,
            "slug": slug,
            "title": title,
            "status": status,
            "content": content,
            "excerpt": excerpt,
            "user_id": user_id,
            "author_name": author_name,
            "category_id": category_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "published_at_dt": published_at_dt,
            "featured_image_url": featured_image_url,
        }.items():
            setattr(posts_edited_record, key, value)

        db.commit()

        db.refresh(posts_edited_record)

        posts_edited_record = (
            posts_edited_record.to_dict()
            if hasattr(posts_edited_record, "to_dict")
            else vars(posts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_edited_record": posts_edited_record},
    }
    return res


async def delete_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        posts_deleted = record_to_delete.to_dict()
    else:
        posts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_deleted": posts_deleted},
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
            """Uy5MijIPlsfJ179aqQT0Hzc24GT-vU9Dtu8IwX73VZM=""",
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
