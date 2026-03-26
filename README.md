# PKM Trade Monitor

Sistema em **Python** para monitorar oportunidades reais de compra de cartas Pokémon entre **Liga Pokémon** e **MYP Cards**, comparando sempre o **menor preço válido** para a mesma carta, idioma e condição.

## 1) Resumo executivo

A solução implementa um backend robusto em lote com:
- Leitura de cartas ativas no Google Sheets (A-D).
- Busca em dois marketplaces via conectores independentes.
- Matching por nome + idioma + condição (+ número/edição quando disponível).
- Exclusão de anúncios incompatíveis (lote, deck, proxy, sleeves etc.).
- Cálculo do menor preço válido por marketplace.
- Detecção de oportunidade (`MYP < Liga`) com threshold configurável.
- Escrita dos resultados no Google Sheets (E-N), histórico e log de execução.
- Agendamento automático 2x/dia (APScheduler e opção GitHub Actions).

## 2) Arquitetura escolhida

### Decisão
**Backend Python + Google Sheets como cliente operacional**.

### Justificativa
- Scraping com Apps Script puro é frágil e limitado para parser defensivo + retry + rate limit.
- Python oferece ecossistema ideal (`httpx`, `BeautifulSoup`, `tenacity`, `pytest`, `pydantic`).
- Execução em lote 2x/dia mais estável em scheduler dedicado.
- Fácil evolução para API/admin (FastAPI) e observabilidade.

## 3) Estrutura de pastas

```text
src/pkm_trade/
  api/
  config/
  connectors/
    base.py
    liga_pokemon.py
    myp_cards.py
  logging_utils/
  matching/
  models/
  parsers/
  scheduler/
  services/
    monitor.py
    opportunity_detection.py
    price_comparison.py
    sheet_sync.py
  utils/
tests/
  fixtures/
  integration/
  unit/
examples/
scripts/
.github/workflows/
```

## 4) Configuração

Crie `.env`:

```env
GOOGLE_SHEET_ID=SEU_ID
GOOGLE_CREDENTIALS_PATH=credentials/service_account.json
GOOGLE_MONITOR_SHEET=monitoramento
GOOGLE_HISTORY_SHEET=historico
GOOGLE_LOGS_SHEET=execucoes

LIGA_SEARCH_URL=https://www.ligapokemon.com.br/?view=cards/search
MYP_SEARCH_URL=https://mypcards.com/search

MINIMUM_DISCOUNT_PCT=0
RUN_HOURS_UTC=03,15
REQUEST_TIMEOUT_SECONDS=20
RATE_LIMIT_PER_SECOND=1.5
CACHE_TTL_SECONDS=300
```

## 5) Instalação

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## 6) Google Sheets

### Aba `monitoramento`
Entradas:
- A: NOME DA CARTA
- B: IDIOMA
- C: CONDIÇÃO
- D: ATIVAR MONITORAMENTO? (SIM/NÃO)

Saídas:
- E: MENOR PREÇO LIGA
- F: MENOR PREÇO MYP
- G: DIFERENÇA EM R$
- H: DIFERENÇA EM %
- I: OPORTUNIDADE?
- J: MELHOR ORIGEM
- K: STATUS
- L: URL MENOR PREÇO LIGA
- M: URL MENOR PREÇO MYP
- N: ÚLTIMA ATUALIZAÇÃO

Também usar abas:
- `historico`: append por carta/processamento.
- `execucoes`: resumo da execução.

## 7) Execução

### Rodar 1 varredura manual
```bash
python -m pkm_trade.main
```

### Rodar scheduler 2x por dia (UTC)
```python
from pkm_trade.scheduler.jobs import start_scheduler
start_scheduler()
```

### API opcional (admin)
```bash
uvicorn pkm_trade.api.main:app --host 0.0.0.0 --port 8000
```

Endpoints:
- `GET /health`
- `POST /run`

## 8) Agendamento 2x/dia

### Opção A (recomendada): cron no servidor
```cron
0 3,15 * * * /path/.venv/bin/python -m pkm_trade.main >> /var/log/pkm_trade.log 2>&1
```

### Opção B: APScheduler interno
Use `start_scheduler()` com `RUN_HOURS_UTC=03,15`.

### Opção C: GitHub Actions agendado
Arquivo já incluído em `.github/workflows/monitor.yml`.

## 9) Regras de negócio implementadas

- Compara **sempre** menor preço válido Liga vs menor preço válido MYP.
- Matching exige nome + idioma + condição.
- Condições normalizadas (NM/SP/MP/HP/D e sinônimos).
- Idioma obrigatório; sem idioma confiável não há comparação segura.
- Oportunidade:
  - `SIM` quando `myp < liga` e respeita `MINIMUM_DISCOUNT_PCT`.
  - `NÃO` quando `myp >= liga`.
  - `DADOS INSUFICIENTES` quando falta preço.
- Ambiguidade por baixa confiança de matching.

## 10) Qualidade e testes

```bash
pytest -q
```

Cobertura inclui:
- matching correto
- nome igual/idioma diferente
- condição diferente
- oportunidade verdadeira/falsa/empate
- ambiguidade
- parser quebrando
- retry/backoff
- integração simulada fim a fim

## 11) Evolução futura

- Fallback Playwright para páginas dinâmicas/captcha.
- Alertas (Telegram/Discord/Email) quando nova oportunidade aparecer.
- Persistência em banco (PostgreSQL/Redis) para analytics.
- Score de confiança avançado com features por marketplace.
- Blacklist/whitelist de vendedores e termos.
- Export de oportunidades recentes (CSV/JSON).
