from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PyPDF2 import PdfWriter


TEST_MEDIA_ROOT = Path(settings.BASE_DIR) / "test_media"


@override_settings(ALLOWED_HOSTS=["127.0.0.1", "localhost", "testserver"], MEDIA_ROOT=TEST_MEDIA_ROOT)
class UploadViewTests(TestCase):
    def tearDown(self):
        if TEST_MEDIA_ROOT.exists():
            for path in sorted(TEST_MEDIA_ROOT.rglob("*"), reverse=True):
                if path.is_file():
                    path.unlink()
                elif path.is_dir():
                    path.rmdir()

        csv_path = Path(settings.BASE_DIR) / "resume_predictions.csv"
        if csv_path.exists():
            csv_path.unlink()

    def _build_pdf_upload(self, name="resume.pdf"):
        writer = PdfWriter()
        writer.add_blank_page(width=72, height=72)
        buffer = BytesIO()
        writer.write(buffer)
        return SimpleUploadedFile(name, buffer.getvalue(), content_type="application/pdf")

    def test_upload_view_accepts_nested_pdf_names(self):
        response = self.client.post(
            "/upload/",
            {
                "job_description": "Software Engineer with Python and Django experience",
                "resumes": [self._build_pdf_upload("nested/folder/resume.pdf")],
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "users/results.html")
        self.assertTrue((TEST_MEDIA_ROOT / "resumes" / "resume.pdf").exists())

    def test_upload_view_rejects_missing_files(self):
        response = self.client.post(
            "/upload/",
            {"job_description": "Software Engineer with Python and Django experience"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please upload at least one resume PDF file.")

    def test_upload_view_rejects_non_software_descriptions(self):
        response = self.client.post(
            "/upload/",
            {
                "job_description": "Marketing manager with campaign planning experience",
                "resumes": [self._build_pdf_upload()],
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Only software-related job descriptions are supported.")
