from redis.asyncio import StrictRedis
from ..config import settings

JTI_EXPIRY = 3600

# token_blocklist = StrictRedis(
#     host=settings.REDIS_HOST,
#     port=settings.REDIS_PORT,
#     db=0
# )

token_blocklist = StrictRedis.from_url(settings.REDIS_URL)

async def add_jti_to_blocklist(jti: str) -> None:
    await token_blocklist.set(
        name=jti,
        value="",
        ex=JTI_EXPIRY
    )

async def token_in_blocklist(jti: str) -> bool:
    is_jti = await token_blocklist.get(jti)
    return is_jti is not None
