
import pytest
import chromadb

from src.retrieval import vector_store


@pytest.fixture
def temporary_collection(tmp_path, monkeypatch):

    client = chromadb.PersistentClient(
        path=str(tmp_path / "test_chroma_db")
    )

    collection = client.get_or_create_collection(
        name="test_logs",
        metadata={"hnsw:space": "cosine"}
    )

    monkeypatch.setattr(
        vector_store,
        "collection",
        collection
    )

    return collection


def test_store_logs_successfully(temporary_collection):

    logs = [
        "Database connection timeout",
        "Payment gateway unavailable"
    ]

    result = vector_store.store_logs(logs)

    assert result == 2
    assert temporary_collection.count() == 2


def test_duplicate_logs_are_not_stored(temporary_collection):

    logs = [
        "Database connection timeout",
        "Database connection timeout"
    ]

    result = vector_store.store_logs(logs)

    assert result == 1
    assert temporary_collection.count() == 1

    # Running the same insertion again should add nothing
    second_result = vector_store.store_logs(logs)

    assert second_result == 0
    assert temporary_collection.count() == 1


def test_empty_logs_are_not_stored(temporary_collection):

    result = vector_store.store_logs([])

    assert result == 0
    assert temporary_collection.count() == 0


def test_invalid_logs_raise_error(temporary_collection):

    with pytest.raises(ValueError):
        vector_store.store_logs([
            "Database timeout",
            ""
        ])


def test_search_similar_logs(temporary_collection):

    logs = [
        "Database connection timeout",
        "Payment gateway unavailable",
        "API internal server error"
    ]

    vector_store.store_logs(logs)

    results = vector_store.search_similar_logs(
        "Database request is taking too long",
        n_results=2
    )

    assert len(results) == 2
    assert all("log" in result for result in results)
    assert all("distance" in result for result in results)

    assert results[0]["log"] == "Database connection timeout"


def test_search_empty_collection(temporary_collection):

    results = vector_store.search_similar_logs(
        "Database connection timeout"
    )

    assert results == []


def test_invalid_search_query(temporary_collection):

    with pytest.raises(ValueError):
        vector_store.search_similar_logs("")


def test_invalid_result_count(temporary_collection):

    with pytest.raises(ValueError):
        vector_store.search_similar_logs(
            "Database timeout",
            n_results=0
        )
