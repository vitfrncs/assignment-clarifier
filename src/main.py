import requests

from config import MODEL_NAME, load_api_url, load_tls_verify, load_temperature, load_max_tokens



from llm import build_prompt, build_payload, send_request, process_response


def read_assignment():
    text = input("Cole o enunciado da atividade: ")
    return text.strip()

def run_assignment(text):
    """Executa o fluxo de análise do enunciado."""
    text = text.strip()

    if not text:
        print("Você precisa informar o enunciado da atividade.")
        return

    try:
        api_url = load_api_url()
        verify_tls = load_tls_verify()
        temperature = load_temperature()
        max_tokens = load_max_tokens()

    except ValueError as error:
        print(f"Erro de configuração: {error}")
        return None

    if not api_url:
        print("Configure a variável de ambiente LLM_URL antes de continuar.")
        return
    
    prompt = build_prompt(text)
    payload = build_payload(prompt, MODEL_NAME, temperature, max_tokens)

    try:
        response = send_request(api_url, payload, verify_tls)
        answer = process_response(response)

    except requests.exceptions.SSLError:
        print("Falha na conexão segura HTTPS com o serviço de IA.")
        return

    except requests.exceptions.Timeout:
        print("O tempo de espera pela resposta foi excedido.")
        return

    except requests.exceptions.ConnectionError:
        print("Não foi possível estabelecer conexão com o serviço de IA.")
        return

    except requests.exceptions.RequestException:
        print("Não foi possível concluir a comunicação com o serviço de IA.")
        return

    except ValueError as error:
        print(f"Erro durante a execução: {error}")
        return None

    return answer
    
def show_answer(answer):
    print("\nAnálise do enunciado:")
    print(answer)

def main():
    text = read_assignment()
    answer = run_assignment(text)

    if answer is not None:
        show_answer(answer)


if __name__ == "__main__":
    main()