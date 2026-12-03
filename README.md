# Projeto de Teste de Software — Previsão ProUni (IA & Data Science)

Suíte de testes automatizados para o projeto de previsão de bolsas do ProUni, cobrindo funções de dados/modelo, rotas da API Flask e fluxo de ponta a ponta na interface web com Playwright.

> **Importante:** Execute todos os comandos abaixo a partir da **pasta raiz do projeto** (onde estão este `README.md` e a pasta `tests/`).

## Pré-requisitos e Ambiente

* **Python:** 3.12 (no Windows, os comandos abaixo utilizam `py -3.12`; em Linux/macOS ou ambientes virtuais ativados, utilize `python` ou `pytest` diretamente).
* **Navegador do Playwright:** necessário instalar o binário do Chromium antes da primeira execução dos testes de sistema.

## Instalação das Dependências

No terminal, dentro da pasta raiz do projeto, instale os pacotes necessários:

```bash
py -3.12 -m pip install -U pip
py -3.12 -m pip install pytest pytest-cov pandas joblib Flask scikit-learn playwright pytest-playwright
```

Em seguida, instale o navegador usado pelo Playwright:

```bash
py -3.12 -m playwright install chromium
```

## Estrutura da Suíte de Testes

* `tests/unit/` — Testes unitários (`CT01`–`CT15`).
* `tests/integration/` — Testes de integração de modelo, pré-processamento e endpoints Flask (`CT16`–`CT21`).
* `tests/e2e/` — Testes de sistema / ponta a ponta com Playwright (`CT22`–`CT26`), incluindo evidências em `tests/e2e/evidencias/` (ou pasta equivalente configurada no teste).

## Como Executar Cada Nível de Teste

### 1. Testes Unitários
```bash
py -3.12 -m pytest tests/unit -v
```

### 2. Testes de Integração
```bash
py -3.12 -m pytest tests/integration -v
```

### 3. Testes de Sistema (E2E com Playwright)
```bash
py -3.12 -m pytest tests/e2e -v
```

### Rodar Todos os Testes Juntos
```bash
py -3.12 -m pytest -v
```

## Relatório de Cobertura (`pytest-cov`)

Para gerar o relatório de cobertura no terminal e em HTML (abra o arquivo `htmlcov/index.html` no navegador para visualizar):

```bash
py -3.12 -m pytest tests/unit --cov=src --cov=backend --cov-report=term-missing --cov-report=html
```