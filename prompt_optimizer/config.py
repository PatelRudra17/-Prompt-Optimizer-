"""Settings. The limits are starting guesses; tune them with test prompts."""
from dataclasses import dataclass, field


@dataclass
class Settings:
    mode: str = "shadow"             # off / shadow / live
    model: str = "gpt-4o"            # main AI model, decides the tokenizer
    min_tokens: int = 30
    max_chars: int = 20_000
    max_code_share: float = 0.50
    min_similarity: float = 0.85
    max_extra_tokens: int = 5
    timeout_ms: int = 200
    enable_compact: bool = False
    enable_answer_limit: bool = False
    enable_nlp: bool = True          # version N: rules + keep/delete model
    nlp_min_score: float = 0.95      # delete a part only when the model is this sure
    nlp_max_share: float = 0.60      # never delete more than this share of the words
    disabled_rules: set = field(default_factory=set)   # e.g. {"C08"}
    save_text: bool = False          # True only with user consent
    log_path: str = "data/optimizer.db"   # "" turns logging off
    rules_version: str = "1.2"
