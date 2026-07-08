"""Integration tests for the Job Description API endpoints."""


def test_create_job(client):
    payload = {
        "title": "Backend Engineer",
        "company": "Acme Corp",
        "description": "We are looking for a skilled backend engineer with Python and FastAPI experience.",
        "required_skills": ["python", "fastapi", "postgresql"],
        "preferred_skills": ["docker", "aws"],
        "min_experience_years": "3",
        "required_education": "Bachelor's degree",
    }
    response = client.post("/api/v1/jobs", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Backend Engineer"
    assert "id" in data


def test_list_jobs(client):
    client.post("/api/v1/jobs", json={
        "title": "Data Scientist",
        "description": "Data scientist role requiring Python and machine learning expertise.",
        "required_skills": ["python", "machine learning"],
    })
    response = client.get("/api/v1/jobs")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


def test_get_job_not_found(client):
    fake_id = "00000000-0000-0000-0000-000000000000"
    response = client.get(f"/api/v1/jobs/{fake_id}")
    assert response.status_code == 404
    assert response.json()["error"] == "JOB_NOT_FOUND"


def test_update_job(client):
    create_resp = client.post("/api/v1/jobs", json={
        "title": "QA Engineer",
        "description": "QA engineer role focusing on test automation and quality assurance.",
        "required_skills": ["pytest", "selenium"],
    })
    job_id = create_resp.json()["id"]

    update_resp = client.put(f"/api/v1/jobs/{job_id}", json={"title": "Senior QA Engineer"})
    assert update_resp.status_code == 200
    assert update_resp.json()["title"] == "Senior QA Engineer"


def test_delete_job(client):
    create_resp = client.post("/api/v1/jobs", json={
        "title": "DevOps Engineer",
        "description": "DevOps engineer role with Docker and Kubernetes experience required.",
        "required_skills": ["docker", "kubernetes"],
    })
    job_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/api/v1/jobs/{job_id}")
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/api/v1/jobs/{job_id}")
    assert get_resp.status_code == 404
