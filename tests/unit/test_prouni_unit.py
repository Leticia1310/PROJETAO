from unittest.mock import patch
import pandas as pd
import pytest
from src.prouni_funcoes import (
    formatar_resultado_predicao,
    mapear_alvo_binario,
    remover_duplicatas_e_colunas,
    validar_dados_entrada,
)


def test_remover_duplicatas_e_colunas_ok(df_exemplo):  
  
  colunas_remover = ["CPF_BENEFICIARIO_BOLSA"]

 
  res = remover_duplicatas_e_colunas(df_exemplo, colunas_remover)

 
  assert len(res) == 2, "Deveria manter 2 linhas únicas."
  assert (
      "CPF_BENEFICIARIO_BOLSA" not in res.columns
  ), "Deveria remover a coluna de CPF."


def test_remover_duplicatas_vazio_erro():  
  
  with pytest.raises(ValueError, match="vazio"):
    remover_duplicatas_e_colunas(pd.DataFrame())


def test_remover_duplicatas_nao_dataframe_erro():  
  
  with pytest.raises(TypeError, match="DataFrame"):
    remover_duplicatas_e_colunas({"a": 1})  


@pytest.mark.parametrize(
    "entrada, esperado",
    [
        ("BOLSA INTEGRAL", 1),  
        ("integral", 1),  
        ("BOLSA PARCIAL 50%", 0),  
        ("parcial", 0),  
    ],
)
def test_mapear_alvo_binario_ok(entrada, esperado):
 
  res = mapear_alvo_binario(entrada)

 
  assert res == esperado, f"Esperado {esperado} para '{entrada}'."


@pytest.mark.parametrize("entrada", ["", "   ", "ISENTA"])  
def test_mapear_alvo_binario_invalido(entrada):
  
  with pytest.raises(ValueError):
    mapear_alvo_binario(entrada)


def test_validar_dados_entrada_ok(perfil_valido):  
  
  ok = validar_dados_entrada(perfil_valido)

  
  assert ok is True, "Perfil válido deveria passar na validação."


def test_validar_dados_entrada_campo_ausente(perfil_valido):  
  
  dados = dict(perfil_valido)
  dados.pop("SIGLA_UF_BENEFICIARIO_BOLSA")

  
  with pytest.raises(ValueError, match="ausente"):
    validar_dados_entrada(dados)


@pytest.mark.parametrize("vazio", ["", "   "])  
def test_validar_dados_entrada_valor_vazio(perfil_valido, vazio):
 
  dados = dict(perfil_valido)
  dados["NOME_CURSO_BOLSA"] = vazio

  
  with pytest.raises(ValueError):
    validar_dados_entrada(dados)


def test_validar_dados_entrada_combinacao_invalida(perfil_valido):  
  
  dados = dict(perfil_valido)
  dados["NOME_TURNO_CURSO_BOLSA"] = "Noturno"

  
  with pytest.raises(ValueError, match="EAD"):
    validar_dados_entrada(dados)


@pytest.mark.parametrize(
    "pred, p_int, p_par, esperado",
    [
        (1, 0.0, 1.0, "Bolsa Integral (0,0%)"),
        (0, 0.0, 1.0, "Bolsa Parcial (100,0%)"),
        (1, 0.5, 0.5, "Bolsa Integral (50,0%)"),
    ],
)
def test_formatar_resultado_predicao_avl(pred, p_int, p_par, esperado):
  
  texto = formatar_resultado_predicao(pred, p_int, p_par)

  
  assert texto == esperado, f"Esperado '{esperado}', veio '{texto}'."


def test_formatar_resultado_predicao_erro():  
  
  with pytest.raises(ValueError):
    formatar_resultado_predicao(1, -0.1, 1.1)


def test_formatar_resultado_com_mock(): 
 
  with patch("src.prouni_funcoes.mapear_alvo_binario", return_value=1) as m:
    classe = m("BOLSA INTEGRAL")

    
    texto = formatar_resultado_predicao(classe, 0.85, 0.15)

    
    m.assert_called_once_with("BOLSA INTEGRAL")
    assert texto == "Bolsa Integral (85,0%)", "Formatação deveria exibir 85,0%."