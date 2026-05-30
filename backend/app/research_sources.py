from __future__ import annotations

import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import re
from abc import ABC, abstractmethod
from email.utils import parsedate_to_datetime
from typing import List, Optional

from .models import ResearchSource, TrendItem
from .utils import new_id, now_iso


class ResearchSourceClient(ABC):
    @abstractmethod
    def fetch(self, limit: int = 5) -> List[TrendItem]:
        raise NotImplementedError


class RSSResearchSource(ResearchSourceClient):
    def __init__(self, source: ResearchSource, timeout_seconds: int = 5) -> None:
        self.source = source
        self.timeout_seconds = timeout_seconds

    def fetch(self, limit: int = 5) -> List[TrendItem]:
        if not self.source.url:
            return []

        try:
            request = urllib.request.Request(
                self.source.url,
                headers={"User-Agent": "MissionControlLocalResearch/0.1"},
            )
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                payload = response.read(750_000)
        except (urllib.error.URLError, TimeoutError, OSError):
            return []

        return self._parse_rss(payload, limit)

    def _parse_rss(self, payload: bytes, limit: int) -> List[TrendItem]:
        try:
            root = ET.fromstring(payload)
        except ET.ParseError:
            return []

        items = root.findall(".//item")[:limit]
        trends: List[TrendItem] = []
        for item in items:
            title = _text(item, "title") or "Untitled trend item"
            description = _text(item, "description") or title
            link = _text(item, "link") or self.source.url
            published = _rss_date(_text(item, "pubDate"))
            trends.append(
                TrendItem(
                    id=new_id(),
                    title=_clean(title),
                    summary=_clean(description)[:420],
                    sourceName=self.source.name,
                    sourceUrl=link,
                    publishedAt=published,
                    fetchedAt=now_iso(),
                    rawCategory="business",
                )
            )
        return trends


class StaticFallbackSource(ResearchSourceClient):
    def __init__(self, source: ResearchSource) -> None:
        self.source = source

    def fetch(self, limit: int = 5) -> List[TrendItem]:
        now = now_iso()
        fallback = [
            (
                "Local service businesses are adopting AI chat and booking automation",
                "Small businesses are looking for faster ways to answer FAQs, capture leads, and route booking requests without adding staff.",
            ),
            (
                "Reviews and local search visibility remain key for neighborhood businesses",
                "Businesses with weak review funnels and thin local landing pages are missing high-intent search demand.",
            ),
            (
                "Short-form social content keeps pressuring local brands to post consistently",
                "Local businesses often have inconsistent posting, unclear offers, and weak calls to action across public social channels.",
            ),
            (
                "Outdated websites reduce trust before buyers ever call",
                "Many service businesses still lack mobile-first pages, clear contact paths, and proof that they are active.",
            ),
        ][:limit]
        return [
            TrendItem(
                id=new_id(),
                title=title,
                summary=summary,
                sourceName=self.source.name,
                sourceUrl=None,
                publishedAt=None,
                fetchedAt=now,
                rawCategory="placeholder",
            )
            for title, summary in fallback
        ]


def default_sources() -> List[ResearchSource]:
    return [
        ResearchSource(
            id="sej-local-search",
            name="Search Engine Journal RSS",
            kind="rss",
            url="https://www.searchenginejournal.com/feed/",
        ),
        ResearchSource(
            id="marketingland",
            name="Marketing RSS",
            kind="rss",
            url="https://martech.org/feed/",
        ),
    ]


def fetch_trends_from_sources(sources: List[ResearchSource], limit_per_source: int = 4) -> List[TrendItem]:
    trends: List[TrendItem] = []
    for source in sources:
        if not source.enabled:
            continue
        if source.kind == "rss":
            trends.extend(RSSResearchSource(source).fetch(limit_per_source))

    if trends:
        return trends

    return StaticFallbackSource(
        ResearchSource(id="fallback", name="Local deterministic fallback", kind="placeholder")
    ).fetch(limit_per_source)


def _text(item: ET.Element, tag: str) -> Optional[str]:
    child = item.find(tag)
    if child is None or child.text is None:
        return None
    return child.text.strip()


def _rss_date(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    try:
        return parsedate_to_datetime(value).isoformat()
    except (TypeError, ValueError, IndexError):
        return None


def _clean(value: str) -> str:
    without_cdata = value.replace("<![CDATA[", "").replace("]]>", "")
    without_tags = re.sub(r"<[^>]+>", " ", without_cdata)
    return " ".join(without_tags.split())
