import pandas as pd
import pytest


@pytest.fixture
def df_exemplo() -> pd.DataFrame:
  return pd.DataFrame({
      "CPF_BENEFICIARIO_BOLSA": ["111", "111", "222"],
      "NOME_CURSO_BOLSA": ["Direito", "Direito", "Biomedicina"],
      "TIPO_BOLSA": [
          "BOLSA INTEGRAL",
          "BOLSA INTEGRAL",
          "BOLSA PARCIAL 50%",
      ],
  })


@pytest.fixture
def perfil_valido() -> dict:
  return {
      "MODALIDADE_ENSINO_BOLSA": "EAD",
      "NOME_CURSO_BOLSA": "Biomedicina",
      "NOME_TURNO_CURSO_BOLSA": "Curso a distância",
      "SEXO_BENEFICIARIO_BOLSA": "M",
      "RACA_BENEFICIARIO_BOLSA": "Preta",
      "BENEFICIARIO_DEFICIENTE_FISICO": "S",
      "SIGLA_UF_BENEFICIARIO_BOLSA": "RJ",
  }