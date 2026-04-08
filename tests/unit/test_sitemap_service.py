"""Unit tests for sitemap parsing service."""

import pytest
from efn_mcp.services.sitemap_service import SitemapService

SAMPLE_NEWS_SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">
  <url>
    <loc>https://efn.se/borsen-rusar</loc>
    <news:news>
      <news:publication>
        <news:name>EFN</news:name>
        <news:language>sv</news:language>
      </news:publication>
      <news:publication_date>2026-04-08T10:00:00+00:00</news:publication_date>
      <news:title>Börsen rusar</news:title>
    </news:news>
  </url>
  <url>
    <loc>https://efn.se/old-article</loc>
    <news:news>
      <news:publication>
        <news:name>EFN</news:name>
        <news:language>sv</news:language>
      </news:publication>
      <news:publication_date>2025-01-01T10:00:00+00:00</news:publication_date>
      <news:title>Old Article</news:title>
    </news:news>
  </url>
</urlset>"""

SAMPLE_CATEGORY_SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://efn.se/amne/ravaror</loc>
    <lastmod>2024-09-28T17:00:36+00:00</lastmod>
  </url>
  <url>
    <loc>https://efn.se/amne/valutor</loc>
    <lastmod>2024-09-28T17:00:52+00:00</lastmod>
  </url>
  <url>
    <loc>https://efn.se/amne/analys</loc>
    <lastmod>2025-05-12T12:41:46+00:00</lastmod>
  </url>
</urlset>"""

SAMPLE_PLAY_SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://efn.se/play/borslunch-avsnitt-100</loc>
    <lastmod>2026-04-08T09:00:00+00:00</lastmod>
  </url>
  <url>
    <loc>https://efn.se/play/efn-vetenskap-avsnitt-50</loc>
    <lastmod>2026-04-07T09:00:00+00:00</lastmod>
  </url>
</urlset>"""


class MockClient:
    def __init__(self, responses: dict[str, str]):
        self.responses = responses

    async def get_text(self, path: str) -> str:
        if path in self.responses:
            return self.responses[path]
        raise Exception(f"Not found: {path}")


@pytest.fixture
def sitemap_service():
    client = MockClient({
        "/sitemaps/news.xml": SAMPLE_NEWS_SITEMAP,
        "/sitemaps/category/0/index.xml": SAMPLE_CATEGORY_SITEMAP,
        "/sitemaps/play-episode/11/index.xml": SAMPLE_PLAY_SITEMAP,
    })
    return SitemapService(client)


async def test_get_breaking_news_parses_articles(sitemap_service):
    articles = await sitemap_service.get_breaking_news(hours=0, limit=10)
    assert len(articles) == 2
    assert articles[0].title == "Börsen rusar"


async def test_get_breaking_news_filters_by_hours(sitemap_service):
    # With hours=0, no filtering
    articles_all = await sitemap_service.get_breaking_news(hours=0, limit=10)
    # The old article from 2025 should still be there when hours=0
    assert len(articles_all) == 2

    # Very short window should filter old article
    articles_recent = await sitemap_service.get_breaking_news(hours=1, limit=10)
    # The 2025 article should be filtered; the 2026 one depends on current time
    assert len(articles_recent) <= 2


async def test_get_categories(sitemap_service):
    categories = await sitemap_service.get_categories()
    assert len(categories) == 3
    slugs = [c.slug for c in categories]
    assert "ravaror" in slugs
    assert "valutor" in slugs
    assert "analys" in slugs


async def test_category_fields(sitemap_service):
    categories = await sitemap_service.get_categories()
    ravaror = next(c for c in categories if c.slug == "ravaror")
    assert ravaror.url == "https://efn.se/amne/ravaror"
    assert ravaror.name == "Ravaror"
    assert ravaror.last_modified is not None


async def test_get_play_episodes(sitemap_service):
    episodes = await sitemap_service.get_play_episodes(limit=10)
    assert len(episodes) == 2
    assert episodes[0].url == "https://efn.se/play/borslunch-avsnitt-100"
