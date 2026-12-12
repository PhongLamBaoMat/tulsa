import json
from collections.abc import AsyncIterator
from datetime import datetime
from time import mktime
from typing import Any, TypedDict, final, override

from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.helpers import parse_date
from tulsa.models import HacktivityBounty, Severity


class BugcrowdAuth(TypedDict):
    username: str
    password: str
    totp_token: str


async def default_request_handler(
    context: ParselCrawlingContext,
) -> AsyncIterator[HacktivityBounty]:
    res = json.loads(await context.http_response.read())
    for entry in res.get("results", []):
        url = f"https://bugcrowd.com{entry['disclosure_report_url']}"
        title = entry["title"]
        published = parse_date(entry["disclosed_at"])
        reporter = entry["researcher_username"]
        program = entry["engagement_name"]
        awarded = (
            float(entry["amount"].lstrip("$").replace(",", ""))
            if entry.get("amount")
            else None
        )

        match entry["priority"]:
            case 5:
                severity = Severity.Information
            case 4:
                severity = Severity.Low
            case 3:
                severity = Severity.Medium
            case 2:
                severity = Severity.High
            case 1:
                severity = Severity.Critical
            case _:
                severity = None

        item = HacktivityBounty(url=url, title=title)
        if published:
            item.published = datetime.fromtimestamp(mktime(published))
        item.reporter = reporter
        item.program = program
        item.awarded = awarded
        item.severity = severity

        yield item


@final
class BugcrowdHacktivitySpider(Spider):
    def __init__(self, **kwarg: Any):
        super().__init__(
            default_request_handler=default_request_handler, **kwarg
        )

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(
            ["https://bugcrowd.com/crowdstream.json?filter_by=disclosures"]
        )
