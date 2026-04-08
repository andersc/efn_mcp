"""Unit tests for HTML content extraction service."""

import pytest
from efn_mcp.services.content_service import ContentService


SAMPLE_ARTICLE_HTML = """<!DOCTYPE html>
<html lang="sv">
<head>
<meta property="og:title" content="Börsen rusar efter vapenvilan | EFN.se" />
<meta property="og:description" content="Stockholmsbörsen steg kraftigt." />
<meta property="og:image" content="https://example.com/image.jpg" />
<meta property="article:published_time" content="2026-04-08T07:01:11+00:00" />
<meta name="author" content="Anders Hägerstrand" />
<link rel="canonical" href="https://efn.se/borsen-rusar-efter-vapenvilan" />
<title>Börsen rusar efter vapenvilan | EFN.se</title>
</head>
<body>
<nav>Navigation here</nav>
<article>
<h1>Börsen rusar efter vapenvilan</h1>
<p>Stockholmsbörsen steg kraftigt på onsdagen med konjunkturkänsliga aktier i förarsätet.</p>
<p>OMXS30 steg över 4 procent medan breda OMXSPI var upp 3,8 procent.</p>
<h2>Oljepriset föll</h2>
<p>Brent-oljan handlades runt 93 dollar per fat, en nedgång på 6 procent.</p>
<blockquote>Det är ett bra utfall sett till alternativen, säger förvaltaren.</blockquote>
<script>console.log('ad tracking');</script>
</article>
<footer>Footer content</footer>
</body>
</html>"""

SAMPLE_PAYWALL_HTML = """<!DOCTYPE html>
<html lang="sv">
<head>
<meta property="og:title" content="Premium Article | EFN.se" />
<link rel="canonical" href="https://efn.se/premium-article" />
<title>Premium Article | EFN.se</title>
</head>
<body>
<article>
<div class="paywall-gate">
<p>Short teaser text.</p>
</div>
</article>
</body>
</html>"""


class MockClient:
    def __init__(self, responses: dict[str, str]):
        self.responses = responses

    async def get_text(self, path: str) -> str:
        return self.responses.get(path, "")


@pytest.fixture
def content_service():
    client = MockClient({
        "/borsen-rusar-efter-vapenvilan": SAMPLE_ARTICLE_HTML,
        "/premium-article": SAMPLE_PAYWALL_HTML,
    })
    return ContentService(client)


async def test_get_article_title(content_service):
    article = await content_service.get_article("borsen-rusar-efter-vapenvilan")
    assert article.title == "Börsen rusar efter vapenvilan"


async def test_get_article_url(content_service):
    article = await content_service.get_article("borsen-rusar-efter-vapenvilan")
    assert article.url == "https://efn.se/borsen-rusar-efter-vapenvilan"


async def test_get_article_body_contains_text(content_service):
    article = await content_service.get_article("borsen-rusar-efter-vapenvilan")
    assert "konjunkturkänsliga aktier" in article.body
    assert "OMXS30 steg över 4 procent" in article.body


async def test_get_article_body_has_headings(content_service):
    article = await content_service.get_article("borsen-rusar-efter-vapenvilan")
    assert "## Oljepriset föll" in article.body


async def test_get_article_body_has_blockquotes(content_service):
    article = await content_service.get_article("borsen-rusar-efter-vapenvilan")
    assert "> " in article.body
    assert "bra utfall" in article.body


async def test_get_article_strips_scripts(content_service):
    article = await content_service.get_article("borsen-rusar-efter-vapenvilan")
    assert "ad tracking" not in article.body


async def test_get_article_published_date(content_service):
    article = await content_service.get_article("borsen-rusar-efter-vapenvilan")
    assert article.published is not None
    assert article.published.year == 2026


async def test_get_article_authors(content_service):
    article = await content_service.get_article("borsen-rusar-efter-vapenvilan")
    assert "Anders Hägerstrand" in article.authors


async def test_get_article_image(content_service):
    article = await content_service.get_article("borsen-rusar-efter-vapenvilan")
    assert article.image_url == "https://example.com/image.jpg"


async def test_paywall_detection(content_service):
    article = await content_service.get_article("premium-article")
    assert article.is_paywall is True


async def test_non_paywall_article(content_service):
    article = await content_service.get_article("borsen-rusar-efter-vapenvilan")
    assert article.is_paywall is False
