"""Integration tests for the Resume upload API endpoints."""
import io

import docx


def _make_sample_docx_bytes() -> bytes:
    document = docx.Document()
    document.add_paragraph("John Smith")
    document.add_paragraph("john.smith@example.com")
    document.add_paragraph("+1 555 123 4567")
    document.add_paragraph("Skills")
    document.add_paragraph("Python, FastAPI, Docker, PostgreSQL")
    document.add_paragraph("Experience")
    document.add_paragraph("5 years of experience as a backend engineer.")
    document.add_paragraph("Education")
    document.add_paragraph("Bachelor of Science in Computer Science")
    buffer = io.BytesIO()
    document.save(buffer)
    buffer.seek(0)
    return buffer.read()


def test_upload_docx_resume(client):
    file_bytes = _make_sample_docx_bytes()
    response = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("john_smith_resume.docx", file_bytes,
                         "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["parsing_status"] == "success"
    assert data["candidate"]["email"] == "john.smith@example.com"
    assert "python" in [s.lower() for s in data["candidate"]["skills"]]


def test_upload_unsupported_file_type(client):
    response = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("resume.txt", b"plain text resume content", "text/plain")},
    )
    assert response.status_code == 415
    assert response.json()["error"] == "UNSUPPORTED_FILE_TYPE"


def test_list_resumes(client):
    file_bytes = _make_sample_docx_bytes()
    client.post(
        "/api/v1/resumes/upload",
        files={"file": ("resume.docx", file_bytes,
                         "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    response = client.get("/api/v1/resumes")
    assert response.status_code == 200
    assert len(response.json()) >= 1
