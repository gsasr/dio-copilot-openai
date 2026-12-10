"""Demonstra decisões de aplicação com respostas sintéticas de Chat Completions."""

from dataclasses import dataclass


@dataclass
class Caso:
    nome: str
    status: int
    resposta: dict
    esperado: str


def classificar(status, resposta):
    """Classifica uma resposta HTTP já decodificada, sem chamadas externas."""
    if status == 400 and (resposta.get("error") or {}).get("code") == "content_filter":
        return "entrada_bloqueada"
    if status == 429:
        return "limite_de_requisicoes"
    if status != 200:
        return "erro_http"

    opcoes = resposta.get("choices")
    if not opcoes:
        return "resposta_sem_opcoes"

    motivos = {opcao.get("finish_reason") for opcao in opcoes}
    if "content_filter" in motivos:
        return "saida_filtrada"
    if any((opcao.get("message") or {}).get("refusal") for opcao in opcoes):
        return "recusa_do_modelo"
    if "length" in motivos:
        return "resposta_incompleta"
    if motivos == {"stop"}:
        return "resposta_concluida"
    return "revisar_resposta"


CASOS = (
    Caso(
        "Resposta comum", 200,
        {"choices": [{"finish_reason": "stop", "message": {"content": "Convite de exemplo"}}]},
        "resposta_concluida",
    ),
    Caso(
        "Filtro na entrada", 400,
        {"error": {"code": "content_filter"}},
        "entrada_bloqueada",
    ),
    Caso(
        "Filtro na saída com trecho parcial", 200,
        {"choices": [{
            "finish_reason": "content_filter",
            "message": {"content": "[trecho fictício omitido]"},
        }]},
        "saida_filtrada",
    ),
    Caso(
        "Recusa explícita na resposta", 200,
        {"choices": [{"finish_reason": "stop", "message": {"refusal": "Pedido recusado"}}]},
        "recusa_do_modelo",
    ),
    Caso(
        "Limite de comprimento", 200,
        {"choices": [{"finish_reason": "length", "message": {"content": "Começo do convite"}}]},
        "resposta_incompleta",
    ),
    Caso(
        "Requisição inválida", 400,
        {"error": {"code": "invalid_request_error"}},
        "erro_http",
    ),
    Caso("Limite de requisições", 429, {"error": {"code": "rate_limit_exceeded"}}, "limite_de_requisicoes"),
    Caso("Resposta sem opções", 200, {"choices": []}, "resposta_sem_opcoes"),
)


def main():
    for caso in CASOS:
        resultado = classificar(caso.status, caso.resposta)
        if resultado != caso.esperado:
            raise SystemExit(f"{caso.nome}: esperado {caso.esperado}, recebido {resultado}")
        print(f"{caso.nome}: {resultado}")
    print(f"{len(CASOS)}/{len(CASOS)} casos passaram.")


if __name__ == "__main__":
    main()
