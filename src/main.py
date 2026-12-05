import requests

from config import MODEL_NAME, load_api_url, load_tls_verify, load_temperature, load_max_tokens


from llm import build_prompt, build_payload, send_request, process_response

import logging
import time

def configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s | %(message)s",
    )

def read_assignment():
    text = input("Cole o enunciado da atividade: ")
    return text.strip()

def run_assignment(text):
    """Executa o fluxo de análise do enunciado."""

    text = text.strip()

    if not text:
        logging.warning("Você precisa informar o enunciado da atividade.")
        return None

    try:
        api_url = load_api_url()
        verify_tls = load_tls_verify()
        temperature = load_temperature()
        max_tokens = load_max_tokens()

    except ValueError as error:
        logging.error("Erro de configuração: %s", error)
        return None

    prompt = build_prompt(text)

    payload = build_payload(
        prompt,
        MODEL_NAME,
        temperature,
        max_tokens,
    )

    if not verify_tls:
        logging.warning("Verificação do certificado HTTPS desativada.")

    logging.info("Enviando requisição ao LLM.")

    start_time = time.perf_counter()

    try:
        response = send_request(api_url, payload, verify_tls)

        logging.info("Status HTTP: %s", response.status_code)

        answer = process_response(response)

    except requests.exceptions.SSLError:
        logging.error("Falha na conexão segura HTTPS.")
        return None

    except requests.exceptions.Timeout:
        logging.error("O tempo de espera pela resposta foi excedido.")
        return None

    except requests.exceptions.ConnectionError:
        logging.error("Não foi possível estabelecer conexão com o serviço de IA.")
        return None

    except requests.exceptions.RequestException:
        logging.error("Não foi possível concluir a comunicação com o serviço de IA.")
        return None

    except ValueError as error:
        logging.error("Erro durante a execução: %s", error)
        return None

    finally:
        elapsed_time = time.perf_counter() - start_time
        logging.info("Tempo da integração: %.2f segundos.", elapsed_time)

    return answer
    
def show_answer(answer):
    print("\nAnálise do enunciado:")
    print(answer)

def main():
    configure_logging()

    text = read_assignment()
    answer = run_assignment(text)

    if answer is not None:
        show_answer(answer)


if __name__ == "__main__":
    main()