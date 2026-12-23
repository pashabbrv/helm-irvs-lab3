from redis import Redis

from src.config import REDIS_URL

db = Redis.from_url(
    REDIS_URL,
    decode_responses=True,
    socket_connect_timeout=3,
    socket_timeout=3,
)
