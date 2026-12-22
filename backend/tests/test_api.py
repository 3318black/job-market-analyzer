import pytest
from app import create_app, db
from models.job import Job
from models.city import City
from models.skill import Skill

@pytest.fixture
def app():
    """Create a Flask app configured for testing."""
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


def populate_db(db):
    """Helper to populate database with test data."""
    madrid = City(name="Madrid")
    paris = City(name="Paris")
    db.session.add_all([madrid, paris])
    db.session.commit()

    python = Skill(name="Python")
    react = Skill(name="React")
    db.session.add_all([python, react])
    db.session.commit()

    job1 = Job(
        title="Senior Python Engineer",
        company="TechCorp",
        city=madrid,
        salary_min=50000,
        salary_max=70000,
        contract_type="Indefinido",
        category="data_engineer",
        seniority="senior",
        source="infojobs",
        source_url="https://example.com/1",
        skills=[python]
    )

    job2 = Job(
        title="Junior Data Scientist",
        company="DataBiz",
        city=paris,
        salary_min=30000,
        salary_max=40000,
        contract_type="Indefinido",
        category="data_scientist",
        seniority="junior",
        source="infojobs",
        source_url="https://example.com/2",
        skills=[python, react]
    )

    db.session.add_all([job1, job2])
    db.session.commit()
    return job1.id, job2.id


def test_get_jobs_empty(client):
    """Test getting jobs when DB is empty."""
    response = client.get("/api/jobs")
    assert response.status_code == 200
    res_data = response.get_json()
    assert "data" in res_data
    assert len(res_data["data"]) == 0
    assert res_data["meta"]["total"] == 0


def test_get_jobs_with_data(app, client):
    """Test getting jobs and filtering them."""
    with app.app_context():
        job1_id, job2_id = populate_db(db)

    # Get all jobs
    response = client.get("/api/jobs")
    assert response.status_code == 200
    res_data = response.get_json()
    assert len(res_data["data"]) == 2
    assert res_data["meta"]["total"] == 2

    # Filter by category
    response = client.get("/api/jobs?category=data_engineer")
    res_data = response.get_json()
    assert len(res_data["data"]) == 1
    assert res_data["data"][0]["title"] == "Senior Python Engineer"

    # Filter by city
    response = client.get("/api/jobs?city=Paris")
    res_data = response.get_json()
    assert len(res_data["data"]) == 1
    assert res_data["data"][0]["title"] == "Junior Data Scientist"

    # Filter by skill
    response = client.get("/api/jobs?skill=React")
    res_data = response.get_json()
    assert len(res_data["data"]) == 1
    assert res_data["data"][0]["title"] == "Junior Data Scientist"

    # Filter by salary_min
    response = client.get("/api/jobs?salary_min=45000")
    res_data = response.get_json()
    assert len(res_data["data"]) == 1
    assert res_data["data"][0]["title"] == "Senior Python Engineer"


def test_get_job_detail(app, client):
    """Test getting a single job details."""
    with app.app_context():
        job1_id, _ = populate_db(db)

    # Success case
    response = client.get(f"/api/jobs/{job1_id}")
    assert response.status_code == 200
    res_data = response.get_json()
    assert res_data["data"]["title"] == "Senior Python Engineer"
    assert "Python" in res_data["data"]["skills"]

    # Not found case
    response = client.get("/api/jobs/9999")
    assert response.status_code == 404
    res_data = response.get_json()
    assert "error" in res_data
    assert res_data["error"]["code"] == "NOT_FOUND"


def test_get_stats(app, client):
    """Test stats endpoint."""
    with app.app_context():
        populate_db(db)

    response = client.get("/api/stats")
    assert response.status_code == 200
    res_data = response.get_json()
    stats = res_data["data"]
    assert stats["total_jobs"] == 2
    assert stats["total_cities"] == 2
    assert stats["total_skills"] == 2
    assert stats["avg_salary_min"] == 40000.0 # (50000 + 30000) / 2
    assert stats["avg_salary_max"] == 55000.0 # (70000 + 40000) / 2
    assert stats["jobs_by_category"]["data_engineer"] == 1
    assert stats["jobs_by_category"]["data_scientist"] == 1
    assert stats["jobs_by_seniority"]["senior"] == 1
    assert stats["jobs_by_seniority"]["junior"] == 1
    assert len(stats["top_cities"]) == 2
    assert len(stats["top_skills"]) == 2


def test_get_skills(app, client):
    """Test skills listing with job counts."""
    with app.app_context():
        populate_db(db)

    response = client.get("/api/skills")
    assert response.status_code == 200
    res_data = response.get_json()
    skills = res_data["data"]
    # Python is in both jobs, React in only job2
    python_entry = next(s for s in skills if s["name"] == "Python")
    react_entry = next(s for s in skills if s["name"] == "React")
    assert python_entry["job_count"] == 2
    assert react_entry["job_count"] == 1


def test_get_cities(app, client):
    """Test cities listing with job counts."""
    with app.app_context():
        populate_db(db)

    response = client.get("/api/cities")
    assert response.status_code == 200
    res_data = response.get_json()
    cities = res_data["data"]
    madrid_entry = next(c for c in cities if c["name"] == "Madrid")
    paris_entry = next(c for c in cities if c["name"] == "Paris")
    assert madrid_entry["job_count"] == 1
    assert paris_entry["job_count"] == 1


def test_predict_endpoint(client):
    """Test POST /api/predict endpoint."""
    # Test valid request
    payload = {
        "title": "Machine Learning Engineer",
        "city": "Madrid",
        "skills": ["python", "pytorch"],
        "contract_type": "Indefinido"
    }
    response = client.post("/api/predict", json=payload)
    assert response.status_code == 200
    res_data = response.get_json()
    assert "data" in res_data
    assert "salary_estimated" in res_data["data"]
    assert "category" in res_data["data"]
    assert "seniority" in res_data["data"]

    # Test missing fields
    payload_invalid = {
        "city": "Madrid"
    }
    response = client.post("/api/predict", json=payload_invalid)
    assert response.status_code == 400
    res_data = response.get_json()
    assert "error" in res_data
    assert res_data["error"]["code"] == "BAD_REQUEST"

