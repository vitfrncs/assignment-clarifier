import requests

from main import (
    MODEL_NAME,
    load_api_url,
    build_prompt,
    build_payload,
    send_request,
    process_response,
)

assignment = (
    "Em duplas, desenvolvam um programa em Python. "
    "Entreguem o código e um README. "
    "A interface gráfica é opcional."
)

def main(assignment):
    text = assignment

    if not text:
        print("Você precisa informar o enunciado da atividade.")
        return

    api_url = load_api_url()

    if not api_url:
        print("Configure a variável de ambiente LLM_URL antes de continuar.")
        return
    
    prompt = build_prompt(text)
    payload = build_payload(prompt, MODEL_NAME)

    print("Enviando enunciado de teste ao serviço:")

    try:
        response = send_request(api_url, payload)
        answer = process_response(response)
    except requests.exceptions.SSLError as error:
        print("Falha na conexão segura HTTPS com o serviço de IA.")
        print(f"Detalhe técnico: {error}")
        return
    except requests.exceptions.Timeout:
        print("O tempo de espera pela conexão ou resposta foi excedido.")
        return
    except requests.exceptions.ConnectionError:
        print("Não foi possível estabelecer conexão com o serviço de IA.")
        return
    except requests.exceptions.RequestException as error:
        print(f"Falha na requisição: {type(error).__name__}.")
        return
    except ValueError as error:
        print(f"Não foi possível processar a resposta: {error}")
        return

    print ("\n\nAnálise do enunciado:")
    print(answer)

if __name__ == "__main__":
    main(assignment)