import json
from pathlib import Path

import pandas as pd
import pytest

from backend.app import CAMPOS_MODELO, MAPA_CAMPOS, OPCOES, app, modelo
from src.prouni_funcoes import remover_duplicatas_e_colunas

CAMINHO_OPCOES = Path("backend") / "opcoes.json"


@pytest.fixture(scope="module")
def cliente_flask():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


@pytest.fixture(scope="module")
def dados_opcoes():
    with open(CAMINHO_OPCOES, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def payload_valido(dados_opcoes):
    
    campos = dados_opcoes["campos"]

    assert "Presencial" in campos["MODALIDADE_ENSINO_BOLSA"]["opcoes"]
    assert "Análise E Desenvolvimento De Sistemas" in campos["NOME_CURSO_BOLSA"]["opcoes"]
    assert "Noturno" in campos["NOME_TURNO_CURSO_BOLSA"]["opcoes"]
    assert "PE" in campos["SIGLA_UF_BENEFICIARIO_BOLSA"]["opcoes"]

    valores_por_coluna = {
        "MODALIDADE_ENSINO_BOLSA": "Presencial",
        "NOME_CURSO_BOLSA": "Análise E Desenvolvimento De Sistemas",
        "NOME_TURNO_CURSO_BOLSA": "Noturno",
        "SEXO_BENEFICIARIO_BOLSA": campos["SEXO_BENEFICIARIO_BOLSA"]["opcoes"][0],
        "RACA_BENEFICIARIO_BOLSA": (
            "Parda"
            if "Parda" in campos["RACA_BENEFICIARIO_BOLSA"]["opcoes"]
            else campos["RACA_BENEFICIARIO_BOLSA"]["opcoes"][0]
        ),
        "BENEFICIARIO_DEFICIENTE_FISICO": campos["BENEFICIARIO_DEFICIENTE_FISICO"]["opcoes"][0],
        "SIGLA_UF_BENEFICIARIO_BOLSA": "PE",
    }

    return {
        chave_json: valores_por_coluna[coluna]
        for chave_json, coluna in MAPA_CAMPOS.items()
    }


def test_modelo_carregado_e_propriedades_inferencia(payload_valido, dados_opcoes):
    
    linha = {
        coluna: payload_valido[chave_json]
        for chave_json, coluna in MAPA_CAMPOS.items()
    }
    quadro = pd.DataFrame([linha])

    
    pred_1 = modelo.predict(quadro)
    pred_2 = modelo.predict(quadro)
    probs = modelo.predict_proba(quadro)[0]

    
    assert len(pred_1) == 1
    assert pred_1.tolist() == pred_2.tolist()
    classes_validas = set(dados_opcoes["classes"])
    assert set(str(c) for c in modelo.classes_) == classes_validas
    assert str(pred_1[0]) in classes_validas
    assert all(0.0 <= float(p) <= 1.0 for p in probs)
    assert sum(probs) == pytest.approx(1.0, abs=1e-5)


def test_pipeline_preprocessamento_e_modelo(payload_valido):
   
    linha_base = {
        coluna: payload_valido[chave_json]
        for chave_json, coluna in MAPA_CAMPOS.items()
    }
    linha_base["CPF_BENEFICIARIO_BOLSA"] = "12345678901"
    df_bruto = pd.DataFrame([linha_base, dict(linha_base)])

  
    df_limpo = remover_duplicatas_e_colunas(df_bruto, ["CPF_BENEFICIARIO_BOLSA"])
    probs = modelo.predict_proba(df_limpo)

   
    assert len(df_limpo) == 1
    assert "CPF_BENEFICIARIO_BOLSA" not in df_limpo.columns
    assert probs.shape == (1, len(modelo.classes_))
    assert sum(probs[0]) == pytest.approx(1.0, abs=1e-5)


def test_rotas_saude_e_opcoes_retornam_200(cliente_flask, dados_opcoes):
    
    resp_saude = cliente_flask.get("/api/saude")
    corpo_saude = resp_saude.get_json()

    resp_opcoes = cliente_flask.get("/api/opcoes")
    corpo_opcoes = resp_opcoes.get_json()

    
    assert resp_saude.status_code == 200
    assert corpo_saude["status"] == "ok"
    assert corpo_saude["classes"] == dados_opcoes["classes"]

    assert resp_opcoes.status_code == 200
    assert corpo_opcoes["variavel_alvo"] == dados_opcoes["variavel_alvo"]
    assert set(corpo_opcoes["campos"].keys()) == set(MAPA_CAMPOS.values())


def test_rota_analisar_perfil_valida_retorna_200(cliente_flask, payload_valido, dados_opcoes):
    
    resp = cliente_flask.post("/api/analisar-perfil", json=payload_valido)
    corpo = resp.get_json()

    
    assert resp.status_code == 200
    for chave in ("titulo", "predicao", "probabilidades", "resumo", "indicadores", "observacao"):
        assert chave in corpo
    assert corpo["predicao"] in dados_opcoes["classes"]
    assert set(corpo["probabilidades"].keys()) == set(dados_opcoes["classes"])
    soma_pct = sum(corpo["probabilidades"].values())
    assert soma_pct == pytest.approx(100.0, abs=0.5)


def test_rota_analisar_perfil_campo_faltando_retorna_400(cliente_flask, payload_valido):
    
    payload_incompleto = dict(payload_valido)
    payload_incompleto.pop("nomeCurso")

    
    resp = cliente_flask.post("/api/analisar-perfil", json=payload_incompleto)
    corpo = resp.get_json()

    
    assert resp.status_code == 400
    assert "erro" in corpo


def test_rota_analisar_perfil_valor_invalido_e_combinacao_retorna_400(cliente_flask, payload_valido):
    
    payload_valor_invalido = dict(payload_valido)
    payload_valor_invalido["ufBeneficiario"] = "XX"

    
    payload_combo_invalida = dict(payload_valido)
    payload_combo_invalida["modalidadeEnsino"] = "EAD"
    payload_combo_invalida["turnoCurso"] = "Noturno"

   
    resp_1 = cliente_flask.post("/api/analisar-perfil", json=payload_valor_invalido)
    resp_2 = cliente_flask.post("/api/analisar-perfil", json=payload_combo_invalida)

    
    assert resp_1.status_code == 400
    assert "erro" in resp_1.get_json()
    assert resp_2.status_code == 400
    assert "erro" in resp_2.get_json()