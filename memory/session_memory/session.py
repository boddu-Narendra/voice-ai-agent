import redis
import json

r = redis.Redis(host='localhost', port=6379, db=0)

def set_session_context(session_id, context):
    """
    Store session context in Redis.
    """
    r.set(f"session:{session_id}", json.dumps(context))

def get_session_context(session_id):
    """
    Retrieve session context.
    """
    data = r.get(f"session:{session_id}")
    return json.loads(data) if data else {}

def update_session_context(session_id, key, value):
    """
    Update a key in session context.
    """
    context = get_session_context(session_id)
    context[key] = value
    set_session_context(session_id, context)