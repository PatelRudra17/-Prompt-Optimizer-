"""Local multilingual embedding model used by the meaning check."""

MODEL = "paraphrase-multilingual-MiniLM-L12-v2"


class Embedder:
    def __init__(self):
        from sentence_transformers import SentenceTransformer
        try:
            self.model = SentenceTransformer(MODEL, device="cpu", local_files_only=True)
        except Exception:                               # first use: download once
            self.model = SentenceTransformer(MODEL, device="cpu")
        self.model.max_seq_length = 512                 # the default 128 ignores long prompts
        self("warm up", "warm up")

    def __call__(self, a, b):
        x, y = self.model.encode([a, b], normalize_embeddings=True, show_progress_bar=False)
        return float(x @ y)
