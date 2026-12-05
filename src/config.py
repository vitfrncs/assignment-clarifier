import os
from urllib.parse import urlparse


MODEL_NAME = "qwen3.5:9b-q4_K_M"

def load_temperature():
    """Carrega e valida a temperatura do modelo."""

    try:
        temperature = float(os.getenv("LLM_TEMPERATURE", "0.2"))
    except ValueError:
        raise ValueError("LLM_TEMPERATURE deve ser um número.")

    if not 0 <= temperature <= 1:
        raise ValueError("LLM_TEMPERATURE deve estar entre 0 e 1.")

    return temperature


def load_max_tokens():
    """Carrega e valida o limite de tokens da geração."""

    try:
        max_tokens = int(os.getenv("LLM_MAX_TOKENS", "4096"))
    except ValueError:
        raise ValueError("LLM_MAX_TOKENS deve ser um número inteiro.")

    if max_tokens <= 0:
        raise ValueError("LLM_MAX_TOKENS deve ser maior que zero.")

    return max_tokens

def load_api_url():
    """Carrega e valida o endereço da API."""

    url = os.getenv("LLM_URL", "").strip()

    if not url:
        raise ValueError(
            "Configure a variável de ambiente LLM_URL."
        )

    parsed_url = urlparse(url)

    if parsed_url.scheme not in ("http", "https") or not parsed_url.hostname:
        raise ValueError(
            "LLM_URL deve conter um endereço HTTP ou HTTPS válido."
        )

    if not parsed_url.path.endswith("/v1/chat/completions"):
        raise ValueError(
            "LLM_URL deve terminar com /v1/chat/completions."
        )

    return url


def load_tls_verify():
    """Carrega a configuração de verificação HTTPS."""

    value = os.getenv("LLM_VERIFY_TLS", "true").strip().lower()

    if value not in ("true", "false"):
        raise ValueError(
            "LLM_VERIFY_TLS deve ser 'true' ou 'false'."
        )

    return value == "true"