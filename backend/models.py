
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

db = SQLAlchemy()


class User(db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(
        db.String(150), unique=True, nullable=False
    )
    password_hash = db.Column(
        db.String(255), nullable=False
    )
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )


class Analysis(db.Model):

    __tablename__ = "analyses"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    filename = db.Column(db.String(255), nullable=False)
    reads = db.Column(db.Integer)
    total_bases = db.Column(db.BigInteger)
    gc_content = db.Column(db.Float)
    quality_score = db.Column(db.Float)
    ambiguous_bases = db.Column(db.Integer)
    average_read_length = db.Column(db.Float)
    q20 = db.Column(db.Float)
    q30 = db.Column(db.Float)

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    user = db.relationship(
        "User",
        backref="analyses"
    )
