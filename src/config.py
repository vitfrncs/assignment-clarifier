import os

MODEL_NAME = "qwen3.5:9b-q4_K_M"

def load_api_url():
    url = os.getenv("LLM_URL", "").strip()
    return url

def load_tls_verify():
    """Lê se o certificado HTTPS deve ser verificado."""
    value = os.getenv("LLM_VERIFY_TLS", "true").strip().lower()

    if value not in ("true", "false"):
        raise ValueError(
            "A variável LLM_VERIFY_TLS deve ser 'true' ou 'false'."
        )

    return value == "true"