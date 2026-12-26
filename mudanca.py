"""Endereços públicos do Meu Provão. Nenhuma alteração em POST, APIs ou outras instalações."""
from flask import Response, redirect, request

DESTINO = "https://mp-dois.onrender.com"
DOMINIOS_ANTIGOS = {"provao.onrender.com", "meuprovao.onrender.com"}
PAGINAS = {
    "/": "/",
    "/links": "/monitoria#contatos",
    "/visualizador_pdf": "/estudar/edital",
    "/formulario": "/formulario",
}


def configurar(app):
    @app.before_request
    def mudou_de_endereco():
        if request.method not in ("GET", "HEAD") or request.host.lower().split(":")[0] not in DOMINIOS_ANTIGOS:
            return None
        # Deixe os buscadores lerem o 301. Não propague filtros nem dados do formulário.
        if request.path == "/robots.txt":
            return Response("User-agent: *\nAllow: /\n", mimetype="text/plain")
        destino = PAGINAS.get(request.path.rstrip("/") or "/")
        if destino is not None:
            resposta = redirect(DESTINO + destino, 301)
            resposta.headers["Cache-Control"] = "public, max-age=3600"
            resposta.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
            return resposta
