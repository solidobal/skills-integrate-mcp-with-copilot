"""
Pydantic models for request/response validation.
"""

from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import List


class EnrollmentResponse(BaseModel):
    """Response model for enrollment"""
    id: int
    student_email: str
    enrolled_at: datetime

    class Config:
        from_attributes = True


class ActivityResponse(BaseModel):
    """Response model for activity with enrollments"""
    id: int
    name: str
    description: str
    schedule: str
    max_participants: int
    enrollments: List[EnrollmentResponse] = []
    created_at: datetime
    available_spots: int

    class Config:
        from_attributes = True


class ActivityListResponse(BaseModel):
    """Response model for activity list (without detailed enrollments)"""
    id: int
    name: str
    description: str
    schedule: str
    max_participants: int
    participants_count: int
    available_spots: int
    created_at: datetime

    class Config:
        from_attributes = True
