from main import extract_answer


def test_extract_answer_valid_response():
    data = {
        "choices": [
            {
                "message": {
                    "role": "assistant",
                    "content": "  Objetivo: entregar um relatório.  ",
                }
            }
        ]
    }

    answer = extract_answer(data)

    assert answer == "Objetivo: entregar um relatório."
    print("Passou: extração de texto válido e remoção de espaços")


def test_extract_answer_invalid_responses():
    cases = [
        ("Resposta em lista", []),
        ("Choices ausente", {}),
        ("Choices com tipo incorreto", {"choices": "texto"}),
        ("Choices vazio", {"choices": []}),
        ("Primeira resposta inválida", {"choices": [123]}),
        ("Mensagem ausente", {"choices": [{}]}),
        (
            "Mensagem com tipo incorreto",
            {"choices": [{"message": "texto"}]},
        ),
        (
            "Conteúdo ausente",
            {"choices": [{"message": {}}]},
        ),
        (
            "Conteúdo numérico",
            {"choices": [{"message": {"content": 123}}]},
        ),
        (
            "Conteúdo vazio",
            {"choices": [{"message": {"content": ""}}]},
        ),
        (
            "Conteúdo com espaços",
            {"choices": [{"message": {"content": "   "}}]},
        ),
    ]

    for description, data in cases:
        try:
            extract_answer(data)
        except ValueError:
            print(f"Passou: {description}")
        else:
            raise AssertionError(
                f"Era esperado um ValueError: {description}"
            )


if __name__ == "__main__":
    test_extract_answer_valid_response()
    test_extract_answer_invalid_responses()

    print("\nTodos os testes de extração passaram.")