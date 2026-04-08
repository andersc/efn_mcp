"""Unit tests for Pydantic models."""

from datetime import datetime

from efn_mcp.models.article import NewsArticle, ArticleContent
from efn_mcp.models.category import Category
from efn_mcp.models.media import PlayEpisode, PodcastEpisode


def test_news_article_creation():
    article = NewsArticle(
        guid="abc123",
        title="Test Article",
        url="https://efn.se/test",
        slug="test",
        categories=["Börs och finans"],
    )
    assert article.title == "Test Article"
    assert article.guid == "abc123"
    assert len(article.categories) == 1


def test_news_article_defaults():
    article = NewsArticle(title="Test", url="https://efn.se/test")
    assert article.guid == ""
    assert article.description == ""
    assert article.categories == []
    assert article.image_url is None
    assert article.published is None


def test_article_content_creation():
    content = ArticleContent(
        title="Full Article",
        slug="full-article",
        url="https://efn.se/full-article",
        body="Article body text here.",
        authors=["Author One"],
        is_paywall=False,
    )
    assert content.body == "Article body text here."
    assert not content.is_paywall


def test_category_creation():
    cat = Category(
        name="Råvaror",
        slug="ravaror",
        url="https://efn.se/amne/ravaror",
        last_modified=datetime(2024, 9, 28),
    )
    assert cat.slug == "ravaror"


def test_play_episode_creation():
    ep = PlayEpisode(
        title="Börslunch avsnitt 100",
        url="https://efn.se/play/borslunch-100",
        slug="borslunch-100",
    )
    assert ep.title == "Börslunch avsnitt 100"


def test_podcast_episode_creation():
    ep = PodcastEpisode(
        title="Börssurr ep 50",
        url="https://efn.se/poddar/borssurr/ep-50",
        slug="ep-50",
    )
    assert ep.title == "Börssurr ep 50"


def test_model_dump_excludes_none():
    article = NewsArticle(title="Test", url="https://efn.se/test")
    data = article.model_dump(exclude_none=True)
    assert "image_url" not in data
    assert "published" not in data
    assert "title" in data
