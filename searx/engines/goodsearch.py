# SPDX-License-Identifier: AGPL-3.0-or-later
"""Goodsearch"""

from urllib.parse import urlencode
import typing as t

import dateutil

from searx.result_types import EngineResults

if t.TYPE_CHECKING:
    from extended_types import SXNG_Response
    from search.processors import OnlineParams


# Engine metadata
about = {
    "website": "https://good-search.org/",
    "wikidata_id": None,
    "official_api_documentation": None,
    "use_official_api": False,
    "require_api_key": False,
    "results": "JSON",
}

# Engine configuration
categories = ["general"]
paging = True

# Search URL
base_url = "https://good-search.org"

GoodsearchCategs = t.Literal["web", "images", "news", "videos"]
goodsearch_categ: GoodsearchCategs = "web"

language = "en"
"""Supported: en, de, es, fr, it, nl"""

# optional, otherwise IP gets rate-limited after ~5 requests per day
auth_cookie_key = ""
auth_cookie_value = ""


def init(_):
    if goodsearch_categ not in t.get_args(GoodsearchCategs):
        raise ValueError(f"invalid search category: {goodsearch_categ}")


def request(query: str, params: "OnlineParams") -> None:
    query_params: dict[str, t.Any] = {
        "type": goodsearch_categ,
        "search_lang": language,
        "q": query,
        "s": params["pageno"],
    }
    params["url"] = f"{base_url}/api/search/search?{urlencode(query_params)}"

    if auth_cookie_key and auth_cookie_value:
        params["cookies"][auth_cookie_key] = auth_cookie_value


def response(resp: "SXNG_Response") -> EngineResults:
    results = EngineResults()

    if goodsearch_categ == "web":
        for result in resp.json()["results"]:
            publishedDate = None
            try:
                publishedDate = dateutil.parser.parse(result["age"])
            except Exception:
                pass

            results.add(
                results.types.MainResult(
                    url=result["url"], title=result["title"], content=result["description"], publishedDate=publishedDate
                )
            )
    elif goodsearch_categ == "images":
        for result in resp.json()["imageResults"]:
            results.add(
                results.types.Image(
                    url=result["sourceUrl"],
                    title=result["title"],
                    thumbnail_src=result["thumbnailUrl"],
                    img_src=result["url"],
                    resolution=f"{result['width']}x{result['height']}",
                )
            )
    elif goodsearch_categ == "videos":
        for result in resp.json()["videoResults"]:
            publishedDate = None
            try:
                publishedDate = dateutil.parser.parse(result["age"])
            except Exception:
                pass

            results.add(
                results.types.MainResult(
                    template="videos.html",
                    url=result["url"],
                    title=result["title"],
                    content=result["description"],
                    publishedDate=publishedDate,
                    thumbnail=result["thumbnailUrl"],
                    author=result.get("channel"),
                    length=result.get("duration"),
                )
            )
    elif goodsearch_categ == "news":
        for result in resp.json()["newsResults"]:
            publishedDate = None
            try:
                publishedDate = dateutil.parser.parse(result["age"])
            except Exception:
                pass

            results.add(
                results.types.MainResult(
                    url=result["url"], title=result["title"], content=result["description"], publishedDate=publishedDate
                )
            )

    return results
