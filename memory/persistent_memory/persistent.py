import redis
import json

r = redis.Redis(host='localhost', port=6379, db=0)

def set_persistent_context(patient_id, context):
    """
    Store persistent user context.
    """
    r.set(f"persistent:{patient_id}", json.dumps(context))

def get_persistent_context(patient_id):
    """
    Retrieve persistent context.
    """
    data = r.get(f"persistent:{patient_id}")
    return json.loads(data) if data else {}

def update_persistent_context(patient_id, key, value):
    """
    Update persistent context.
    """
    context = get_persistent_context(patient_id)
    context[key] = value
    set_persistent_context(patient_id, context)