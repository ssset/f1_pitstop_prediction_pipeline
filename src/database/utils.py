import re

def sanitize_column_name(name: str) -> str:
    sc = re.sub(r'(?<=[a-z0-9])([A-Z])', r'_\1', name.strip())
    sc = sc.lower()
    sc = re.sub(r'[\s\-\(\)\.\,\/]+', '_', sc)
    sc = re.sub(r'_+', '_', sc).strip('_')
    return sc