# 🛒 Sistema de Gestão de Compras

Aplicativo web profissional para gerenciar solicitações de compras, com KPIs, filtros avançados e notificações automáticas de prazo.

---

## ✅ Funcionalidades

- **Solicitações** com Descrição, Qtd, Categoria, Prioridade e Status
- **Filtros avançados** por data, status, prioridade e categoria
- **Metas & KPIs** com comparativo Estimado vs. Final e gráficos Plotly
- **Notificações automáticas** — alerta 24h antes do prazo, vencidos e urgentes sem ação
- **Persistência** via Supabase (banco de dados PostgreSQL gratuito na nuvem)
- **Interface dark mode** com CSS corporativo

---

## 🚀 Deploy em 5 minutos — Streamlit Community Cloud (GRATUITO)

### Passo 1 — Banco de dados (Supabase)

1. Acesse [supabase.com](https://supabase.com) e crie uma conta gratuita
2. Crie um novo projeto (escolha região **South America - São Paulo**)
3. Vá em **SQL Editor** e cole o conteúdo de `supabase_schema.sql` → clique **Run**
4. Vá em **Project Settings > API** e copie:
   - `Project URL` → esse é o seu `SUPABASE_URL`
   - `anon public key` → esse é o seu `SUPABASE_KEY`

### Passo 2 — GitHub

1. Crie uma conta em [github.com](https://github.com) se não tiver
2. Clique em **New repository** → nomeie `gestao-compras` → **Public** → **Create**
3. Faça upload de todos os arquivos deste projeto:
   - `app.py`
   - `requirements.txt`
   - `.gitignore`
   - (NÃO envie o `secrets.toml` — ele contém suas chaves!)

### Passo 3 — Streamlit Cloud

1. Acesse [share.streamlit.io](https://share.streamlit.io) e faça login com o GitHub
2. Clique em **New app**
3. Selecione seu repositório `gestao-compras`
4. Arquivo principal: `app.py`
5. Clique em **Advanced settings > Secrets** e cole:

```toml
SUPABASE_URL = "https://SEU_PROJETO.supabase.co"
SUPABASE_KEY = "sua_anon_key_aqui"
```

6. Clique **Deploy!** ✅

Seu sistema estará disponível em um link como:
`https://usuario-gestao-compras-app.streamlit.app`

---

## 💻 Rodar localmente (para testes)

```bash
# 1. Clone o repositório
git clone https://github.com/SEU_USUARIO/gestao-compras.git
cd gestao-compras

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Configure as credenciais locais
# Edite .streamlit/secrets.toml com suas chaves do Supabase

# 4. Rode o app
streamlit run app.py
```

Acesse em: http://localhost:8501

---

## 📊 Estrutura do banco de dados

| Campo | Tipo | Descrição |
|---|---|---|
| id | bigint | Chave primária automática |
| descricao | text | Nome do item/serviço |
| quantidade | integer | Qtd solicitada |
| categoria | text | TI, Escritório, etc. |
| prioridade | text | Urgente / Média / Tranquila |
| status | text | Pendente → Em Cotação → Aguardando Aprovação → Pedido Feito |
| prazo | date | Data limite |
| preco_estimado | numeric | Valor orçado |
| preco_final | numeric | Valor final negociado |
| criado_em | date | Data de criação |

---

## 🔧 Alternativas de hospedagem

| Plataforma | Custo | Observação |
|---|---|---|
| Streamlit Cloud | **Gratuito** | Mais fácil, recomendado |
| Railway | Gratuito/$5 | Mais controle, requer Docker |
| Render | Gratuito | Boot lento no plano free |
| Vercel | Gratuito | Melhor para Next.js / React |

---

## 📱 Acesso pelo celular

O app é totalmente responsivo. Após o deploy no Streamlit Cloud,
acesse o link gerado pelo celular — funciona como um app web.

Dica: No Chrome/Safari, use **"Adicionar à tela inicial"** para ter um ícone
igual a um aplicativo nativo.

---

Desenvolvido com ❤ usando Python + Streamlit + Supabase
