import unittest
from flask import Flask
from mudanca import configurar


class Mudanca(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        configurar(app)
        app.add_url_rule("/", "pagina", lambda: "antiga", methods=["GET", "POST"])
        self.c = app.test_client()
        self.base = "https://provao.onrender.com"

    def test_links_fechados_sem_parametros(self):
        for metodo in (self.c.get, self.c.head):
            for origem, destino in (("/", "/"), ("/links", "/monitoria#contatos"),
                                    ("/formulario", "/formulario"), ("/visualizador_pdf/", "/estudar/edital")):
                r = metodo(origem + "?nota=123&next=https://outro.invalid", base_url=self.base)
                self.assertEqual(r.status_code, 301)
                self.assertEqual(r.location, "https://mp-dois.onrender.com" + destino)
                self.assertNotIn("X-Robots-Tag", r.headers)

    def test_dominio_publicado_nesta_conta(self):
        self.base = "https://meuprovao.onrender.com"
        self.test_links_fechados_sem_parametros()
        self.assertIn("Allow: /", self.c.get("/robots.txt", base_url=self.base).text)

    def test_nao_interfere(self):
        self.assertEqual(self.c.post("/", base_url=self.base).text, "antiga")
        for site in ("http://localhost", "https://mp-dois.onrender.com", self.base + ".invalid"):
            self.assertEqual(self.c.get("/", base_url=site).text, "antiga")
        for caminho in ("/inexistente", "/search_supabase", "/static/sem-arquivo"):
            self.assertEqual(self.c.get(caminho, base_url=self.base).status_code, 404)
        self.assertIn("Allow: /", self.c.get("/robots.txt", base_url=self.base).text)
