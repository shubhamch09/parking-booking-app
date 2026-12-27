import redis
from app.core.config import settings

redis_client = redis.from_url(settings.redis_url)

def lock_slot(slot_id: int, user_id: int, lock_duration: int = 180) -> bool:
    """
    Lock a parking slot for a user to prevent double booking.
    Returns True if lock acquired, False otherwise.
    """
    lock_key = f"slot_lock:{slot_id}"
    return redis_client.set(lock_key, user_id, ex=lock_duration, nx=True)

def unlock_slot(slot_id: int):
    """
    Unlock a parking slot.
    """
    lock_key = f"slot_lock:{slot_id}"
    redis_client.delete(lock_key)

def is_slot_locked(slot_id: int) -> bool:
    """
    Check if a slot is currently locked.
    """
    lock_key = f"slot_lock:{slot_id}"
    return redis_client.exists(lock_key)

def get_slot_lock_user(slot_id: int) -> int:
    """
    Get the user who locked the slot.
    """
    lock_key = f"slot_lock:{slot_id}"
    user_id = redis_client.get(lock_key)
    return int(user_id) if user_id else None
