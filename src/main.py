import requests

from config import MODEL_NAME, load_api_url



from llm import build_prompt, build_payload, send_request, process_response


def read_assignment():
    text = input("Cole o enunciado da atividade: ")
    return text.strip()


def main():
    text = read_assignment()

    if not text:
        print("Você precisa informar o enunciado da atividade.")
        return

    api_url = load_api_url()

    if not api_url:
        print("Configure a variável de ambiente LLM_URL antes de continuar.")
        return
    
    prompt = build_prompt(text)
    payload = build_payload(prompt, MODEL_NAME)

    try:
        response = send_request(api_url, payload)
        answer = process_response(response)
    except requests.exceptions.RequestException:
        print ("Não foi possível concluir a comunicação com o serviço de IA")
        return
    except ValueError as error:
        print(f"Não foi possível processar a resposta: {error}")
        return

    print ("\n\nAnálise do enunciado:")
    print(answer)


if __name__ == "__main__":
    main()