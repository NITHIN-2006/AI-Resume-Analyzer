# Ollama defaults
DEFAULT_TEMPERATURE = 0.4
DEFAULT_TIMEOUT_SECONDS =300
MAX_RETRIES = 2
RETRY_BACKOFF_SECONDS = 1.5

# Ollama context window (tokens) — adjust based on your model's config
DEFAULT_CONTEXT_WINDOW = 8192
# ATS scoring weights (must sum to 100)
ATS_WEIGHTS = {
    "keyword_match": 40,
    "grammar": 10,
    "formatting": 10,
    "projects": 10,
    "experience": 15,
    "education": 5,
    "action_verbs": 5,
    "achievements": 5,
}

ACTION_VERBS = [
    "achieved", "built", "created", "designed", "developed", "engineered",
    "implemented", "improved", "increased", "launched", "led", "managed",
    "optimized", "reduced", "resolved", "spearheaded", "streamlined",
    "delivered", "automated", "architected", "deployed", "scaled",
]