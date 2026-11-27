import datetime
import streamlit as st
from supabase import create_client, Client

# ---- LIGAÇÃO AO SUPABASE ----
url = st.secrets["supabase"]["url"]
key = st.secrets["supabase"]["key"]

@st.cache_resource
def init_supabase() -> Client:
    return create_client(url, key)

supabase: Client = init_supabase()

# Configuração da Página
st.set_page_config(
    page_title="Valora - Controle Financeiro", page_icon="💰", layout="centered"
)

# Estilização visual (tons de roxo/lilás)
st.markdown(
    """
    <style>
    .main {
        background-color: #f3efff;
    }
    .stButton>button {
        background-color: #7b52ae;
        color: white;
        font-weight: bold;
        border-radius: 6px;
    }
    .stButton>button:hover {
        background-color: #633f91;
        color: white;
    }
    </style>
""",
    unsafe_allow_html=True,
)

CATEGORIAS_FIXAS = [
    "Alimentação",
    "Lazer",
    "Estudos",
    "Internet",
    "Streaming",
    "Roupas",
    "Moradia",
    "Salário",
    "Outros",
]

# --- CONTROLE DE SESSÃO PERSISTENTE ---
if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None and "session_token" in st.query_params:
    try:
        token = st.query_params["session_token"]
        res = supabase.auth.refresh_session(token)
        if res.user and res.session:
            st.session_state.user = res.user
            st.query_params["session_token"] = res.session.refresh_token
    except Exception:
        st.query_params.clear()

if st.session_state.user is None:
    st.title("💰 Valora - Entrar ou Criar Conta")
    
    aba_login, aba_cadastro = st.tabs(["Entrar", "Criar Conta"])
    
    with aba_login:
        st.subheader("Acesse a sua conta")
        email_login = st.text_input("E-mail", key="email_l")
        senha_login = st.text_input("Senha", type="password", key="senha_l")
        
        if st.button("Entrar"):
            try:
                response = supabase.auth.sign_in_with_password({
                    "email": email_login,
                    "password": senha_login
                })
                st.session_state.user = response.user
                st.query_params["session_token"] = response.session.refresh_token
                st.success("Login efetuado com sucesso!")
                st.rerun()
            except Exception as e:
                st.error("Erro ao entrar: E-mail ou senha incorretos ou e-mail não confirmado.")
                
    with aba_cadastro:
        st.subheader("Registe uma nova conta")
        email_cad = st.text_input("E-mail", key="email_c")
        senha_cad = st.text_input("Senha (mínimo 6 caracteres)", type="password", key="senha_c")
        
        if st.button("Criar Conta"):
            try:
                supabase.auth.sign_up({
                    "email": email_cad,
                    "password": senha_cad
                })
                st.session_state["email_pendente_confirmacao"] = email_cad
                st.success("Conta criada com sucesso! Verifique o seu e-mail para obter o código de confirmação.")
            except Exception as e:
                st.error(f"Erro ao criar conta: {e}")

        # Se houver um e-mail aguardando confirmação, exibe a caixa para digitar o OTP
        if "email_pendente_confirmacao" in st.session_state:
            st.markdown("---")
            st.markdown("### ✉️ Confirme o seu E-mail")
            codigo_otp = st.text_input("Digite o código de 6 dígitos enviado para o seu e-mail", key="codigo_otp_input")
            
            if st.button("Verificar Código"):
                try:
                    supabase.auth.verify_otp({
                        "email": st.session_state["email_pendente_confirmacao"],
                        "token": codigo_otp,
                        "type": "signup"
                    })
                    st.success("E-mail confirmado com sucesso! Já pode ir na aba 'Entrar' e acessar sua conta.")
                    del st.session_state["email_pendente_confirmacao"]
                except Exception as e:
                    st.error(f"Código inválido ou expirado: {e}")
                
    st.stop()

user_id_atual = st.session_state.user.id

with st.sidebar:
    st.write(f"Logado como: **{st.session_state.user.email}**")
    if st.button("🚪 Terminar Sessão"):
        supabase.auth.sign_out()
        st.session_state.user = None
        st.query_params.clear()
        st.rerun()
        
# --- FUNÇÕES DO SUPABASE ---
def carregar_transacoes():
    try:
        response = supabase.table("transactions").select("*").eq("user_id", user_id_atual).execute()
        return response.data if response.data else []
    except Exception:
        return []

def adicionar_transacao(tipo, valor, categoria, descricao, data_mov):
    try:
        supabase.table("transactions").insert({
            "user_id": user_id_atual,
            "tipo": tipo,
            "valor": float(valor),
            "categoria": categoria,
            "descricao": descricao,
            "data": data_mov
        }).execute()
    except Exception as e:
        st.error(f"Erro ao inserir transação: {e}")

def excluir_transacao(transacao_id):
    try:
        supabase.table("transactions").delete().eq("id", transacao_id).eq("user_id", user_id_atual).execute()
    except Exception as e:
        st.error(f"Erro ao excluir transação: {e}")

def carregar_gastos_fixos():
    try:
        res = supabase.table("fixed_expenses").select("*").eq("user_id", user_id_atual).order("id").execute()
        return res.data if res.data else []
    except Exception:
        return []

def adicionar_gasto_fixo(nome, valor, frequencia, categoria):
    try:
        supabase.table("fixed_expenses").insert({
            "user_id": user_id_atual,
            "nome": nome,
            "valor": float(valor),
            "frequencia": frequencia,
            "categoria": categoria
        }).execute()
    except Exception as e:
        st.error(f"Erro no Supabase (Gasto Fixo): {e}")

def editar_gasto_fixo(gasto_id, nome, valor, frequencia, categoria):
    try:
        supabase.table("fixed_expenses").update({
            "nome": nome,
            "valor": float(valor),
            "frequencia": frequencia,
            "categoria": categoria
        }).eq("id", gasto_id).eq("user_id", user_id_atual).execute()
    except Exception as e:
        st.error(f"Erro ao atualizar gasto fixo: {e}")

def excluir_gasto_fixo(gasto_id):
    try:
        supabase.table("fixed_expenses").delete().eq("id", gasto_id).eq("user_id", user_id_atual).execute()
    except Exception as e:
        st.error(f"Erro ao excluir gasto fixo: {e}")

def carregar_metas():
    try:
        res = supabase.table("goals").select("*").eq("user_id", user_id_atual).order("id").execute()
        return res.data if res.data else []
    except Exception:
        return []

def adicionar_meta(nome, valor_desejado, valor_guardado, prazo):
    try:
        supabase.table("goals").insert({
            "user_id": user_id_atual,
            "nome": nome,
            "valor_desejado": float(valor_desejado),
            "valor_guardado": float(valor_guardado),
            "prazo": prazo
        }).execute()
    except Exception as e:
        st.error(f"Erro ao adicionar meta: {e}")

def editar_meta(meta_id, nome, valor_desejado, prazo):
    try:
        supabase.table("goals").update({
            "nome": nome,
            "valor_desejado": float(valor_desejado),
            "prazo": prazo
        }).eq("id", meta_id).eq("user_id", user_id_atual).execute()
    except Exception as e:
        st.error(f"Erro ao atualizar meta: {e}")

def depositar_meta(meta_id, novo_valor_guardado):
    try:
        supabase.table("goals").update({
            "valor_guardado": float(novo_valor_guardado)
        }).eq("id", meta_id).eq("user_id", user_id_atual).execute()
    except Exception as e:
        st.error(f"Erro ao depositar na meta: {e}")

def excluir_meta(meta_id):
    try:
        supabase.table("goals").delete().eq("id", meta_id).eq("user_id", user_id_atual).execute()
    except Exception as e:
        st.error(f"Erro ao excluir meta: {e}")

def carregar_orcamentos():
    try:
        res = supabase.table("budgets").select("*").eq("user_id", user_id_atual).execute()
        return {item["categoria"]: item["limite"] for item in res.data} if res.data else {}
    except Exception:
        return {}

def salvar_orcamento(categoria, limite):
    try:
        supabase.table("budgets").upsert({
            "user_id": user_id_atual,
            "categoria": categoria,
            "limite": float(limite)
        }, on_conflict="user_id,categoria").execute()
    except Exception as e:
        st.error(f"Erro ao salvar orçamento: {e}")

def deletar_orcamento(categoria):
    try:
        supabase.table("budgets").delete().eq("categoria", categoria).eq("user_id", user_id_atual).execute()
    except Exception as e:
        st.error(f"Erro ao excluir orçamento: {e}")

st.title("💰 Meu Financeiro")

tab_inicio, tab_mov, tab_fixos, tab_metas, tab_relatorios = st.tabs(
    ["Início", "Movimentações", "Gastos Fixos", "Metas", "Relatórios"]
)

transactions = carregar_transacoes()
fixed_expenses = carregar_gastos_fixos()
goals = carregar_metas()
budgets = carregar_orcamentos()

# --- ABA 1: INÍCIO ---
with tab_inicio:
  st.subheader("Visão Geral")

  with st.expander("⚙️ Definir Limites de Orçamento por Categoria"):
    col_orc1, col_orc2 = st.columns(2)
    with col_orc1:
      cat_orc = st.selectbox("Categoria", CATEGORIAS_FIXAS, key="cat_orc_sel")
      val_orc = st.number_input(
          "Limite Mensal (R$)", min_value=0.0, format="%.2f", key="val_orc_input"
      )
      if st.button("Salvar Orçamento"):
        if val_orc > 0:
          salvar_orcamento(cat_orc, val_orc)
          st.success(f"Orçamento para '{cat_orc}' definido!")
        else:
          deletar_orcamento(cat_orc)
          st.success(f"Orçamento para '{cat_orc}' removido!")
        st.rerun()

    with col_orc2:
      st.markdown("**Orçamentos Atuais:**")
      if budgets:
        for c, v in budgets.items():
          col_b1, col_b2 = st.columns([3, 1])
          col_b1.write(f"- {c}: R$ {v:.2f}")
          if col_b2.button("❌", key=f"del_bud_{c}"):
            deletar_orcamento(c)
            st.rerun()
      else:
        st.info("Nenhum orçamento definido.")

  total_receitas = sum(t["valor"] for t in transactions if t["tipo"] == "Receita")
  total_despesas = sum(t["valor"] for t in transactions if t["tipo"] == "Despesa")
  saldo_atual = total_receitas - total_despesas

  total_fixos_mensal = 0.0
  for f in fixed_expenses:
    val = float(f["valor"])
    freq = f["frequencia"]
    if freq == "Semanal":
      total_fixos_mensal += val * 4.33
    elif freq == "Anual":
      total_fixos_mensal += val / 12.0
    else:
      total_fixos_mensal += val

  total_guardado_metas = sum(
      float(g.get("valor_guardado", 0.0)) for g in goals
  )
  valor_estimado = saldo_atual - total_fixos_mensal - total_guardado_metas

  st.metric(label="💳 Saldo Virtual", value=f"R$ {saldo_atual:.2f}")
  st.metric(
      label="✨ Valor Estimado Disponível (Livre de Fixos e Metas)",
      value=f"R$ {valor_estimado:.2f}",
  )

  col_res1, col_res2 = st.columns(2)
  col_res1.metric(label="Receitas Totais", value=f"R$ {total_receitas:.2f}")
  col_res2.metric(label="Despesas Totais", value=f"R$ {total_despesas:.2f}")

  st.markdown("### Últimas Movimentações")
  if transactions:
    for t in reversed(transactions[-4:]):
      sinal = "+ " if t["tipo"] == "Receita" else "- "
      st.write(
          f"**{t['data']}** | {t['tipo']} | {t['categoria']} ({t['descricao']}):"
          f" `{sinal}R$ {t['valor']:.2f}`"
      )
  else:
    st.info("Ainda sem movimentações registadas.")

# --- ABA 2: MOVIMENTAÇÕES ---
with tab_mov:
  st.subheader("Registar / Gerir Movimentações")

  filtro_mes = st.text_input(
      "Filtrar por Mês (MM/AAAA ou deixe em branco):",
      datetime.date.today().strftime("%m/%Y"),
  )

  with st.form("form_mov", clear_on_submit=True):
    tipo = st.selectbox("Tipo", ["Receita", "Despesa"])
    valor = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")
    categoria = st.selectbox("Categoria", CATEGORIAS_FIXAS)
    descricao = st.text_input("Descrição")
    data_mov = st.text_input(
        "Data (DD/MM/AAAA)", datetime.date.today().strftime("%d/%m/%Y")
    )

    if st.form_submit_button("Adicionar Movimentação"):
      if valor <= 0:
        st.error("Digite um valor válido!")
      else:
        adicionar_transacao(tipo, valor, categoria, descricao, data_mov)
        st.success("Movimentação registada!")
        st.rerun()

  st.markdown("### Histórico")
  if transactions:
    for t in reversed(transactions):
      if filtro_mes and not t["data"].endswith(filtro_mes):
        continue
      col_m1, col_m2 = st.columns([5, 1])
      col_m1.write(
          f"[{t['id']}] **{t['tipo']}** | {t['categoria']} | R$ {t['valor']:.2f}"
          f" | {t['data']} | *{t['descricao']}*"
      )
      if col_m2.button("Excluir", key=f"del_trans_{t['id']}"):
        excluir_transacao(t['id'])
        st.rerun()
  else:
    st.info("Sem movimentações para exibir.")

# --- ABA 3: GASTOS FIXOS ---
with tab_fixos:
  st.subheader("Gastos Fixos Recorrentes")

  with st.form("form_fixo", clear_on_submit=True):
    nome_fixo = st.text_input("Identificação (ex: Aluguel, Internet)")
    valor_fixo = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")
    freq_fixo = st.selectbox("Frequência", ["Semanal", "Mensal", "Anual"])
    cat_fixo = st.selectbox("Categoria", CATEGORIAS_FIXAS, key="cat_fixo_sel")

    if st.form_submit_button("Adicionar Gasto Fixo"):
      if not nome_fixo or valor_fixo <= 0:
        st.error("Preencha o nome e um valor válido.")
      else:
        adicionar_gasto_fixo(nome_fixo, valor_fixo, freq_fixo, cat_fixo)
        st.success("Gasto fixo cadastrado!")
        st.rerun()

  st.markdown("### Lista de Gastos Fixos")
  if fixed_expenses:
    for f in fixed_expenses:
      with st.expander(f"🔹 {f['nome']} - R$ {float(f['valor']):.2f} ({f['frequencia']})"):
        novo_nome = st.text_input("Alterar Nome", value=f["nome"], key=f"n_nome_{f['id']}")
        novo_valor = st.number_input("Alterar Valor (R$)", min_value=0.0, format="%.2f", value=float(f["valor"]), key=f"n_val_{f['id']}")
        
        freqs = ["Semanal", "Mensal", "Anual"]
        idx_freq = freqs.index(f["frequencia"]) if f["frequencia"] in freqs else 1
        nova_freq = st.selectbox("Alterar Frequência", freqs, index=idx_freq, key=f"n_freq_{f['id']}")
        
        idx_cat = CATEGORIAS_FIXAS.index(f["categoria"]) if f["categoria"] in CATEGORIAS_FIXAS else 0
        nova_cat = st.selectbox("Alterar Categoria", CATEGORIAS_FIXAS, index=idx_cat, key=f"n_cat_{f['id']}")

        col_salvar, col_excluir = st.columns(2)
        if col_salvar.button("💾 Salvar Alterações", key=f"salvar_fixo_{f['id']}"):
          editar_gasto_fixo(f["id"], novo_nome, novo_valor, nova_freq, nova_cat)
          st.success("Atualizado com sucesso!")
          st.rerun()
          
        if col_excluir.button("🗑️ Excluir Gasto", key=f"del_fixo_{f['id']}"):
          excluir_gasto_fixo(f["id"])
          st.rerun()
  else:
    st.info("Nenhum gasto fixo cadastrado.")

# --- ABA 4: METAS ---
with tab_metas:
  st.subheader("Metas de Poupança")

  with st.form("form_meta", clear_on_submit=True):
    nome_meta = st.text_input("Nome da Meta")
    val_desejado = st.number_input("Valor Desejado (R$)", min_value=0.0, format="%.2f")
    val_guardado = st.number_input("Já Guardado Inicial (R$)", min_value=0.0, format="%.2f")
    prazo_meta = st.text_input("Prazo (ex: Dezembro/2026)")

    if st.form_submit_button("Salvar Meta"):
      if not nome_meta or val_desejado <= 0:
        st.error("Preencha o nome e um valor desejado válido.")
      else:
        adicionar_meta(nome_meta, val_desejado, val_guardado, prazo_meta if prazo_meta else "Indefinido")
        st.success("Meta criada!")
        st.rerun()

  st.markdown("### Acompanhamento")
  if goals:
    for g in goals:
      val_des = float(g["valor_desejado"])
      val_gua = float(g["valor_guardado"])
      
      with st.expander(f"🎯 {g['nome']} | Guardado: R$ {val_gua:.2f} / R$ {val_des:.2f}"):
        novo_nome_meta = st.text_input("Alterar Nome", value=g["nome"], key=f"n_m_nome_{g['id']}")
        novo_val_desejado = st.number_input("Alterar Valor Desejado", min_value=0.0, format="%.2f", value=val_des, key=f"n_m_val_{g['id']}")
        novo_prazo = st.text_input("Alterar Prazo", value=g.get("prazo") or "Indefinido", key=f"n_m_prazo_{g['id']}")

        col_sm, col_em = st.columns(2)
        if col_sm.button("💾 Salvar Meta", key=f"salvar_meta_{g['id']}"):
          editar_meta(g["id"], novo_nome_meta, novo_val_desejado, novo_prazo)
          st.success("Meta atualizada!")
          st.rerun()
          
        if col_em.button("🗑️ Excluir Meta", key=f"del_meta_{g['id']}"):
          excluir_meta(g["id"])
          st.rerun()

      col_dep1, col_dep2 = st.columns([3, 1])
      add_val = col_dep1.number_input("Adicionar valor", min_value=0.0, format="%.2f", key=f"add_g_{g['id']}")
      if col_dep2.button("Depositar", key=f"btn_dep_{g['id']}"):
        if add_val > 0:
          depositar_meta(g["id"], val_gua + add_val)
          st.success("Valor adicionado!")
          st.rerun()

      st.markdown("---")
  else:
    st.info("Nenhuma meta cadastrada.")

# --- ABA 5: RELATÓRIOS ---
with tab_relatorios:
    st.subheader("Relatórios e Gráficos Interativos")

    import plotly.express as px
    import plotly.graph_objects as go

    despesas = [t for t in transactions if t["tipo"] == "Despesa"] + [
        {"categoria": f["categoria"], "valor": float(f["valor"])}
        for f in fixed_expenses
    ]

    if despesas or goals:
        col_r1, col_r2 = st.columns(2)

        with col_r1:
            if despesas:
                categorias = {}
                for d in despesas:
                    cat = d["categoria"]
                    categorias[cat] = categorias.get(cat, 0.0) + d["valor"]

                fig_pie = px.pie(
                    names=list(categorias.keys()),
                    values=list(categorias.values()),
                    title="Despesas por Categoria",
                    color_discrete_sequence=[
                        "#9b72cf",
                        "#7b52ae",
                        "#b39ddb",
                        "#d1c4e9",
                        "#e1bee7",
                        "#512da8",
                    ]
                )
                fig_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("Sem despesas para exibir.")

        with col_r2:
            if goals:
                nomes = [g["nome"] for g in goals]
                guardados = [float(g["valor_guardado"]) for g in goals]
                desejados = [float(g["valor_desejado"]) for g in goals]

                fig_bar = go.Figure(data=[
                    go.Bar(name='Valor Desejado', x=nomes, y=desejados, marker_color='#e2d7f8'),
                    go.Bar(name='Já Guardado', x=nomes, y=guardados, marker_color='#7b52ae')
                ])
                fig_bar.update_layout(
                    barmode='group',
                    title="Progresso das Metas",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("Nenhuma meta cadastrada.")
    else:
        st.info("Adicione despesas ou metas para visualizar os relatórios.")
