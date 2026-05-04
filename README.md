# 📰 Agregador de Notícias Inteligente

**Lab #03 – Parte 2 | Engenharia de Software II | ISPTEC 2025/2026**

Aplicação web que agrega notícias de múltiplas fontes via API, organiza por categorias, e inclui análise de sentimento inteligente com VADER.

---

## 👥 Grupo

| Membro | Responsabilidade |
|--------|-----------------|
| Willfredy Vieira Dias | Arquitectura, prompts e coordenação |
| Manuel Sulo | Backend e lógica de negócio |
| Adelino Dovala | Integração da API de notícias |
| Eduarda Manuel | Frontend e base de dados |

---

## 🛠️ Requisitos

- Python 3.8 ou superior
- pip (gestor de pacotes Python)
- Chave gratuita da [NewsData.io](https://newsdata.io/)

---

## 🚀 Instalação

```bash
# 1. Clonar ou descompactar o projecto
cd Lab3_Parte2

# 2. Criar ambiente virtual
python -m venv venv

# 3. Activar ambiente virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Instalar dependências
pip install -r requirements.txt

# 5. Configurar a chave da API
# Editar o ficheiro .env e substituir YOUR_NEWSDATA_IO_KEY_HERE pela sua chave
```

---

## ▶️ Execução

```bash
python backend/app.py
```

Aceder no browser: **http://localhost:5000**

---

## 📋 Funcionalidades

- ✅ Registo e login com passwords encriptadas (bcrypt)
- ✅ Feed de notícias em cards com imagens
- ✅ Filtragem por 17 categorias
- ✅ Personalização baseada em preferências do utilizador
- ✅ Sistema de artigos favoritos
- ✅ Análise de sentimento (VADER — 100% local)
- ✅ Modo escuro / claro
- ✅ Design responsivo (desktop, tablet, mobile)

---

## 🔑 API de Notícias

**NewsData.io** — Escolhida por oferecer 17 categorias de notícias e plano gratuito adequado para desenvolvimento.

Registo gratuito: https://newsdata.io/

---

## 🤖 Funcionalidade Inteligente

**Análise de Sentimento com VADER** (Valence Aware Dictionary and sEntiment Reasoner)
- Classificação local (sem API externa)
- Cada notícia é classificada como: 🟢 Positiva | 🔴 Negativa | 🟡 Neutra
- Funciona analisando o título e descrição de cada artigo

---

## 📁 Estrutura do Projecto

```
├── frontend/          ← Páginas HTML, CSS e JavaScript
├── backend/           ← Flask (app.py, auth, news, categories, favorites)
├── database/          ← Schema SQL e módulo de conexão SQLite
├── utils/             ← Análise de sentimento e tratamento de erros
├── .env               ← Variáveis de ambiente (não versionar)
├── requirements.txt   ← Dependências Python
└── README.md          ← Este ficheiro
```

---

## 📝 Ferramenta de IA Utilizada

Claude Opus 4.6 via Google Antigravity — Ver `prompts_utilizados.txt` para a lista completa de prompts.
