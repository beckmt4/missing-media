def _safe_string(s: str) -> str:
    """"Convert string to ASCII-safe version"""
    return ''.join(c for c in s if ord(c) < 128)
