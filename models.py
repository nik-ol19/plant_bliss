from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

db = SQLAlchemy()

class Plant(db.Model):
    __tablename__ = "plants"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    care = db.Column(db.String(250), nullable=False)
    emoji = db.Column(db.String(10), default="🌱")
    date_added = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    care_logs = db.relationship(
        "CareLog",
        backref="plant",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    care_schedules = db.relationship(
        "CareSchedule",
        backref="plant",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    plant_photos = db.relationship(
        "PlantPhoto",
        backref="plant",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    growth_observations = db.relationship(
        "GrowthObservation",
        backref="plant",
        cascade="all, delete-orphan",
        passive_deletes=True
    )



class CareLog(db.Model):
    __tablename__ = "care_logs"

    id = db.Column(db.Integer, primary_key=True)

    plant_id = db.Column(
        db.Integer,
        db.ForeignKey("plants.id", ondelete="CASCADE"),
        nullable=False
    )

    care_type = db.Column(db.String(100), nullable=False)
    date_performed = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    notes = db.Column(db.Text, nullable=True)


class CareSchedule(db.Model):
    __tablename__ = "care_schedules"

    id = db.Column(db.Integer, primary_key=True)

    plant_id = db.Column(
        db.Integer,
        db.ForeignKey("plants.id", ondelete="CASCADE"),
        nullable=False
    )

    care_type = db.Column(db.String(100), nullable=False)

    interval_days = db.Column(db.Integer, nullable=False)

    date_created = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    __table_args__ = (
        db.UniqueConstraint(
            "plant_id",
            "care_type",
            name="unique_plant_care_schedule"
        ),
        db.CheckConstraint(
            "interval_days > 0",
            name="positive_care_interval"
        )
    )


class CareScheduleHistory(db.Model):
    __tablename__ = "care_schedule_history"

    id = db.Column(db.Integer, primary_key=True)

    plant_id = db.Column(
        db.Integer,
        db.ForeignKey("plants.id", ondelete="CASCADE"),
        nullable=False
    )

    schedule_id = db.Column(
        db.Integer,
        db.ForeignKey("care_schedules.id", ondelete="SET NULL"),
        nullable=True
    )

    care_type = db.Column(db.String(100), nullable=False)

    old_interval_days = db.Column(db.Integer, nullable=True)

    new_interval_days = db.Column(db.Integer, nullable=False)

    change_reason = db.Column(db.Text, nullable=True)

    changed_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

class PlantPhoto(db.Model):
    __tablename__ = "plant_photos"

    id = db.Column(db.Integer, primary_key=True)

    plant_id = db.Column(
        db.Integer,
        db.ForeignKey("plants.id", ondelete="CASCADE"),
        nullable=False
    )

    image_url = db.Column(db.String(500), nullable=False)
    public_id = db.Column(db.String(255), nullable=False)
    photo_date = db.Column(db.Date, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    date_uploaded = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    
class GrowthObservation(db.Model):
    __tablename__ = "growth_observations"

    id = db.Column(db.Integer, primary_key=True)

    plant_id = db.Column(
        db.Integer,
        db.ForeignKey("plants.id", ondelete="CASCADE"),
        nullable=False
    )

    observation_date = db.Column(db.Date, nullable=False)

    height = db.Column(db.Numeric(6, 2), nullable=True)

    leaf_count = db.Column(db.Integer, nullable=True)

    notes = db.Column(db.Text, nullable=True)

    date_recorded = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )    