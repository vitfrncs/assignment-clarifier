import requests
from main import run_assignment, show_answer

assignment = (
    "Em duplas, desenvolvam um programa em Python. "
    "Entreguem o código e um README. "
    "A interface gráfica é opcional."
)

if __name__ == "__main__":
    answer = run_assignment(assignment)

    if answer is not None:
        show_answer(answer)