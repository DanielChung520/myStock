import re

def validate_uuid4(uuid_string):
    pattern = re.compile(
        r'^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$',
        re.I
    )
    return bool(pattern.match(str(uuid_string))) 