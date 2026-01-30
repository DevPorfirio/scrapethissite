# RPA Web Scraper - ScrapeThisSite 🤖

Um RPA (Robotic Process Automation) completo em Python usando Playwright para extrair dados do sandbox [scrapethissite.com](https://www.scrapethissite.com/pages/).

## ✨ Features

- **3 scrapers** para diferentes tipos de páginas:
  - `countries` - Países do mundo (HTML simples)
  - `hockey` - Times NHL com paginação
  - `oscar` - Filmes do Oscar (AJAX/JavaScript)

- **Modos de execução:**
  - `--headless` - Sem interface visual (mais rápido)
  - `--visual` - Com navegador visível (para debug)

## 📦 Instalação

```bash
# Instalar dependências com uv
uv add playwright rich

# Instalar browsers do Playwright
uv run playwright install chromium
```

## 🚀 Uso

```bash
# Executar todos os scrapers em modo headless
uv run python main.py --headless --scraper all

# Executar apenas o scraper de países em modo visual
uv run python main.py --visual --scraper countries

# Executar múltiplos scrapers
uv run python main.py --headless --scraper hockey,oscar

# Definir diretório de output
uv run python main.py --headless --scraper all --output ./data

# Listar scrapers disponíveis
uv run python main.py --list
```

## 📁 Estrutura do Projeto

```
├── main.py              # CLI principal
├── scrapers/
│   ├── __init__.py
│   ├── base.py          # Classe base
│   ├── countries.py     # Scraper de países
│   ├── hockey.py        # Scraper times NHL
│   └── oscar.py         # Scraper filmes Oscar
├── output/              # Dados extraídos
├── pyproject.toml
└── README.md
```

## 📊 Output

Os dados são salvos em arquivos JSON no diretório `output/`:

- `countries.json` - 250 países
- `hockey_teams.json` - Times NHL
- `oscar_films.json` - Filmes vencedores do Oscar

## 🔧 Requisitos

- Python 3.13+
- uv (gerenciador de pacotes)
