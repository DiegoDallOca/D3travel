# 🛫 Agente de Monitoramento de Milhas

Agente que busca diariamente e envia um relatório no Telegram com:

- 🔄 Promoções de **transferência Livelo → Azul Fidelidade**
- 🔄 Promoções de **transferência Livelo → LATAM Pass**
- ✈️ Promoções de **emissão Azul Fidelidade** (e parceiros)
- ✈️ Promoções de **emissão LATAM Pass** (e parceiros)
- 🛍️ **Parceiros Livelo** com acúmulo **> 4 pontos por R$**

---

## ⚙️ Configuração (passo a passo)

### 1. Criar o Bot no Telegram

1. Abra o Telegram e procure por **@BotFather**
2. Envie o comando `/newbot`
3. Escolha um nome (ex: `Meu Agente de Milhas`)
4. Escolha um username (ex: `meu_milhas_bot`)
5. O BotFather vai te dar o **Token** — guarde-o!

### 2. Obter seu Chat ID

1. Inicie uma conversa com o seu bot (clique em Start)
2. Acesse no navegador:
   ```
   https://api.telegram.org/bot<SEU_TOKEN>/getUpdates
   ```
3. Procure o campo `"chat": {"id": XXXXXXX}` — esse é o seu **Chat ID**

### 3. Obter a API Key da Anthropic

1. Acesse [console.anthropic.com](https://console.anthropic.com)
2. Vá em **API Keys** → **Create Key**
3. Guarde a chave gerada

---

## 🚀 Opção A: Rodar no GitHub Actions (GRÁTIS, recomendado)

### Passo 1 — Criar repositório no GitHub
1. Crie um repositório **privado** no GitHub
2. Faça upload de todos os arquivos deste projeto

### Passo 2 — Adicionar as secrets
1. No repositório, vá em **Settings → Secrets and variables → Actions**
2. Clique em **New repository secret** e adicione:

| Nome | Valor |
|------|-------|
| `ANTHROPIC_API_KEY` | Sua chave da Anthropic |
| `TELEGRAM_TOKEN` | Token do seu bot |
| `TELEGRAM_CHAT_ID` | Seu Chat ID |

### Passo 3 — Ativar o workflow
1. Vá na aba **Actions** do repositório
2. Clique em **"I understand my workflows, go ahead and enable them"**
3. Pronto! O agente vai rodar todo dia às **8h (horário de Brasília)**

> Para testar manualmente: Actions → "Agente Milhas Diário" → "Run workflow"

---

## 💻 Opção B: Rodar localmente

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Configurar variáveis de ambiente
export ANTHROPIC_API_KEY="sua-chave-aqui"
export TELEGRAM_TOKEN="token-do-bot"
export TELEGRAM_CHAT_ID="seu-chat-id"

# 3. Testar uma vez
python agente.py

# 4. Agendar para rodar todo dia às 8h
python scheduler.py
```

---

## 🌐 Opção C: Hospedar no Railway

1. Acesse [railway.app](https://railway.app) e faça login com GitHub
2. Crie um novo projeto → **Deploy from GitHub repo**
3. Adicione as variáveis de ambiente nas configurações
4. Configure o comando de start: `python scheduler.py`
5. Custo: ~$5/mês

---

## 📁 Estrutura do projeto

```
agente-milhas/
├── agente.py          # Lógica principal do agente
├── scheduler.py       # Agendador para rodar localmente
├── requirements.txt   # Dependências Python
├── README.md          # Este arquivo
└── .github/
    └── workflows/
        └── agente-diario.yml  # GitHub Actions (agendamento na nuvem)
```

---

## 🔧 Personalização

No arquivo `agente.py`, você pode ajustar:

- **Horário** no arquivo `scheduler.py` (variável `HORARIO`) ou no cron do GitHub Actions
- **Queries de busca** nas funções `buscar_com_claude()` para focar em outras companhias ou programas
- **Limite de pontos** da Livelo (atualmente > 4 pts/R$)
