import os
import sys
import io
import gzip
import unittest
from pathlib import Path

# Isolated test database — never use production
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["JWT_SECRET_KEY"] = "isolated-qa-test-key-not-for-production"

sys.path.insert(
    0, str(Path(__file__).resolve().parents[2] / "backend")
)

from app import app
from models import db


class TestGeneScopeAPI(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True

        self.context = app.app_context()
        self.context.push()

        db.drop_all()
        db.create_all()

        self.client = app.test_client()

        self.user = {
            "name": "QA Tester",
            "email": "qa@example.com",
            "password": "TestPassword123"
        }

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def register(self, **changes):
        data = {**self.user, **changes}
        return self.client.post("/register", json=data)

    def login(self, **changes):
        data = {
            "email": self.user["email"],
            "password": self.user["password"],
            **changes
        }
        return self.client.post("/login", json=data)

    def headers(self):
        self.register()
        response = self.login()
        token = response.get_json()["token"]
        return {"Authorization": f"Bearer {token}"}

    def upload(self, headers, content=None,
               filename="sample.fastq"):

        if content is None:
            content = b"@read1\nATGCATGC\n+\nIIIIIIII\n"

        return self.client.post(
            "/upload",
            headers=headers,
            data={"file": (io.BytesIO(content), filename)},
            content_type="multipart/form-data"
        )

    # Health checks

    def test_001_health_status(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_002_backend_version(self):
        self.assertEqual(
            self.client.get("/").get_json()["version"], "2.0"
        )

    def test_003_unknown_endpoint(self):
        self.assertEqual(
            self.client.get("/unknown").status_code, 404
        )

    # Registration

    def test_004_valid_registration(self):
        self.assertEqual(self.register().status_code, 201)

    def test_005_duplicate_registration(self):
        self.register()
        self.assertEqual(self.register().status_code, 409)

    def test_006_empty_name(self):
        self.assertEqual(
            self.register(name="").status_code, 400
        )

    def test_007_long_name(self):
        self.assertEqual(
            self.register(name="A" * 101).status_code, 400
        )

    def test_008_invalid_email(self):
        self.assertEqual(
            self.register(email="invalid").status_code, 400
        )

    def test_009_empty_email(self):
        self.assertEqual(
            self.register(email="").status_code, 400
        )

    def test_010_short_password(self):
        self.assertEqual(
            self.register(password="123").status_code, 400
        )

    def test_011_long_password(self):
        self.assertEqual(
            self.register(password="A" * 129).status_code, 400
        )

    def test_012_empty_registration(self):
        self.assertEqual(
            self.client.post("/register", json={}).status_code,
            400
        )

    def test_013_numeric_password(self):
        self.assertEqual(
            self.register(password=12345678).status_code, 400
        )

    def test_014_minimum_password_length(self):
        self.assertEqual(
            self.register(password="12345678").status_code, 201
        )

    def test_015_maximum_password_length(self):
        self.assertEqual(
            self.register(password="A" * 128).status_code, 201
        )

    # Login

    def test_016_valid_login(self):
        self.register()
        self.assertEqual(self.login().status_code, 200)

    def test_017_login_returns_token(self):
        self.register()
        self.assertTrue(self.login().get_json()["token"])

    def test_018_wrong_password(self):
        self.register()
        self.assertEqual(
            self.login(password="WrongPassword").status_code, 401
        )

    def test_019_unknown_user(self):
        self.assertEqual(self.login().status_code, 401)

    def test_020_empty_login(self):
        self.assertEqual(
            self.client.post("/login", json={}).status_code, 401
        )

    def test_021_email_case_normalization(self):
        self.register()
        self.assertEqual(
            self.login(email="QA@EXAMPLE.COM").status_code, 200
        )

    def test_022_password_not_exposed(self):
        self.register()
        user = self.login().get_json()["user"]
        self.assertNotIn("password", user)
        self.assertNotIn("password_hash", user)

    # Authorization

    def test_023_unauthorized_profile(self):
        self.assertEqual(
            self.client.get("/profile").status_code, 401
        )

    def test_024_unauthorized_upload(self):
        self.assertEqual(
            self.client.post("/upload").status_code, 401
        )

    def test_025_unauthorized_history(self):
        self.assertEqual(
            self.client.get("/history").status_code, 401
        )

    def test_026_unauthorized_delete(self):
        self.assertEqual(
            self.client.delete("/history/1").status_code, 401
        )

    def test_027_invalid_token(self):
        response = self.client.get(
            "/profile",
            headers={"Authorization": "Bearer invalid"}
        )
        self.assertEqual(response.status_code, 422)

    # Profile

    def test_028_profile_retrieval(self):
        response = self.client.get(
            "/profile", headers=self.headers()
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["name"], "QA Tester"
        )

    def test_029_profile_update(self):
        headers = self.headers()

        response = self.client.put(
            "/profile",
            headers=headers,
            json={"name": "Updated Tester"}
        )

        self.assertEqual(response.status_code, 200)

        profile = self.client.get(
            "/profile", headers=headers
        ).get_json()

        self.assertEqual(profile["name"], "Updated Tester")

    def test_030_invalid_profile_name(self):
        response = self.client.put(
            "/profile",
            headers=self.headers(),
            json={"name": ""}
        )
        self.assertEqual(response.status_code, 400)

    def test_031_long_profile_name(self):
        response = self.client.put(
            "/profile",
            headers=self.headers(),
            json={"name": "A" * 101}
        )
        self.assertEqual(response.status_code, 400)

    # FASTQ uploads

    def test_032_valid_upload(self):
        response = self.upload(self.headers())
        self.assertEqual(response.status_code, 200)

    def test_033_read_count(self):
        result = self.upload(self.headers()).get_json()
        self.assertEqual(result["reads"], 1)

    def test_034_total_bases(self):
        result = self.upload(self.headers()).get_json()
        self.assertEqual(result["total_bases"], 8)

    def test_035_gc_content(self):
        result = self.upload(self.headers()).get_json()
        self.assertAlmostEqual(result["gc_content"], 50.0)

    def test_036_quality_score(self):
        result = self.upload(self.headers()).get_json()
        self.assertAlmostEqual(result["quality_score"], 40.0)

    def test_037_invalid_extension(self):
        response = self.upload(
            self.headers(), filename="sample.txt"
        )
        self.assertEqual(response.status_code, 400)

    def test_038_missing_file(self):
        response = self.client.post(
            "/upload", headers=self.headers()
        )
        self.assertEqual(response.status_code, 400)

    def test_039_empty_file(self):
        response = self.upload(self.headers(), content=b"")
        self.assertEqual(response.status_code, 400)

    def test_040_invalid_fastq(self):
        response = self.upload(
            self.headers(), content=b"invalid FASTQ"
        )
        self.assertEqual(response.status_code, 400)

    def test_041_gzip_upload(self):
        content = gzip.compress(
            b"@read1\nATGC\n+\nIIII\n"
        )
        response = self.upload(
            self.headers(),
            content=content,
            filename="sample.fastq.gz"
        )
        self.assertEqual(response.status_code, 200)

    def test_042_fq_extension(self):
        response = self.upload(
            self.headers(), filename="sample.fq"
        )
        self.assertEqual(response.status_code, 200)

    # History

    def test_043_empty_history(self):
        response = self.client.get(
            "/history", headers=self.headers()
        )
        self.assertEqual(response.get_json(), [])

    def test_044_saved_analysis(self):
        headers = self.headers()
        self.upload(headers)

        response = self.client.get(
            "/history", headers=headers
        )
        self.assertEqual(len(response.get_json()), 1)

    def test_045_history_search(self):
        headers = self.headers()
        self.upload(headers, filename="sample.fastq")

        response = self.client.get(
            "/history?search=sample", headers=headers
        )
        self.assertEqual(len(response.get_json()), 1)

    def test_046_history_no_match(self):
        headers = self.headers()
        self.upload(headers)

        response = self.client.get(
            "/history?search=missing", headers=headers
        )
        self.assertEqual(response.get_json(), [])

    def test_047_delete_analysis(self):
        headers = self.headers()
        result = self.upload(headers).get_json()

        response = self.client.delete(
            f"/history/{result['analysis_id']}",
            headers=headers
        )
        self.assertEqual(response.status_code, 200)

        history = self.client.get(
            "/history", headers=headers
        ).get_json()

        self.assertEqual(history, [])

    def test_048_delete_nonexistent(self):
        response = self.client.delete(
            "/history/99999", headers=self.headers()
        )
        self.assertEqual(response.status_code, 404)

    # User data isolation

    def test_049_history_isolation(self):
        first_headers = self.headers()
        self.upload(first_headers)

        self.register(email="second@example.com")
        token = self.login(
            email="second@example.com"
        ).get_json()["token"]

        response = self.client.get(
            "/history",
            headers={"Authorization": f"Bearer {token}"}
        )

        self.assertEqual(response.get_json(), [])

    def test_050_cross_user_delete_blocked(self):
        first_headers = self.headers()
        result = self.upload(first_headers).get_json()

        self.register(email="second@example.com")
        token = self.login(
            email="second@example.com"
        ).get_json()["token"]

        response = self.client.delete(
            f"/history/{result['analysis_id']}",
            headers={"Authorization": f"Bearer {token}"}
        )

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)