import pytest
from app import create_app, db
from models.raw_job import RawJob
from services.scraper_infojobs import InfoJobsScraper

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


def test_scraper_run_and_deduplication(app):
    """Test that the scraper collects jobs and correctly avoids duplicates."""
    with app.app_context():
        # Clear existing just in case
        RawJob.query.delete()
        db.session.commit()

        # Run scraper first time
        scraper = InfoJobsScraper()
        
        # Override keywords to run faster in tests
        scraper.keywords = ["data scientist"]
        
        # Override count to 10 for quick testing
        def mock_generate_offers(keyword, count=10):
            return scraper._generate_mock_offers(keyword, count=10)
        scraper.scrape_by_keyword = mock_generate_offers

        count_first = scraper.run()
        assert count_first == 10
        
        # Check database records
        raw_jobs = RawJob.query.all()
        assert len(raw_jobs) == 10
        assert raw_jobs[0].source == 'infojobs'
        assert raw_jobs[0].processed is False
        assert "title" in raw_jobs[0].raw_payload

        # Run scraper a second time (should add 0 new jobs due to deduplication)
        count_second = scraper.run()
        assert count_second == 0
        assert len(RawJob.query.all()) == 10
