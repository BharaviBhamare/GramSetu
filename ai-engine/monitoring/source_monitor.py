
"""
GRAMSETU AI - SOURCE MONITOR

Purpose:
Monitor source availability and fetch status.
Does not fetch URLs or modify source data.
"""


def monitor_source(source):
    if not isinstance(source, dict):
        return {
            "success": False,
            "status": "unknown",
            "error": "source must be a dictionary"
        }

    source_id = source.get("source_id", source.get("id"))
    url = source.get("url")

    http_status = source.get("http_status")
    fetch_status = str(source.get("fetch_status", "")).lower()
    error = source.get("error")

    content = source.get("content", source.get("text", ""))
    content_available = source.get(
        "content_available",
        bool(content.strip()) if isinstance(content, str) else bool(content)
    )

    if error:
        status = "unavailable"

    elif http_status is not None:
        if isinstance(http_status, int) and not isinstance(http_status, bool):
            if 200 <= http_status < 300 or http_status == 304:
                status = "healthy" if content_available else "empty_content"
            else:
                status = "unavailable"
        else:
            status = "unknown"

    elif fetch_status in ("success", "successful", "healthy", "ok"):
        status = "healthy" if content_available else "empty_content"

    elif fetch_status in ("failed", "error", "unavailable", "timeout"):
        status = "unavailable"

    else:
        status = "unknown"

    return {
        "success": True,
        "source_id": source_id,
        "url": url,
        "status": status,
        "http_status": http_status,
        "content_available": bool(content_available),
        "last_checked": source.get("last_checked"),
        "error": str(error) if error else None
    }


def monitor_sources(sources):
    if not isinstance(sources, list):
        return {
            "success": False,
            "error": "sources must be a list",
            "sources": []
        }

    results = [monitor_source(source) for source in sources]

    valid_results = [
        result for result in results
        if result["success"]
    ]

    return {
        "success": True,
        "total_sources": len(sources),
        "healthy": sum(
            item["status"] == "healthy" for item in valid_results
        ),
        "unavailable": sum(
            item["status"] == "unavailable" for item in valid_results
        ),
        "empty_content": sum(
            item["status"] == "empty_content" for item in valid_results
        ),
        "unknown": sum(
            item["status"] == "unknown" for item in valid_results
        ),
        "invalid_sources": len(sources) - len(valid_results),
        "sources": results
    }


if __name__ == "__main__":
    sample_sources = [
        {
            "source_id": "SOURCE_001",
            "url": "https://example.gov.in",
            "http_status": 200,
            "content": "Example scheme information",
            "last_checked": None
        },
        {
            "source_id": "SOURCE_002",
            "url": "https://example2.gov.in",
            "http_status": 503,
            "error": "Service unavailable"
        }
    ]

    print("\nSOURCE MONITOR TEST")
    print(monitor_sources(sample_sources))
