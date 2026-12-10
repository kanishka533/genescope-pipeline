
import os
import secrets
import tempfile
import gzip

from datetime import timedelta
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager,
    jwt_required,
    get_jwt_identity
)

from models import db, User, Analysis
from auth import auth
from analysis.fastq_analyzer import analyze_fastq

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Database configuration
database_url = os.environ.get(
    "DATABASE_URL", "sqlite:///genescope.db"
)

if database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://", "postgresql://", 1
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Authentication configuration
app.config["JWT_SECRET_KEY"] = (
    os.environ.get("JWT_SECRET_KEY")
    or secrets.token_hex(32)
)

app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=12)

app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

db.init_app(app)
jwt = JWTManager(app)

app.register_blueprint(auth)

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return jsonify({
        "message": "GeneScope Backend Running",
        "version": "2.0"
    })


@app.route("/upload", methods=["POST"])
@jwt_required()
def upload_file():

    user_id = int(get_jwt_identity())

    if not db.session.get(User, user_id):
        return jsonify({
            "message": "User not found"
        }), 404

    if "file" not in request.files:
        return jsonify({
            "status": "error",
            "message": "No file provided"
        }), 400

    file = request.files["file"]

    if not file.filename:
        return jsonify({
            "status": "error",
            "message": "No file selected"
        }), 400

    filename = file.filename.lower()

    if not filename.endswith(
        (".fastq", ".fq", ".fastq.gz", ".fq.gz")
    ):
        return jsonify({
            "status": "error",
            "message": "Invalid FASTQ file type"
        }), 400

    filepath = None

    try:

        suffix = ".gz" if filename.endswith(".gz") else ".fastq"

        with tempfile.NamedTemporaryFile(
            dir=UPLOAD_FOLDER,
            suffix=suffix,
            delete=False
        ) as temp_file:

            filepath = temp_file.name

        file.save(filepath)

        results = analyze_fastq(filepath)

        analysis = Analysis(
            user_id=user_id,
            filename=file.filename,
            reads=results["reads"],
            total_bases=results["total_bases"],
            gc_content=results["gc_content"],
            quality_score=results["quality_score"],
            ambiguous_bases=results["ambiguous_bases"],
            average_read_length=results["average_read_length"],
            q20=results["q20"],
            q30=results["q30"]
        )

        db.session.add(analysis)
        db.session.commit()

        return jsonify({
            "status": "success",
            "analysis_id": analysis.id,
            "filename": file.filename,
            **results
        })

    except (ValueError, UnicodeError, EOFError, gzip.BadGzipFile) as error:

        db.session.rollback()

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except Exception:

        db.session.rollback()
        app.logger.exception("Analysis failed")

        return jsonify({
            "status": "error",
            "message": "Analysis failed"
        }), 500

    finally:

        if filepath and os.path.exists(filepath):
            os.remove(filepath)


@app.route("/history", methods=["GET"])
@jwt_required()
def history():

    user_id = int(get_jwt_identity())

    search = request.args.get("search", "").strip()

    query = Analysis.query.filter_by(user_id=user_id)

    if search:
        query = query.filter(
            Analysis.filename.ilike(f"%{search}%")
        )

    records = query.order_by(
        Analysis.created_at.desc()
    ).all()

    return jsonify([
        {
            "id": record.id,
            "filename": record.filename,
            "reads": record.reads,
            "total_bases": record.total_bases,
            "gc_content": record.gc_content,
            "quality_score": record.quality_score,
            "ambiguous_bases": record.ambiguous_bases,
            "average_read_length": record.average_read_length,
            "q20": record.q20,
            "q30": record.q30,
            "created_at": record.created_at.isoformat()
        }
        for record in records
    ])


@app.route("/history/<int:analysis_id>", methods=["DELETE"])
@jwt_required()
def delete_analysis(analysis_id):

    user_id = int(get_jwt_identity())

    record = Analysis.query.filter_by(
        id=analysis_id,
        user_id=user_id
    ).first()

    if not record:
        return jsonify({
            "message": "Analysis not found"
        }), 404

    db.session.delete(record)
    db.session.commit()

    return jsonify({
        "message": "Analysis deleted successfully"
    })


@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "status": "error",
        "message": "Upload exceeds the 100 MB request limit"
    }), 413


if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(host="0.0.0.0", port=port)
