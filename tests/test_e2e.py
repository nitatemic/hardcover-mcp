"""
End-to-end tests that call the real Hardcover API.

These tests require a valid HARDCOVER_API_KEY in the environment (or .env file).
The key should have read access to the Hardcover API.

Run with: uv run pytest -m e2e
Skip by default: uv run pytest (without -m e2e)
"""

from __future__ import annotations

import json
import os

import pytest

from hardcover.client import HardcoverClient
from hardcover.server import _dispatch


pytestmark = pytest.mark.e2e


def _parse(result):
    """Parse dispatch result into a dict."""
    assert isinstance(result, list) and len(result) > 0
    return json.loads(result[0].text)


@pytest.fixture(scope="module")
def client():
    """Create a real client with the API key from environment."""
    api_key = os.environ.get("HARDCOVER_API_KEY")
    if not api_key:
        pytest.skip("HARDCOVER_API_KEY not set")
    return HardcoverClient(api_key=api_key)


@pytest.fixture(scope="module")
def user_id(client):
    """Get the authenticated user's ID for tests that need it."""
    me = _parse(_dispatch("get_me", {}))
    assert "me" in me and len(me["me"]) > 0
    return me["me"][0]["id"]


class TestGetMe:
    def test_get_me_returns_user_profile(self, client):
        me = _parse(_dispatch("get_me", {}))
        assert "me" in me
        assert len(me["me"]) > 0
        user = me["me"][0]
        assert "id" in user
        assert "username" in user


class TestSearch:
    def test_search_books_returns_results(self, client):
        search = _parse(_dispatch("hardcover_search", {"query": "Dune", "query_type": "book"}))
        assert "search" in search
        assert "results" in search["search"]
        assert len(search["search"]["results"]) > 0

    def test_search_authors_returns_results(self, client):
        search = _parse(
            _dispatch("hardcover_search", {"query": "Frank Herbert", "query_type": "author"})
        )
        assert "search" in search
        assert "results" in search["search"]


class TestGetBookById:
    def test_get_book_by_id_returns_book(self, client):
        book = _parse(_dispatch("get_book_by_id", {"id": 1}))
        assert "books" in book
        assert len(book["books"]) > 0
        assert "title" in book["books"][0]


class TestGetMyLibrary:
    def test_get_my_library_returns_library(self, client):
        library = _parse(_dispatch("get_my_library", {}))
        assert "me" in library
        assert "user_books" in library["me"][0]


class TestGetReadingProgress:
    def test_get_reading_progress_returns_list(self, client):
        progress = _parse(_dispatch("get_reading_progress", {}))
        assert "me" in progress
        assert "user_books" in progress["me"][0]


class TestGetMyGoals:
    def test_get_my_goals_returns_goals(self, client):
        goals = _parse(_dispatch("get_my_goals", {}))
        assert "me" in goals
        assert "goals" in goals["me"][0]


class TestGetReadingStats:
    def test_get_reading_stats_requires_user_id(self, client):
        result = _dispatch("get_reading_stats", {})
        assert "Missing required argument" in result[0].text

    def test_get_reading_stats_with_user_id(self, client, user_id):
        stats = _parse(_dispatch("get_reading_stats", {"user_id": user_id}))
        assert "all_time" in stats or "filtered" in stats


class TestGetBooksReadBetween:
    def test_get_books_read_between_requires_args(self, client):
        result = _dispatch("get_books_read_between", {})
        assert "Missing required argument" in result[0].text

    def test_get_books_read_between_with_args(self, client, user_id):
        books = _parse(
            _dispatch(
                "get_books_read_between",
                {"user_id": user_id, "since": "2020-01-01", "until": "2030-12-31"},
            )
        )
        assert "user_books" in books


class TestGetMyActivities:
    def test_get_my_activities_requires_user_id(self, client):
        result = _dispatch("get_my_activities", {})
        assert "Missing required argument" in result[0].text

    def test_get_my_activities_with_user_id(self, client, user_id):
        activities = _parse(_dispatch("get_my_activities", {"user_id": user_id}))
        assert "activities" in activities
