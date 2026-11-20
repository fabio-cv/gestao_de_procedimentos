from urllib.parse import unquote, urlsplit


def validar_caminho_anexo(valor: str) -> str:
    caminho = valor.strip()
    if not caminho:
        raise ValueError("O caminho do anexo não pode estar vazio.")

    # The field stores application paths, not external URLs.
    analisado = urlsplit(caminho)
    if analisado.scheme or analisado.netloc or analisado.query or analisado.fragment:
        raise ValueError("Use um caminho interno para o anexo, sem domínio ou URL externa.")

    caminho_decodificado = caminho
    for _ in range(3):
        descodificado = unquote(caminho_decodificado)
        if descodificado == caminho_decodificado:
            break
        caminho_decodificado = descodificado

    segmentos = caminho_decodificado.replace("\\", "/").split("/")
    if ".." in segmentos or "\x00" in caminho_decodificado or "\\" in caminho:
        raise ValueError("O caminho do anexo não pode conter travessia de diretórios.")

    return caminho
