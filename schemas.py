from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Categories(BaseModel):
    name: str
    slug: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCategories(BaseModel):
    name: str
    slug: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GalleryPhotos(BaseModel):
    species_id: Optional[Union[int, float]]=None
    image_url: str
    caption: Optional[str]=None
    photographer_credit: Optional[str]=None
    region: Optional[str]=None
    season: Optional[str]=None
    uploaded_at_dt: Optional[Any]=None


class ReadGalleryPhotos(BaseModel):
    species_id: Optional[Union[int, float]]=None
    image_url: str
    caption: Optional[str]=None
    photographer_credit: Optional[str]=None
    region: Optional[str]=None
    season: Optional[str]=None
    uploaded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NewsletterSubscriptions(BaseModel):
    email: str
    status: Optional[str]=None
    subscribed_at_dt: Optional[Any]=None
    confirmed_at_dt: Optional[Any]=None


class ReadNewsletterSubscriptions(BaseModel):
    email: str
    status: Optional[str]=None
    subscribed_at_dt: Optional[Any]=None
    confirmed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PostSpecies(BaseModel):
    post_id: int
    species_id: int
    created_at_dt: Optional[Any]=None


class ReadPostSpecies(BaseModel):
    post_id: int
    species_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Posts(BaseModel):
    user_id: int
    category_id: Optional[Union[int, float]]=None
    title: str
    slug: str
    content: str
    excerpt: Optional[str]=None
    featured_image_url: Optional[str]=None
    author_name: Optional[str]=None
    status: Optional[str]=None
    published_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPosts(BaseModel):
    user_id: int
    category_id: Optional[Union[int, float]]=None
    title: str
    slug: str
    content: str
    excerpt: Optional[str]=None
    featured_image_url: Optional[str]=None
    author_name: Optional[str]=None
    status: Optional[str]=None
    published_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Species(BaseModel):
    common_name: str
    scientific_name: str
    family: Optional[str]=None
    habitat: Optional[str]=None
    region: Optional[str]=None
    description: Optional[str]=None
    identification_tips: Optional[str]=None
    cover_image_url: Optional[str]=None
    conservation_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSpecies(BaseModel):
    common_name: str
    scientific_name: str
    family: Optional[str]=None
    habitat: Optional[str]=None
    region: Optional[str]=None
    description: Optional[str]=None
    identification_tips: Optional[str]=None
    cover_image_url: Optional[str]=None
    conservation_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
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




class PostPosts(BaseModel):
    user_id: Union[int, float] = Field(...)
    category_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    content: str = Field(..., max_length=100)
    excerpt: Optional[str]=None
    featured_image_url: Optional[str]=None
    author_name: Optional[str]=None
    status: Optional[str]=None
    published_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPostSpecies(BaseModel):
    post_id: Union[int, float] = Field(...)
    species_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostSpeciesId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    species_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostNewsletterSubscriptions(BaseModel):
    email: str = Field(..., max_length=255)
    status: Optional[str]=None
    subscribed_at_dt: Optional[str]=None
    confirmed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNewsletterSubscriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    status: Optional[str]=None
    subscribed_at_dt: Optional[str]=None
    confirmed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGalleryPhotos(BaseModel):
    species_id: Optional[Union[int, float]]=None
    image_url: str = Field(..., max_length=255)
    caption: Optional[str]=None
    photographer_credit: Optional[str]=None
    region: Optional[str]=None
    season: Optional[str]=None
    uploaded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGalleryPhotosId(BaseModel):
    id: str = Field(..., max_length=100)
    species_id: Optional[Union[int, float]]=None
    image_url: str = Field(..., max_length=255)
    caption: Optional[str]=None
    photographer_credit: Optional[str]=None
    region: Optional[str]=None
    season: Optional[str]=None
    uploaded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSpecies(BaseModel):
    common_name: str = Field(..., max_length=255)
    scientific_name: str = Field(..., max_length=255)
    family: Optional[str]=None
    habitat: Optional[str]=None
    region: Optional[str]=None
    description: Optional[str]=None
    identification_tips: Optional[str]=None
    cover_image_url: Optional[str]=None
    conservation_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSpeciesId(BaseModel):
    id: str = Field(..., max_length=100)
    common_name: str = Field(..., max_length=255)
    scientific_name: str = Field(..., max_length=255)
    family: Optional[str]=None
    habitat: Optional[str]=None
    region: Optional[str]=None
    description: Optional[str]=None
    identification_tips: Optional[str]=None
    cover_image_url: Optional[str]=None
    conservation_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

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



class PutPostsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    category_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    content: str = Field(..., max_length=100)
    excerpt: Optional[str]=None
    featured_image_url: Optional[str]=None
    author_name: Optional[str]=None
    status: Optional[str]=None
    published_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPostsIdQueryParams(BaseModel):
    """Query parameter validation for get_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostSpeciesIdQueryParams(BaseModel):
    """Query parameter validation for get_post_species_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostSpeciesIdQueryParams(BaseModel):
    """Query parameter validation for delete_post_species_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNewsletterSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_newsletter_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNewsletterSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_newsletter_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGalleryPhotosIdQueryParams(BaseModel):
    """Query parameter validation for get_gallery_photos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGalleryPhotosIdQueryParams(BaseModel):
    """Query parameter validation for delete_gallery_photos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSpeciesIdQueryParams(BaseModel):
    """Query parameter validation for get_species_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSpeciesIdQueryParams(BaseModel):
    """Query parameter validation for delete_species_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostsIdQueryParams(BaseModel):
    """Query parameter validation for delete_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
