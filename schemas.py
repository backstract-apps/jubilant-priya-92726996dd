from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class LaborerPortfolioImages(BaseModel):
    laborer_id: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    caption: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadLaborerPortfolioImages(BaseModel):
    laborer_id: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    caption: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LaborerProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    profession: str
    experience_years: Optional[Union[int, float]]=None
    hourly_rate: Optional[Union[int, float]]=None
    city: Optional[str]=None
    rating_avg: Optional[float]=None
    jobs_completed: Optional[Union[int, float]]=None
    bio: Optional[str]=None
    languages: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLaborerProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    profession: str
    experience_years: Optional[Union[int, float]]=None
    hourly_rate: Optional[Union[int, float]]=None
    city: Optional[str]=None
    rating_avg: Optional[float]=None
    jobs_completed: Optional[Union[int, float]]=None
    bio: Optional[str]=None
    languages: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ServiceBookings(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    laborer_id: Optional[Union[int, float]]=None
    scheduled_start_dt: Optional[Any]=None
    work_address: Optional[str]=None
    work_description: Optional[str]=None
    otp_code: Optional[str]=None
    booking_status: Optional[str]=None
    payment_status: Optional[str]=None
    booking_fee_amount: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadServiceBookings(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    laborer_id: Optional[Union[int, float]]=None
    scheduled_start_dt: Optional[Any]=None
    work_address: Optional[str]=None
    work_description: Optional[str]=None
    otp_code: Optional[str]=None
    booking_status: Optional[str]=None
    payment_status: Optional[str]=None
    booking_fee_amount: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ServiceReviews(BaseModel):
    booking_id: Optional[Union[int, float]]=None
    rating_score: Optional[Union[int, float]]=None
    review_text: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadServiceReviews(BaseModel):
    booking_id: Optional[Union[int, float]]=None
    rating_score: Optional[Union[int, float]]=None
    review_text: Optional[str]=None
    created_at_dt: Optional[Any]=None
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




class PostServiceReviews(BaseModel):
    booking_id: Optional[Union[int, float]]=None
    rating_score: Optional[Union[int, float]]=None
    review_text: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutServiceReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Optional[Union[int, float]]=None
    rating_score: Optional[Union[int, float]]=None
    review_text: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLaborerProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    profession: str = Field(..., max_length=50)
    experience_years: Optional[Union[int, float]]=None
    hourly_rate: Optional[Union[int, float]]=None
    city: Optional[str]=None
    rating_avg: Optional[Any]=None
    jobs_completed: Optional[Union[int, float]]=None
    bio: Optional[str]=None
    languages: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLaborerProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    profession: str = Field(..., max_length=50)
    experience_years: Optional[Union[int, float]]=None
    hourly_rate: Optional[Union[int, float]]=None
    city: Optional[str]=None
    rating_avg: Optional[Any]=None
    jobs_completed: Optional[Union[int, float]]=None
    bio: Optional[str]=None
    languages: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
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



class PostLaborerPortfolioImages(BaseModel):
    laborer_id: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    caption: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLaborerPortfolioImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    laborer_id: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    caption: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostServiceBookings(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    laborer_id: Optional[Union[int, float]]=None
    scheduled_start_dt: Optional[str]=None
    work_address: Optional[str]=None
    work_description: Optional[str]=None
    otp_code: Optional[str]=None
    booking_status: Optional[str]=None
    payment_status: Optional[str]=None
    booking_fee_amount: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutServiceBookingsId(BaseModel):
    id: str = Field(..., max_length=100)
    customer_id: Optional[Union[int, float]]=None
    laborer_id: Optional[Union[int, float]]=None
    scheduled_start_dt: Optional[str]=None
    work_address: Optional[str]=None
    work_description: Optional[str]=None
    otp_code: Optional[str]=None
    booking_status: Optional[str]=None
    payment_status: Optional[str]=None
    booking_fee_amount: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetServiceReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_service_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServiceReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_service_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLaborerProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_laborer_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLaborerProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_laborer_profiles_id"""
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


class GetLaborerPortfolioImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_laborer_portfolio_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLaborerPortfolioImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_laborer_portfolio_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServiceBookingsIdQueryParams(BaseModel):
    """Query parameter validation for get_service_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServiceBookingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_service_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
