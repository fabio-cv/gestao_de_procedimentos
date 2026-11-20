import secrets
from enum import Enum
from datetime import date


_CODIGOS_TIPO_PROCEDIMENTO = {
    "Concurso Público": "CP",
    "Concurso Restrito": "CR",
    "Ajuste Direto": "AD",
}


def padronizar_codigo_procedimento(tipo_procedimento: str | Enum) -> str:
    
    tipo = (
        tipo_procedimento.value
        if isinstance(tipo_procedimento, Enum)
        else tipo_procedimento
    )

    try:
        codigo_tipo = _CODIGOS_TIPO_PROCEDIMENTO[tipo]
    except (KeyError, TypeError):
        raise ValueError(f"Tipo de procedimento inválido: {tipo!r}") from None

    ano_atual = date.today().year
    numero = secrets.randbelow(999) + 1 
    return f"{codigo_tipo}-{ano_atual % 100:02d}-{numero}"
