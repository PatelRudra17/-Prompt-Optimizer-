"""Step 6: count tokens with the main model's tokenizer."""
from functools import lru_cache

import tiktoken


@lru_cache(maxsize=None)
def _encoding(model):
    """Return (encoding, is_estimate). Unknown models raise KeyError."""
    if model.lower().startswith(("claude", "gemini")):
        return tiktoken.get_encoding("o200k_base"), True
    return tiktoken.encoding_for_model(model), False


def count(text, model):
    return len(_encoding(model)[0].encode(text, disallowed_special=()))


def is_estimate(model):
    return _encoding(model)[1]
