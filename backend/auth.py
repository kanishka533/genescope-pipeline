
import re

from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from sqlalchemy.exc import IntegrityError
from models import db, User

auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    if not name or len(name) > 100:
        return jsonify({
            "message": "Enter a valid name"
        }), 400

    if len(email) > 150 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        return jsonify({
            "message": "Invalid email address"
        }), 400

    if not isinstance(password, str) or not 8 <= len(password) <= 128:
        return jsonify({
            "message": "Password must contain 8 to 128 characters"
        }), 400

    if User.query.filter_by(email=email).first():
        return jsonify({
            "message": "Email already registered"
        }), 409

    user = User(
        name=name,
        email=email,
        password_hash=generate_password_hash(password)
    )

    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "message": "Email already registered"
        }), 409

    return jsonify({
        "message": "Registration successful"
    }), 201


@auth.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    user = User.query.filter_by(email=email).first()

    if (
        not user
        or not isinstance(password, str)
        or not check_password_hash(
            user.password_hash, password
        )
    ):
        return jsonify({
            "message": "Invalid email or password"
        }), 401

    token = create_access_token(
        identity=str(user.id)
    )

    return jsonify({
        "message": "Login successful",
        "token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    })


@auth.route("/profile", methods=["GET"])
@jwt_required()
def profile():

    user = db.session.get(
        User, int(get_jwt_identity())
    )

    if not user:
        return jsonify({
            "message": "User not found"
        }), 404

    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email
    })


@auth.route("/profile", methods=["PUT"])
@jwt_required()
def update_profile():

    user = db.session.get(
        User, int(get_jwt_identity())
    )

    if not user:
        return jsonify({
            "message": "User not found"
        }), 404

    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()

    if not name or len(name) > 100:
        return jsonify({
            "message": "Enter a valid name"
        }), 400

    user.name = name
    db.session.commit()

    return jsonify({
        "message": "Profile updated successfully",
        "name": user.name,
        "email": user.email
    })
