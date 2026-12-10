"""
High School Management System API

A FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.

This version uses SQLite database for persistent data storage.
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import and_
import os
from pathlib import Path

from database import init_db, get_db, seed_initial_data, Activity, Enrollment
from schemas import ActivityResponse, ActivityListResponse

app = FastAPI(
    title="Mergington High School API",
    description="API for viewing and signing up for extracurricular activities"
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    """Initialize database and seed data on startup"""
    init_db()
    seed_initial_data()


# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities(db: Session = Depends(get_db)):
    """Get all active activities with participant counts"""
    activities = db.query(Activity).filter(Activity.deleted_at.is_(None)).all()

    result = []
    for activity in activities:
        active_enrollments = [e for e in activity.enrollments if e.is_active()]
        result.append({
            "name": activity.name,
            "description": activity.description,
            "schedule": activity.schedule,
            "max_participants": activity.max_participants,
            "participants": [e.student_email for e in active_enrollments]
        })

    return result


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str, db: Session = Depends(get_db)):
    """Sign up a student for an activity"""
    # Validate activity exists and is not soft-deleted
    activity = db.query(Activity).filter(
        and_(
            Activity.name == activity_name,
            Activity.deleted_at.is_(None)
        )
    ).first()

    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Check if student is already enrolled (and not unregistered)
    existing_enrollment = db.query(Enrollment).filter(
        and_(
            Enrollment.activity_id == activity.id,
            Enrollment.student_email == email,
            Enrollment.deleted_at.is_(None)
        )
    ).first()

    if existing_enrollment:
        raise HTTPException(
            status_code=400,
            detail="Student is already signed up"
        )

    # Check if activity has available spots
    active_enrollments = sum(1 for e in activity.enrollments if e.is_active())
    if active_enrollments >= activity.max_participants:
        raise HTTPException(
            status_code=400,
            detail="Activity is full"
        )

    # Create new enrollment
    new_enrollment = Enrollment(
        activity_id=activity.id,
        student_email=email
    )
    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)

    return {"message": f"Signed up {email} for {activity_name}"}


@app.delete("/activities/{activity_name}/unregister")
def unregister_from_activity(activity_name: str, email: str, db: Session = Depends(get_db)):
    """Unregister a student from an activity (soft delete)"""
    # Find the activity
    activity = db.query(Activity).filter(
        and_(
            Activity.name == activity_name,
            Activity.deleted_at.is_(None)
        )
    ).first()

    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Find the active enrollment
    enrollment = db.query(Enrollment).filter(
        and_(
            Enrollment.activity_id == activity.id,
            Enrollment.student_email == email,
            Enrollment.deleted_at.is_(None)
        )
    ).first()

    if not enrollment:
        raise HTTPException(
            status_code=400,
            detail="Student is not signed up for this activity"
        )

    # Soft delete the enrollment
    from datetime import datetime
    enrollment.deleted_at = datetime.utcnow()
    db.commit()

    return {"message": f"Unregistered {email} from {activity_name}"}
