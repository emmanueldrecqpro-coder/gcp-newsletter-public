def get_reading_time(text: str, words_per_minute: int = 200) -> int:
    """Estimate reading time in minutes based on word count"""
    word_count = len(text.split())
    reading_time = max(1, word_count // words_per_minute)  # At least 1 minute
    return reading_time
