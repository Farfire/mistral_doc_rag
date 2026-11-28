def build_messages(history: list[dict[str, str]], message: str) -> list[dict[str, str]]:
    return [dict(item) for item in history] + [{"role": "user", "content": message}]
