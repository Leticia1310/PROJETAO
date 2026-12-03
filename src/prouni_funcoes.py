import pandas as pd

COLUNAS_REMOVER_PADRAO = [
    "ANO_CONCESSAO_BOLSA",
    "CPF_BENEFICIARIO_BOLSA",
    "DT_NASCIMENTO_BENEFICIARIO",
    "CODIGO_EMEC_IES_BOLSA",
    "MUNICIPIO_BENEFICIARIO_BOLSA",
]

MAPA_ALVO = {
    "BOLSA INTEGRAL": 1,
    "INTEGRAL": 1,
    "BOLSA PARCIAL 50%": 0,
    "PARCIAL": 0,
}

CAMPOS_OBRIGATORIOS_PADRAO = [
    "MODALIDADE_ENSINO_BOLSA",
    "NOME_CURSO_BOLSA",
    "NOME_TURNO_CURSO_BOLSA",
    "SEXO_BENEFICIARIO_BOLSA",
    "RACA_BENEFICIARIO_BOLSA",
    "BENEFICIARIO_DEFICIENTE_FISICO",
    "SIGLA_UF_BENEFICIARIO_BOLSA",
]


def remover_duplicatas_e_colunas(
    df: pd.DataFrame, colunas_remover: list[str] | None = None
) -> pd.DataFrame:
  if not isinstance(df, pd.DataFrame):
    raise TypeError("Entrada deve ser um pandas DataFrame.")
  if df.empty:
    raise ValueError("DataFrame não pode estar vazio.")

  remover = (
      COLUNAS_REMOVER_PADRAO if colunas_remover is None else colunas_remover
  )
  resultado = df.drop_duplicates().reset_index(drop=True)
  colunas_presentes = [col for col in remover if col in resultado.columns]
  return resultado.drop(columns=colunas_presentes)


def mapear_alvo_binario(valor: str) -> int:
  if not isinstance(valor, str):
    raise ValueError("Valor de TIPO_BOLSA deve ser texto.")

  limpo = valor.strip().upper()
  if not limpo:
    raise ValueError("Valor de TIPO_BOLSA não pode ser vazio ou só espaços.")

  if limpo not in MAPA_ALVO:
    raise ValueError(f"Categoria de bolsa desconhecida: {valor}")

  return MAPA_ALVO[limpo]


def validar_dados_entrada(
    dados: dict, campos_obrigatorios: list[str] | None = None
) -> bool:
  if not isinstance(dados, dict):
    raise TypeError("Dados de entrada devem ser um dicionário.")

  obrigatorios = (
      CAMPOS_OBRIGATORIOS_PADRAO
      if campos_obrigatorios is None
      else campos_obrigatorios
  )

  for campo in obrigatorios:
    if campo not in dados:
      raise ValueError(f"Campo obrigatório ausente: {campo}")
    valor = dados[campo]
    if valor is None or (isinstance(valor, str) and not valor.strip()):
      raise ValueError(
          f"Campo '{campo}' não pode ser vazio ou conter apenas espaços."
      )

  if len(dados) < len(obrigatorios):
    raise ValueError("Quantidade de campos menor que o mínimo obrigatório.")

  modalidade = str(dados.get("MODALIDADE_ENSINO_BOLSA", "")).strip().lower()
  turno = str(dados.get("NOME_TURNO_CURSO_BOLSA", "")).strip().lower()

  if (
      modalidade in ("ead", "educação a distância (ead)")
      and turno != "curso a distância"
      and turno != "a distância (ead)"
  ):
    raise ValueError("Modalidade EAD exige turno a distância.")
  if modalidade == "presencial" and turno in (
      "curso a distância",
      "a distância (ead)",
  ):
    raise ValueError("Modalidade Presencial não aceita turno a distância.")

  return True

def formatar_resultado_predicao(
    predicao: int, prob_integral: float, prob_parcial: float
) -> str:
  if predicao not in (0, 1):
    raise ValueError("Predição deve ser 0 ou 1.")
  for nome, prob in (
      ("prob_integral", prob_integral),
      ("prob_parcial", prob_parcial),
  ):
    if not (0.0 <= prob <= 1.0):
      raise ValueError(f"{nome} fora da faixa válida [0.0, 1.0]: {prob}")
  if abs((prob_integral + prob_parcial) - 1.0) > 1e-6:
    raise ValueError("A soma das probabilidades deve ser igual a 1.0.")

  rotulo = "Bolsa Integral" if predicao == 1 else "Bolsa Parcial"
  prob_principal = prob_integral if predicao == 1 else prob_parcial
  percentual = f"{prob_principal * 100:.1f}".replace(".", ",")
  return f"{rotulo} ({percentual}%)"