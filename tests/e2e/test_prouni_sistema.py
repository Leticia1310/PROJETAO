from pathlib import Path
import threading
import time
from urllib.request import urlopen

from playwright.sync_api import Page, expect
import pytest

from backend.app import app

RAIZ = Path(__file__).resolve().parents[2]
EVIDENCIAS = Path(__file__).resolve().parent / "evidencias"
EVIDENCIAS.mkdir(parents=True, exist_ok=True)


def _achar_index() -> Path:
  for p in [RAIZ / "index.html", RAIZ / "frontend" / "index.html"]:
    if p.exists():
      return p
  encontrados = list(RAIZ.rglob("index.html"))
  if encontrados:
    return encontrados[0]
  pytest.skip("index.html não encontrado.")


@pytest.fixture(scope="module", autouse=True)
def subir_api():
  t = threading.Thread(
      target=lambda: app.run(
          host="127.0.0.1", port=5000, debug=False, use_reloader=False
      ),
      daemon=True,
  )
  t.start()
  for _ in range(30):
    try:
      with urlopen("http://127.0.0.1:5000/api/saude", timeout=1):
        break
    except Exception:
      time.sleep(0.2)


def _abrir_pagina(page: Page):
  url = _achar_index().as_uri()
  page.goto(url, wait_until="domcontentloaded")
  expect(page.locator("#iaCurso option")).not_to_have_count(1, timeout=5000)


def _preencher_valido(page: Page):
  page.select_option("#iaModalidade", "Presencial")
  page.select_option("#iaCurso", index=1)
  page.select_option("#iaTurno", "Noturno")
  page.select_option("#iaSexo", "F")
  page.select_option("#iaRaca", "Parda")
  page.select_option("#iaDeficiencia", "N")
  page.select_option("#iaUF", "PE")


def test_carregamento_pagina_inicial(page: Page):
  _abrir_pagina(page)
  assert "Prouni" in page.title()
  expect(page.locator("h1")).to_be_visible()
  page.screenshot(path=str(EVIDENCIAS / "ct20.png"))


def test_fluxo_completo_valido(page: Page):
  _abrir_pagina(page)
  _preencher_valido(page)
  page.locator("#aiButton").click()
  expect(page.locator("#aiResult")).to_contain_text("%", timeout=5000)
  page.screenshot(path=str(EVIDENCIAS / "ct21.png"))


def test_campo_vazio(page: Page):
  _abrir_pagina(page)
  page.locator("#aiButton").click()
  expect(page.locator("#aiButton")).to_be_enabled()
  page.screenshot(path=str(EVIDENCIAS / "ct22.png"))


def test_borda_ead_outros(page: Page):
  _abrir_pagina(page)
  _preencher_valido(page)
  page.select_option("#iaModalidade", "EAD")
  expect(page.locator("#iaTurno")).to_be_disabled()
  assert page.locator("#iaTurno").input_value() == "Curso a distância"
  if "Outros" in page.locator("#iaCurso option").all_inner_texts():
    page.select_option("#iaCurso", "Outros")
  page.locator("#aiButton").click()
  expect(page.locator("#aiResult")).to_contain_text("%", timeout=5000)
  page.screenshot(path=str(EVIDENCIAS / "ct23.png"))


def test_combinacao_invalida(page: Page):
  _abrir_pagina(page)
  page.select_option("#iaModalidade", "EAD")
  expect(page.locator("#iaTurno")).to_be_disabled()
  page.select_option("#iaModalidade", "Presencial")
  expect(page.locator("#iaTurno")).to_be_enabled()
  page.select_option("#iaTurno", "Noturno")
  page.locator("#aiButton").click()
  expect(page.locator("#aiButton")).to_be_enabled()
  texto_tela = page.locator("body").inner_text().lower()
  assert any(
      p in texto_tela
      for p in ("obrigatór", "preencha", "selecione", "erro", "todos os")
  )
  page.screenshot(path=str(EVIDENCIAS / "ct24.png"))