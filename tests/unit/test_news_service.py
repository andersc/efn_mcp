"""Unit tests for RSS feed news service."""

import pytest
from efn_mcp.services.news_service import NewsService
from efn_mcp.client.base import EFNClient

SAMPLE_RSS = """<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"
xmlns:media="http://search.yahoo.com/mrss/">
<channel>
<title>EFN - Ekonomikanalen och Finansmagasinet</title>
<link>https://efn.se</link>
<item>
  <guid isPermaLink="false">abc123</guid>
  <link>https://efn.se/borsen-rusar-efter-vapenvilan</link>
  <pubDate>Wed, 08 Apr 2026 07:01:11 GMT</pubDate>
  <title>Börsen rusar efter vapenvilan</title>
  <description><![CDATA[Stockholmsbörsen steg kraftigt.]]></description>
  <category>Stockholmsbörsen</category>
  <category>Börs och finans</category>
  <media:content url="https://example.com/image.jpg" type="image/jpg" />
</item>
<item>
  <guid isPermaLink="false">def456</guid>
  <link>https://efn.se/oljepriset-faller-kraftigt</link>
  <pubDate>Wed, 08 Apr 2026 06:30:00 GMT</pubDate>
  <title>Oljepriset faller kraftigt</title>
  <description><![CDATA[Brent-oljan handlas runt 93 dollar.]]></description>
  <category>Råvaror</category>
  <media:content url="https://example.com/oil.png" type="image/png" />
</item>
<item>
  <guid isPermaLink="false">ghi789</guid>
  <link>https://efn.se/analytikern-kop-volvo</link>
  <pubDate>Wed, 08 Apr 2026 05:00:00 GMT</pubDate>
  <title>Analytikern: Köp Volvo</title>
  <description><![CDATA[Ny köprekommendation.]]></description>
  <category>Aktierekar</category>
  <category>Börs och finans</category>
</item>
</channel>
</rss>"""


class MockClient:
    """Mock EFN client that returns predefined responses."""

    def __init__(self, responses: dict[str, str]):
        self.responses = responses

    async def get_text(self, path: str) -> str:
        return self.responses.get(path, "")


@pytest.fixture
def mock_client():
    return MockClient({"/rss": SAMPLE_RSS})


@pytest.fixture
def news_service(mock_client):
    return NewsService(mock_client)


async def test_get_latest_news_returns_all(news_service):
    articles = await news_service.get_latest_news()
    assert len(articles) == 3


async def test_get_latest_news_with_limit(news_service):
    articles = await news_service.get_latest_news(limit=2)
    assert len(articles) == 2


async def test_get_latest_news_filter_by_category(news_service):
    articles = await news_service.get_latest_news(category="Råvaror")
    assert len(articles) == 1
    assert articles[0].title == "Oljepriset faller kraftigt"


async def test_get_latest_news_filter_case_insensitive(news_service):
    articles = await news_service.get_latest_news(category="råvaror")
    assert len(articles) == 1


async def test_article_fields_parsed(news_service):
    articles = await news_service.get_latest_news()
    a = articles[0]
    assert a.guid == "abc123"
    assert a.title == "Börsen rusar efter vapenvilan"
    assert a.url == "https://efn.se/borsen-rusar-efter-vapenvilan"
    assert a.slug == "borsen-rusar-efter-vapenvilan"
    assert a.description == "Stockholmsbörsen steg kraftigt."
    assert "Stockholmsbörsen" in a.categories
    assert "Börs och finans" in a.categories
    assert a.image_url == "https://example.com/image.jpg"
    assert a.published is not None


async def test_article_without_media(news_service):
    articles = await news_service.get_latest_news(category="aktierekar")
    assert len(articles) == 1
    assert articles[0].image_url is None
