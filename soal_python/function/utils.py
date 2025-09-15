import re

def parsePositiveInt(text: str) -> int:
    if not re.fullmatch(r"[0-9]+", text or ""):
        raise ValueError("Input harus berupa angka bulat di atas 0")
    value = int(text)
    if value <= 0:
        raise ValueError("Input harus berupa angka bulat di atas 0")
    return value
