# STUB implementation
from uuid import UUID

async def get_mock_adoption_data(word_id: UUID) -> list[dict]:
    # TODO: Real implementation scrapes Reddit API + news crawlers.
    return [
        {"word_id": word_id, "source": "reddit", "count": 150, "recorded_at": "2024-01-01T00:00:00Z"},
        {"word_id": word_id, "source": "twitter_proxy", "count": 45, "recorded_at": "2024-01-02T00:00:00Z"},
        {"word_id": word_id, "source": "news", "count": 2, "recorded_at": "2024-01-03T00:00:00Z"},
    ]
