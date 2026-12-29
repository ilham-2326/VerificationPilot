#tests retrieval and guidlines selection
import pytest

from app.database import vector_store

from app.database.vector_store import (
    load_guidelines,
    index_guidelines,
    get_collection
)

from app.tools.retrieval import retrieve_guidelines

from app.tools.review import (
    identify_issues,
    get_supporting_guidelines
)


# Create a temporary database for Day 5 tests
@pytest.fixture(scope="module")
def indexed_db(tmp_path_factory):

    original_path = vector_store.DB_PATH

    vector_store.DB_PATH = (
        tmp_path_factory.mktemp("chroma_test")
    )

    try:

        index_guidelines()

        yield get_collection()

    finally:

        vector_store.DB_PATH = original_path


# Test 1 - Check guideline count
def test_guideline_count():

    guidelines = load_guidelines()

    assert len(guidelines) == 12


# Test 2 - Check unique IDs
def test_unique_guideline_ids():

    guidelines = load_guidelines()

    ids = [g["id"] for g in guidelines]

    assert len(ids) == len(set(ids))


# Test 3 - Check required keys
def test_guideline_structure():

    guidelines = load_guidelines()

    required_keys = {
        "id",
        "category",
        "issue",
        "text",
        "recommendation"
    }

    for guideline in guidelines:

        assert required_keys.issubset(
            guideline.keys()
        )


# Test 4 - Check database indexing
def test_database_count(indexed_db):

    assert indexed_db.count() == 12


# Test 5 - Check upsert does not duplicate records
def test_reindexing(indexed_db):

    index_guidelines()

    assert indexed_db.count() == 12


# Test 6 - Retrieve blurry guideline
def test_blurry_retrieval(indexed_db):

    results = retrieve_guidelines(
        "The photograph is blurry.",
        top_k=1,
        issue="blurry"
    )

    assert results[0]["guideline_id"] == "Q-01"


# Test 7 - Retrieve missing expiry guideline
def test_missing_expiry_retrieval(indexed_db):

    results = retrieve_guidelines(
        "The expiry date cannot be read.",
        top_k=1,
        issue="missing_expiry_date"
    )

    assert results[0]["guideline_id"] == "Q-02"


# Test 8 - Retrieve expired document guideline
def test_expired_retrieval(indexed_db):

    results = retrieve_guidelines(
        "The document has expired.",
        top_k=1,
        issue="expired"
    )

    assert results[0]["guideline_id"] == "V-01"


# Test 9 - Check number of results
def test_top_k(indexed_db):

    results = retrieve_guidelines(
        "Document image quality",
        top_k=3
    )

    assert len(results) == 3


# Test 10 - Reject empty queries
def test_empty_query():

    with pytest.raises(ValueError):

        retrieve_guidelines("   ")


# Test 11 - Reject invalid top_k
def test_invalid_top_k():

    with pytest.raises(ValueError):

        retrieve_guidelines(
            "Document",
            top_k=0
        )


# Test 12 - Check unknown issue
def test_unknown_issue(indexed_db):

    results = retrieve_guidelines(
        "Unknown issue",
        issue="unknown_issue"
    )

    assert results == []


# Test 13 - Missing expiry is not expired
def test_missing_expiry_not_expired():

    quality = {
        "issues": [],
        "passed": True
    }

    validation = {
        "missing_fields": ["expiry_date"],
        "expiry_status": "unknown",
        "dob_status": "valid",
        "date_conflict": False,
        "next_step": "request_new_photo"
    }

    issues = identify_issues(
        quality,
        validation
    )

    assert "missing_expiry_date" in issues
    assert "expired" not in issues


# Test 14 - Check conflicting dates
def test_date_conflict():

    quality = {
        "issues": [],
        "passed": True
    }

    validation = {
        "missing_fields": [],
        "expiry_status": "unknown",
        "dob_status": "valid",
        "date_conflict": True,
        "next_step": "manual_review"
    }

    issues = identify_issues(
        quality,
        validation
    )

    assert "date_conflict" in issues
    assert "expired" not in issues
    assert "invalid_expiry" not in issues


# Test 15 - Retrieve multiple guidelines
def test_multiple_guidelines(indexed_db):

    results = get_supporting_guidelines([
        "blurry",
        "missing_expiry_date"
    ])

    ids = [
        result["guideline_id"]
        for result in results
    ]

    assert ids == ["Q-01", "Q-02"]