import pytest
from app import create_app, db
from models.raw_job import RawJob
from models.job import Job
from models.city import City
from models.skill import Skill
from etl.pipeline import run_etl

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


def test_etl_pipeline(app):
    """Test the complete ETL pipeline process."""
    with app.app_context():
        # Clean tables
        RawJob.query.delete()
        Job.query.delete()
        City.query.delete()
        Skill.query.delete()
        db.session.commit()

        # Insert raw test jobs
        raw_1 = RawJob(
            source='infojobs',
            raw_payload={
                "id": "test-id-1",
                "title": "Data Scientist",
                "company": {"name": "Inditex"},
                "province": {"value": "A Coruña"},
                "salaryDescription": "30.000€ - 40.000€ Bruto/año",
                "contractType": {"value": "Indefinido"},
                "description": "Buscamos un Data Scientist con conocimientos en Python, SQL y Pandas.",
                "link": "https://example.com/1",
                "published": "2026-06-25T12:00:00.000Z"
            },
            processed=False
        )
        
        # Duplicate job (same title, company and city)
        raw_2 = RawJob(
            source='infojobs',
            raw_payload={
                "id": "test-id-2",
                "title": "Data Scientist",
                "company": {"name": "Inditex"},
                "province": {"value": "A Coruña"},
                "salaryDescription": "30.000€ - 40.000€ Bruto/año",
                "contractType": {"value": "Indefinido"},
                "description": "Buscamos un Data Scientist con conocimientos en Python, SQL y Pandas.",
                "link": "https://example.com/2",
                "published": "2026-06-25T12:00:00.000Z"
            },
            processed=False
        )

        # Unique Data Engineer job
        raw_3 = RawJob(
            source='infojobs',
            raw_payload={
                "id": "test-id-3",
                "title": "Big Data Engineer",
                "company": {"name": "Santander"},
                "province": {"value": "Madrid"},
                "salaryDescription": "50.000€ Bruto/año",
                "contractType": {"value": "Indefinido"},
                "description": "Se busca ingeniero Big Data con experiencia en Spark y GCP.",
                "link": "https://example.com/3",
                "published": "2026-06-25T12:00:00.000Z"
            },
            processed=False
        )

        db.session.add_all([raw_1, raw_2, raw_3])
        db.session.commit()

        # Run ETL
        extracted_count, loaded_count = run_etl()
        
        # We extracted 3 raw jobs but loaded only 2 (since 1 is a duplicate)
        assert extracted_count == 3
        assert loaded_count == 2

        # Check database records
        jobs = Job.query.all()
        assert len(jobs) == 2
        
        # Verify first job (Data Scientist)
        ds_job = Job.query.filter_by(category="data_scientist").first()
        assert ds_job is not None
        assert ds_job.company == "Inditex"
        assert ds_job.city.name == "A Coruña"
        assert float(ds_job.salary_min) == 30000.0
        assert float(ds_job.salary_max) == 40000.0
        assert ds_job.seniority == "mid"
        
        # Check DS job skills relationship
        skills_ds = [s.name for s in ds_job.skills]
        assert "Python" in skills_ds
        assert "SQL" in skills_ds
        assert "Pandas" in skills_ds
        assert "Spark" not in skills_ds

        # Verify second job (Data Engineer)
        de_job = Job.query.filter_by(category="data_engineer").first()
        assert de_job is not None
        assert de_job.company == "Santander"
        assert de_job.city.name == "Madrid"
        assert float(de_job.salary_min) == 50000.0
        assert float(de_job.salary_max) == 50000.0
        
        skills_de = [s.name for s in de_job.skills]
        assert "Spark" in skills_de
        assert "GCP" in skills_de

        # Check raw jobs status
        unprocessed = RawJob.query.filter_by(processed=False).all()
        assert len(unprocessed) == 0
        
        processed = RawJob.query.filter_by(processed=True).all()
        assert len(processed) == 3

        # Run ETL again (should process 0 raw records because they are already marked processed)
        extracted_count_2, loaded_count_2 = run_etl()
        assert extracted_count_2 == 0
        assert loaded_count_2 == 0
