import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import json
from supabase import create_client, Client
import os

# ─────────────────────────────────────────────────────────
# CONFIGURAÇÃO DA PÁGINA
# ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Gestão de Compras",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─────────────────────────────────────────────────────────
# CSS PERSONALIZADO — CORPORATE BLUE / DARK MODE
# ─────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Fundo geral */
    .stApp {
        background-color: #0f1117;
        color: #e8eaf0;
    }

    /* Cabeçalho principal */
    .main-header {
        background: linear-gradient(135deg, #1565C0 0%, #0D47A1 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .main-header h1 {
        color: #ffffff;
        font-size: 1.6rem;
        font-weight: 600;
        margin: 0;
    }
    .main-header span {
        color: #90CAF9;
        font-size: 0.85rem;
    }

    /* Cards de métricas */
    .metric-card {
        background: #1a1f2e;
        border: 1px solid #2a3148;
        border-radius: 10px;
        padding: 1.2rem;
        text-align: center;
    }
    .metric-card .value {
        font-size: 1.8rem;
        font-weight: 600;
        color: #64B5F6;
    }
    .metric-card .label {
        font-size: 0.78rem;
        color: #8892b0;
        margin-top: 4px;
    }

    /* Badges de prioridade */
    .badge-urgente {
        background: #c62828; color: #fff;
        padding: 3px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 500;
    }
    .badge-media {
        background: #e65100; color: #fff;
        padding: 3px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 500;
    }
    .badge-tranquila {
        background: #2e7d32; color: #fff;
        padding: 3px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 500;
    }

    /* Botões */
    .stButton > button {
        background: #1565C0;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 500;
        transition: background 0.2s;
    }
    .stButton > button:hover {
        background: #1976D2;
        color: white;
    }

    /* Inputs e selects */
    .stTextInput input, .stNumberInput input,
    .stSelectbox select, .stDateInput input,
    .stTextArea textarea {
        background: #1a1f2e !important;
        border: 1px solid #2a3148 !important;
        color: #e8eaf0 !important;
        border-radius: 8px !important;
    }

    /* Tabelas */
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
    }

    /* Notificações */
    .notif-danger {
        background: #1a0a0a;
        border-left: 4px solid #ef5350;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 10px;
        color: #ef9a9a;
    }
    .notif-warning {
        background: #1a1200;
        border-left: 4px solid #FFA726;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 10px;
        color: #FFE0B2;
    }
    .notif-title {
        font-weight: 600;
        margin-bottom: 4px;
        font-size: 0.9rem;
    }

    /* KPI bar */
    .kpi-wrap {
        background: #1a1f2e;
        border: 1px solid #2a3148;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 12px;
    }
    .kpi-bar-bg {
        height: 8px;
        background: #2a3148;
        border-radius: 4px;
        overflow: hidden;
        margin-top: 8px;
    }
    .kpi-bar-fill {
        height: 100%;
        border-radius: 4px;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: transparent;
        border-bottom: 1px solid #2a3148;
    }
    .stTabs [data-baseweb="tab"] {
        color: #8892b0;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        color: #64B5F6 !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #141824;
    }

    /* Remover rodapé Streamlit */
    footer { visibility: hidden; }
    #MainMenu { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
# CONEXÃO SUPABASE
# (Coloque suas credenciais em .streamlit/secrets.toml)
# ─────────────────────────────────────────────────────────
@st.cache_resource
def conectar_supabase():
    url = st.secrets.get("SUPABASE_URL", "")
    key = st.secrets.get("SUPABASE_KEY", "")
    if url and key:
        return create_client(url, key)
    return None

supabase = conectar_supabase()


# ─────────────────────────────────────────────────────────
# FUNÇÕES DE DADOS (Supabase ou session_state como fallback)
# ─────────────────────────────────────────────────────────
COLUNAS = ["id","descricao","quantidade","categoria","prioridade","status","prazo","preco_estimado","preco_final","criado_em"]

def dados_demo():
    return [
        {"id":1,"descricao":"Notebook Dell i7","quantidade":2,"categoria":"TI","prioridade":"Urgente","status":"Em Cotação","prazo":(date.today()+timedelta(days=2)).isoformat(),"preco_estimado":8500,"preco_final":0,"criado_em":date.today().isoformat()},
        {"id":2,"descricao":"Papel A4 (caixas)","quantidade":10,"categoria":"Escritório","prioridade":"Tranquila","status":"Pendente","prazo":(date.today()+timedelta(days=15)).isoformat(),"preco_estimado":280,"preco_final":0,"criado_em":date.today().isoformat()},
        {"id":3,"descricao":"Switch 24 portas","quantidade":1,"categoria":"Infraestrutura","prioridade":"Média","status":"Aguardando Aprovação","prazo":(date.today()+timedelta(days=5)).isoformat(),"preco_estimado":1200,"preco_final":1150,"criado_em":date.today().isoformat()},
        {"id":4,"descricao":"Cadeiras ergonômicas","quantidade":5,"categoria":"Escritório","prioridade":"Média","status":"Pedido Feito","prazo":(date.today()-timedelta(days=1)).isoformat(),"preco_estimado":750,"preco_final":690,"criado_em":date.today().isoformat()},
        {"id":5,"descricao":"Servidor de backup","quantidade":1,"categoria":"TI","prioridade":"Urgente","status":"Pendente","prazo":(date.today()+timedelta(days=1)).isoformat(),"preco_estimado":12000,"preco_final":0,"criado_em":date.today().isoformat()},
    ]

def carregar_dados():
    if supabase:
        try:
            res = supabase.table("compras").select("*").execute()
            return res.data or []
        except:
            pass
    if "dados" not in st.session_state:
        st.session_state["dados"] = dados_demo()
    return st.session_state["dados"]

def salvar_item(item: dict, editar_id=None):
    if supabase:
        try:
            if editar_id:
                supabase.table("compras").update(item).eq("id", editar_id).execute()
            else:
                supabase.table("compras").insert(item).execute()
            return
        except Exception as e:
            st.warning(f"Erro Supabase: {e}. Salvando localmente.")
    dados = st.session_state.get("dados", dados_demo())
    if editar_id:
        st.session_state["dados"] = [item if d["id"] == editar_id else d for d in dados]
    else:
        item["id"] = max([d["id"] for d in dados], default=0) + 1
        item["criado_em"] = date.today().isoformat()
        st.session_state["dados"] = [item] + dados

def excluir_item(item_id: int):
    if supabase:
        try:
            supabase.table("compras").delete().eq("id", item_id).execute()
            return
        except:
            pass
    st.session_state["dados"] = [d for d in st.session_state.get("dados", []) if d["id"] != item_id]


# ─────────────────────────────────────────────────────────
# UTILITÁRIOS
# ─────────────────────────────────────────────────────────
PRIORIDADES = ["Urgente", "Média", "Tranquila"]
STATUS_LIST = ["Pendente", "Em Cotação", "Aguardando Aprovação", "Pedido Feito"]
CATEGORIAS  = ["TI", "Escritório", "Limpeza", "Infraestrutura", "Outros"]

COR_PRIO = {"Urgente":"🔴", "Média":"🟡", "Tranquila":"🟢"}
COR_STATUS = {"Pendente":"⚫", "Em Cotação":"🔵", "Aguardando Aprovação":"🟣", "Pedido Feito":"🟢"}

def dias_ate_prazo(prazo_str: str) -> int | None:
    if not prazo_str:
        return None
    try:
        d = datetime.strptime(prazo_str, "%Y-%m-%d").date()
        return (d - date.today()).days
    except:
        return None

def formatar_brl(v: float) -> str:
    if not v or v == 0:
        return "—"
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def gerar_notificacoes(dados: list) -> list:
    alertas = []
    for d in dados:
        if d.get("status") == "Pedido Feito":
            continue
        dias = dias_ate_prazo(d.get("prazo"))
        if dias is not None:
            if dias < 0:
                alertas.append({"tipo": "danger", "titulo": "Prazo vencido", "msg": f'"{d["descricao"]}" venceu há {abs(dias)} dia(s). Status atual: {d["status"]}'})
            elif dias == 0:
                alertas.append({"tipo": "danger", "titulo": "Prazo: HOJE", "msg": f'"{d["descricao"]}" vence HOJE! Prioridade: {d["prioridade"]}'})
            elif dias == 1:
                alertas.append({"tipo": "warning", "titulo": "Prazo em 24h", "msg": f'"{d["descricao"]}" vence amanhã. Status: {d["status"]}'})
            elif dias <= 3:
                alertas.append({"tipo": "warning", "titulo": f"Prazo em {dias} dias", "msg": f'"{d["descricao"]}" vence em breve. Status: {d["status"]}'})
        if d.get("prioridade") == "Urgente" and d.get("status") == "Pendente":
            alertas.append({"tipo": "danger", "titulo": "Urgente sem ação", "msg": f'"{d["descricao"]}" está como Urgente mas ainda Pendente!'})
    return alertas


# ─────────────────────────────────────────────────────────
# CABEÇALHO
# ─────────────────────────────────────────────────────────
dados = carregar_dados()
alertas = gerar_notificacoes(dados)
notif_count = len(alertas)

st.markdown(f"""
<div class="main-header">
    <div>
        <h1>🛒 Gestão de Compras</h1>
        <span>{date.today().strftime('%A, %d de %B de %Y').capitalize()}</span>
    </div>
    <div style="text-align:right">
        <div style="color:#fff;font-size:1.2rem;font-weight:600">{notif_count}</div>
        <div style="color:#90CAF9;font-size:0.8rem">{'alerta ativo' if notif_count == 1 else 'alertas ativos'}</div>
    </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
# MÉTRICAS RÁPIDAS
# ─────────────────────────────────────────────────────────
total = len(dados)
urgentes = sum(1 for d in dados if d.get("prioridade") == "Urgente")
pendentes = sum(1 for d in dados if d.get("status") == "Pendente")
concluidos = sum(1 for d in dados if d.get("status") == "Pedido Feito")
economia = sum((d.get("preco_estimado", 0) - d.get("preco_final", 0))
               for d in dados if d.get("preco_final", 0) > 0 and d.get("preco_estimado", 0) > 0)

col1, col2, col3, col4, col5 = st.columns(5)
for col, val, lbl, cor in [
    (col1, total, "Total de pedidos", "#64B5F6"),
    (col2, urgentes, "Urgentes", "#ef5350"),
    (col3, pendentes, "Pendentes", "#FFA726"),
    (col4, concluidos, "Concluídos", "#66BB6A"),
    (col5, formatar_brl(economia), "Economia total", "#4DD0E1"),
]:
    col.markdown(f"""
    <div class="metric-card">
        <div class="value" style="color:{cor}">{val}</div>
        <div class="label">{lbl}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
# ABAS PRINCIPAIS
# ─────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs([
    "📋 Solicitações",
    "📊 Metas & KPIs",
    f"🔔 Notificações ({notif_count})"
])


# ═══════════════════════════════════════════════════════
# ABA 1 — SOLICITAÇÕES
# ═══════════════════════════════════════════════════════
with tab1:
    # ── Filtros ──
    with st.expander("🔍 Filtros avançados", expanded=True):
        c1, c2, c3, c4, c5 = st.columns(5)
        f_status = c1.selectbox("Status", ["Todos"] + STATUS_LIST)
        f_prio   = c2.selectbox("Prioridade", ["Todas"] + PRIORIDADES)
        f_cat    = c3.selectbox("Categoria", ["Todas"] + CATEGORIAS)
        f_de     = c4.date_input("De", value=None, key="fde")
        f_ate    = c5.date_input("Até", value=None, key="fate")

    # ── Formulário novo item / edição ──
    with st.expander("➕ Nova solicitação", expanded=False):
        with st.form("form_novo", clear_on_submit=True):
            st.subheader("Preencha os dados")
            c1, c2 = st.columns([3, 1])
            desc = c1.text_area("Descrição *", placeholder="Descreva o item ou serviço...")
            qty  = c2.number_input("Quantidade *", min_value=1, value=1)

            c1, c2, c3 = st.columns(3)
            cat  = c1.selectbox("Categoria", CATEGORIAS)
            prio = c2.selectbox("Prioridade", PRIORIDADES)
            stat = c3.selectbox("Status", STATUS_LIST)

            c1, c2, c3 = st.columns(3)
            prazo = c1.date_input("Prazo", value=None)
            est   = c2.number_input("Preço Estimado (R$)", min_value=0.0, value=0.0, step=10.0)
            fin   = c3.number_input("Preço Final (R$) — após cotação", min_value=0.0, value=0.0, step=10.0)

            enviado = st.form_submit_button("✅ Salvar Solicitação")
            if enviado:
                if not desc.strip():
                    st.error("Preencha a descrição.")
                else:
                    novo = {
                        "descricao": desc.strip(),
                        "quantidade": int(qty),
                        "categoria": cat,
                        "prioridade": prio,
                        "status": stat,
                        "prazo": prazo.isoformat() if prazo else "",
                        "preco_estimado": float(est),
                        "preco_final": float(fin),
                    }
                    salvar_item(novo)
                    st.success("Solicitação salva com sucesso!")
                    st.rerun()

    # ── Aplicar filtros ──
    filtrado = dados[:]
    if f_status != "Todos":
        filtrado = [d for d in filtrado if d.get("status") == f_status]
    if f_prio != "Todas":
        filtrado = [d for d in filtrado if d.get("prioridade") == f_prio]
    if f_cat != "Todas":
        filtrado = [d for d in filtrado if d.get("categoria") == f_cat]
    if f_de:
        filtrado = [d for d in filtrado if d.get("criado_em", "") >= f_de.isoformat()]
    if f_ate:
        filtrado = [d for d in filtrado if d.get("criado_em", "") <= f_ate.isoformat()]

    # ── Tabela ──
    st.markdown(f"**{len(filtrado)}** solicitação(ões) encontrada(s)")

    if filtrado:
        df = pd.DataFrame(filtrado)
        df["Prioridade"] = df["prioridade"].apply(lambda p: f"{COR_PRIO.get(p,'')} {p}")
        df["Status"]     = df["status"].apply(lambda s: f"{COR_STATUS.get(s,'')} {s}")
        df["Estimado"]   = df["preco_estimado"].apply(formatar_brl)
        df["Final"]      = df["preco_final"].apply(formatar_brl)
        df["Prazo"]      = df["prazo"].apply(
            lambda p: f"⚠ {p}" if p and dias_ate_prazo(p) is not None and dias_ate_prazo(p) <= 1 else p or "—"
        )
        exibir = df[["id","descricao","quantidade","categoria","Prioridade","Status","Prazo","Estimado","Final"]].rename(columns={
            "id":"#","descricao":"Descrição","quantidade":"Qtd","categoria":"Categoria","Prazo":"Prazo"
        })
        st.dataframe(exibir, use_container_width=True, hide_index=True)

        # Exclusão
        st.markdown("---")
        col_del, col_edit = st.columns([2, 3])
        del_id = col_del.number_input("ID para excluir", min_value=0, value=0, step=1)
        if col_del.button("🗑 Excluir"):
            if del_id > 0:
                excluir_item(del_id)
                st.success(f"Item #{del_id} excluído.")
                st.rerun()
    else:
        st.info("Nenhuma solicitação encontrada com os filtros selecionados.")


# ═══════════════════════════════════════════════════════
# ABA 2 — METAS & KPIs
# ═══════════════════════════════════════════════════════
with tab2:
    import plotly.express as px
    import plotly.graph_objects as go

    total_est  = sum(d.get("preco_estimado", 0) for d in dados)
    total_fin  = sum(d.get("preco_final", 0) for d in dados if d.get("preco_final", 0) > 0)
    economia_t = sum((d.get("preco_estimado", 0) - d.get("preco_final", 0))
                     for d in dados if d.get("preco_final", 0) > 0 and d.get("preco_estimado", 0) > 0)
    pct_eco    = round((economia_t / total_est * 100), 1) if total_est > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Orçamento Estimado", formatar_brl(total_est))
    c2.metric("Gasto Real", formatar_brl(total_fin))
    c3.metric("Economia Gerada", formatar_brl(economia_t), f"+{pct_eco}%")
    c4.metric("% de Economia", f"{pct_eco}%")

    st.markdown("---")
    col_a, col_b = st.columns(2)

    # Gráfico status
    with col_a:
        st.subheader("Distribuição por status")
        status_counts = {}
        for d in dados:
            s = d.get("status", "?")
            status_counts[s] = status_counts.get(s, 0) + 1
        fig_status = px.pie(
            values=list(status_counts.values()),
            names=list(status_counts.keys()),
            hole=0.45,
            color_discrete_sequence=["#607D8B","#1565C0","#7B1FA2","#2E7D32"]
        )
        fig_status.update_layout(paper_bgcolor="#0f1117", plot_bgcolor="#0f1117", font_color="#e8eaf0")
        st.plotly_chart(fig_status, use_container_width=True)

    # Gráfico estimado vs final
    with col_b:
        st.subheader("Estimado vs. Final por item")
        com_final = [d for d in dados if d.get("preco_final", 0) > 0]
        if com_final:
            nomes = [d["descricao"][:20] for d in com_final]
            fig_comp = go.Figure(data=[
                go.Bar(name="Estimado", x=nomes, y=[d["preco_estimado"] for d in com_final], marker_color="#1565C0"),
                go.Bar(name="Final", x=nomes, y=[d["preco_final"] for d in com_final], marker_color="#43A047"),
            ])
            fig_comp.update_layout(
                barmode="group", paper_bgcolor="#0f1117",
                plot_bgcolor="#1a1f2e", font_color="#e8eaf0", legend=dict(bgcolor="#1a1f2e")
            )
            st.plotly_chart(fig_comp, use_container_width=True)
        else:
            st.info("Preencha o Preço Final em alguma solicitação para ver o comparativo.")

    st.markdown("---")
    st.subheader("Metas mensais")

    META_ECONOMIA = 2000.0
    META_PEDIDOS  = 10

    for nome, meta, atual, cor in [
        ("💰 Economia do mês (R$)", META_ECONOMIA, economia_t, "#1565C0"),
        ("✅ Pedidos concluídos", META_PEDIDOS, sum(1 for d in dados if d.get("status")=="Pedido Feito"), "#2E7D32"),
    ]:
        pct = min(round((atual / meta) * 100), 100) if meta > 0 else 0
        val_fmt = formatar_brl(atual) if "R$" in nome else int(atual)
        meta_fmt = formatar_brl(meta) if "R$" in nome else int(meta)
        st.markdown(f"""
        <div class="kpi-wrap">
            <div style="display:flex;justify-content:space-between;align-items:center">
                <div style="font-weight:500;font-size:0.95rem;color:#e8eaf0">{nome}</div>
                <div style="font-size:1.3rem;font-weight:600;color:{cor}">{pct}%</div>
            </div>
            <div style="font-size:0.8rem;color:#8892b0;margin:4px 0">Realizado: <b style="color:#e8eaf0">{val_fmt}</b> / Meta: {meta_fmt}</div>
            <div class="kpi-bar-bg">
                <div class="kpi-bar-fill" style="width:{pct}%;background:{cor}"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════
# ABA 3 — NOTIFICAÇÕES
# ═══════════════════════════════════════════════════════
with tab3:
    if not alertas:
        st.success("✅ Nenhuma notificação pendente. Tudo em dia!")
    else:
        for a in alertas:
            classe = "notif-danger" if a["tipo"] == "danger" else "notif-warning"
            icone  = "🚨" if a["tipo"] == "danger" else "⚠️"
            st.markdown(f"""
            <div class="{classe}">
                <div class="notif-title">{icone} {a['titulo']}</div>
                <div style="font-size:0.85rem">{a['msg']}</div>
            </div>
            """, unsafe_allow_html=True)
