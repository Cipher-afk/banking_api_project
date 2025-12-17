from redis import Redis
from config import settings

localhost = settings.REDIS_HOST
port = settings.REDIS_PORT
red = Redis(host=localhost, port=port, decode_responses=True, db=0)
EXPIRY = 3600


async def add_to_blacklist(jti: str):
    red.set(name=jti, value="", ex=EXPIRY)


async def is_in_blackist(jti: str):
    jti_data = red.get(jti)
    return True if jti_data is not None else False
