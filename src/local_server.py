import os
import json

from http.server import BaseHTTPRequestHandler, HTTPServer


SIMULATED_STATUS = int(os.getenv("SIMULATED_STATUS", "200"))


class TestHandler(BaseHTTPRequestHandler):

    def do_POST(self):

        if self.path != "/v1/chat/completions":
            self.send_error(404, "Rota inexistente")
            return

        if SIMULATED_STATUS != 200:
            self.send_error(SIMULATED_STATUS)
            return

        content_length = int(
            self.headers.get("Content-Length", "0")
        )

        self.rfile.read(content_length)

        response_data = {
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": (
                            "[SIMULAÇÃO — SEM LLM] "
                            "O servidor recebeu uma requisição. "
                            "Esta resposta é fixa e não analisa o enunciado."
                        ),
                    }
                }
            ]
        }

        response_body = json.dumps(
            response_data, ensure_ascii=False
        ).encode("utf-8")

        self.send_response(200)
        self.send_header(
            "Content-Type", "application/json; charset=utf-8"
        )
        self.send_header(
            "Content-Length", str(len(response_body))
        )
        self.end_headers()
        self.wfile.write(response_body)


if __name__ == "__main__":

    server = HTTPServer(
        ("127.0.0.1", 8765), TestHandler
    )

    print("Servidor de teste em http://127.0.0.1:8765")
    print(f"Status HTTP simulado: {SIMULATED_STATUS}")
    print("Para encerrar, pressione Ctrl+C.")

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        print("\nServidor encerrado.")

    finally:
        server.server_close()