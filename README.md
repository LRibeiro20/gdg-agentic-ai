# 🤖 GDG Maputo — Agentic AI Demo

Demonstração interativa de **Agentic AI** com Function Calling autónomo usando o **Google Gemini**.

## 🚀 Quick Start

```bash
# 1. Instalar dependências
uv sync

# 2. Executar a aplicação
uv run streamlit run app.py
```

## 🛠️ Stack Tecnológica

| Componente | Tecnologia |
|-----------|-----------|
| Frontend | Streamlit |
| IA Engine | Google GenAI SDK (Gemini) |
| Gestão de projecto | UV |
| Armazenamento | JSON local (simula Google Drive, Gmail, Calendar) |

## 📐 Arquitetura da Solução

### Demo (Local/Apresentação)
```
Streamlit UI
      ↓
Gemini Agent
      ↓
Python Functions (Tools)
      ↓
SQLite / JSON Files
```

### Produção (Escalável)
```
Gemini
   ↓
Tool Calling
   ↓
FastAPI
   ↓
Microservices
   ↓
Databases
   ↓
External Systems
```

## 🤖 Ferramentas do Agente

O agente tem acesso a **6 ferramentas** via Function Calling nativo:

1. **📧 `enviar_email`** — Simula envio de e-mails (salva em `caixa_saida.json`)
2. **📄 `organizar_papelada`** — Classifica e arquiva documentos (salva em `arquivo_morto.json`)
3. **📅 `agendar_reuniao`** — Cria eventos com link Google Meet (salva em `calendario.json`)
4. **💰 `consultar_financeiro`** — Consulta dados financeiros (lê `financeiro.json`)
5. **📎 `registar_upload_documento`** — Regista uploads (salva em `uploads.json`)
6. **🔄 `criar_workflow`** — Define fluxos de trabalho (salva em `workflows.json`)

## 💡 Exemplos de Prompts

```
"Mande um email para financeiro@gdg.co.mz avisando que a fatura foi aprovada"
"Agende uma reunião para amanhã às 14h sobre o projecto GovTech"
"Qual é a nossa situação financeira?"
"Cria um workflow de aprovação de despesas"
"Organiza o contrato na categoria de fornecedores e envia email de confirmação"
```

## 📁 Estrutura do Projecto

```
Demo/
├── app.py                 # Aplicação Streamlit principal
├── src/
│   ├── __init__.py
│   ├── agent.py           # Motor do agente (Gemini SDK)
│   └── tools.py           # Ferramentas de Function Calling
├── data/                  # Dados JSON (criados automaticamente)
│   ├── caixa_saida.json
│   ├── calendario.json
│   ├── arquivo_morto.json
│   ├── financeiro.json
│   ├── uploads.json
│   └── workflows.json
├── pyproject.toml
└── README.md
```

---

*Construído com ❤️ para o GDG Maputo · Powered by Gemini + Streamlit*
