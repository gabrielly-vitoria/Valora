import datetime
import json
import os
import matplotlib.pyplot as plt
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

# Tenta restaurar a sessão pela URL caso a página tenha sido recarregada
if st.session_state.user is None and "session_token" in st.query_params:
    try:
        token = st.query_params["session_token"]
        res = supabase.auth.refresh_session(token)
        if res.user and res.session:
            st.session_state.user = res.user
            st.query_params["session_token"] = res.session.refresh_token
    except Exception:
        # Se o token expirou ou for inválido, limpa da URL
        st.query_params.clear()

# Se ainda não estiver logado, mostra a tela de Login/Cadastro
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
                # Salva o token na URL para sobreviver ao F5
                st.query_params["session_token"] = response.session.refresh_token
                st.success("Login efetuado com sucesso!")
                st.rerun()
            except Exception as e:
                st.error("Erro ao entrar: E-mail ou senha incorretos.")
                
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
                st.success("Conta criada com sucesso! Faça login na aba 'Entrar'.")
            except Exception as e:
                st.error(f"Erro ao criar conta: {e}")
                
    st.stop()

# Se chegou aqui, o usuário está logado!
user_id_atual = st.session_state.user.id

# Botão de Logout na barra lateral (limpando a sessão e a URL)
with st.sidebar:
    st.write(f"Logado como: **{st.session_state.user.email}**")
    if st.button("🚪 Terminar Sessão"):
        supabase.auth.sign_out()
        st.session_state.user = None
        st.query_params.clear()
        st.rerun()
        
# --- FUNÇÕES DE SUPORTE AO SUPABASE (COM USER_ID REAL) ---
def carregar_transacoes_supabase():
    try:
        response = supabase.table("transactions").select("*").eq("user_id", user_id_atual).execute()
        return response.data if response.data else []
    except Exception as e:
        st.error(f"Erro ao carregar transações do Supabase: {e}")
        return []

def adicionar_transacao_supabase(tipo, valor, categoria, descricao, data_mov):
    try:
        response = supabase.table("transactions").insert({
            "user_id": user_id_atual,  # Vincula estritamente ao usuário logado
            "tipo": tipo,
            "valor": float(valor),
            "categoria": categoria,
            "descricao": descricao,
            "data": data_mov
        }).execute()
    except Exception as e:
        st.error(f"Erro detalhado do Supabase: {str(e)}")

def excluir_transacao_supabase(transacao_id):
    try:
        supabase.table("transactions").delete().eq("id", transacao_id).eq("user_id", user_id_atual).execute()
    except Exception as e:
        st.error(f"Erro ao excluir do Supabase: {e}")

# Para metas, orçamentos e gastos fixos salvos em JSON local por usuário, 
# podemos isolar o arquivo usando o ID do usuário:
FILE_NAME = f"finance_data_{user_id_atual}.json"

def load_local_data():
  if os.path.exists(FILE_NAME):
    try:
      with open(FILE_NAME, "r", encoding="utf-8") as f:
        content = json.load(f)
        return content
    except:
      pass
  return {"goals": [], "fixed_expenses": [], "budgets": {}}

def save_local_data(data):
  with open(FILE_NAME, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=4)

if "local_data" not in st.session_state:
  st.session_state.local_data = load_local_data()

local_data = st.session_state.local_data

st.title("💰 Meu Financeiro")

# Navegação por Abas
tab_inicio, tab_mov, tab_fixos, tab_metas, tab_relatorios = st.tabs(
    ["Início", "Movimentações", "Gastos Fixos", "Metas", "Relatórios"]
)

# Carregar transações do usuário logado
transactions = carregar_transacoes_supabase()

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
          local_data["budgets"][cat_orc] = val_orc
          st.success(f"Orçamento para '{cat_orc}' definido para R$ {val_orc:.2f}!")
        else:
          if cat_orc in local_data["budgets"]:
            del local_data["budgets"][cat_orc]
          st.success(f"Orçamento para '{cat_orc}' removido!")
        save_local_data(local_data)
        st.rerun()

    with col_orc2:
      st.markdown("**Orçamentos Atuais:**")
      if local_data.get("budgets"):
        for c, v in local_data["budgets"].items():
          col_b1, col_b2 = st.columns([3, 1])
          col_b1.write(f"- {c}: R$ {v:.2f}")
          if col_b2.button("❌", key=f"del_bud_{c}"):
            del local_data["budgets"][c]
            save_local_data(local_data)
            st.rerun()
      else:
        st.info("Nenhum orçamento definido.")

  total_receitas = sum(t["valor"] for t in transactions if t["tipo"] == "Receita")
  total_despesas = sum(t["valor"] for t in transactions if t["tipo"] == "Despesa")
  saldo_atual = total_receitas - total_despesas

  total_fixos_mensal = 0.0
  for f in local_data.get("fixed_expenses", []):
    val = f["valor"]
    freq = f["frequencia"]
    if freq == "Semanal":
      total_fixos_mensal += val * 4.33
    elif freq == "Anual":
      total_fixos_mensal += val / 12.0
    else:
      total_fixos_mensal += val

  total_guardado_metas = sum(
      g.get("valor_guardado", 0.0) for g in local_data.get("goals", [])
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
      "Filtrar por Mês (MM/AAAA ou deixe em branco para ver tudo):",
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

    submitted = st.form_submit_button("Adicionar Movimentação")
    if submitted:
      if valor <= 0:
        st.error("Digite um valor válido!")
      else:
        adicionar_transacao_supabase(tipo, valor, categoria, descricao, data_mov)
        st.success("Movimentação registada com sucesso!")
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
        excluir_transacao_supabase(t['id'])
        st.rerun()
  else:
    st.info("Sem movimentações para exibir.")


# --- ABA 3: GASTOS FIXOS ---
with tab_fixos:
  st.subheader("Gastos Fixos Recorrentes")

  with st.form("form_fixo", clear_on_submit=True):
    nome_fixo = st.text_input("Identificação (ex: Aluguer, Internet)")
    valor_fixo = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")
    freq_fixo = st.selectbox("Frequência", ["Semanal", "Mensal", "Anual"])
    cat_fixo = st.selectbox("Categoria", CATEGORIAS_FIXAS, key="cat_fixo_sel")

    if st.form_submit_button("Adicionar Gasto Fixo"):
      if not nome_fixo or valor_fixo <= 0:
        st.error("Preencha o nome e um valor válido.")
      else:
        new_id = (
            max([f.get("id", 0) for f in local_data["fixed_expenses"]], default=0) + 1
        )
        local_data["fixed_expenses"].append({
            "id": new_id,
            "nome": nome_fixo,
            "valor": valor_fixo,
            "frequencia": freq_fixo,
            "categoria": cat_fixo,
        })
        save_local_data(local_data)
        st.success("Gasto fixo cadastrado com sucesso!")
        st.rerun()

  st.markdown("### Lista de Gastos Fixos")
  if local_data.get("fixed_expenses"):
    for f in local_data["fixed_expenses"]:
      # Criamos colunas para o Expander ficar de um lado e o botão de excluir do outro
      col_item, col_btn = st.columns([4, 1])
      
      with col_item:
        with st.expander(f"🔹 {f['nome']} - R$ {f['valor']:.2f} ({f['frequencia']})"):
          with st.form(key=f"form_edit_fixo_{f['id']}"):
            novo_nome = st.text_input("Novo Nome", value=f["nome"])
            novo_valor = st.number_input("Novo Valor (R$)", min_value=0.0, format="%.2f", value=float(f["valor"]))
            nova_freq = st.selectbox("Nova Frequência", ["Semanal", "Mensal", "Anual"], index=["Semanal", "Mensal", "Anual"].index(f["frequencia"]))
            nova_cat = st.selectbox("Nova Categoria", CATEGORIAS_FIXAS, index=CATEGORIAS_FIXAS.index(f["categoria"]) if f["categoria"] in CATEGORIAS_FIXAS else 0)

            if st.form_submit_button("Salvar Alterações"):
              f["nome"] = novo_nome
              f["valor"] = novo_valor
              f["frequencia"] = nova_freq
              f["categoria"] = nova_cat
              save_local_data(local_data)
              st.success("Gasto fixo atualizado com sucesso!")
              st.rerun()

      with col_btn:
        # Botão de excluir isolado na sua própria coluna com chave única
        st.write("") # Pequeno ajuste visual para alinhar com o expander
        if st.button("🗑️ Excluir", key=f"del_fixo_{f['id']}"):
          local_data["fixed_expenses"] = [
              x for x in local_data["fixed_expenses"] if x["id"] != f["id"]
          ]
          save_local_data(local_data)
          st.rerun()
  else:
    st.info("Nenhum gasto fixo cadastrado.")



# --- ABA 4: METAS ---
with tab_metas:
  st.subheader("Metas de Poupança")

  with st.form("form_meta", clear_on_submit=True):
    nome_meta = st.text_input("Nome da Meta")
    val_desejado = st.number_input(
        "Valor Desejado (R$)", min_value=0.0, format="%.2f"
    )
    val_guardado = st.number_input(
        "Já Guardado Inicial (R$)", min_value=0.0, format="%.2f"
    )
    prazo_meta = st.text_input("Prazo (ex: Dezembro/2026)")

    if st.form_submit_button("Salvar Meta"):
      if not nome_meta or val_desejado <= 0:
        st.error("Preencha o nome e um valor desejado válido.")
      else:
        new_id = max([g.get("id", 0) for g in local_data["goals"]], default=0) + 1
        local_data["goals"].append({
            "id": new_id,
            "nome": nome_meta,
            "valor_desejado": val_desejado,
            "valor_guardado": val_guardado,
            "prazo": prazo_meta if prazo_meta else "Indefinido",
        })
        save_local_data(local_data)
        st.success("Meta criada com sucesso!")
        st.rerun()

  st.markdown("### Acompanhamento")
  if local_data.get("goals"):
    for g in local_data["goals"]:
      falta = max(0.0, g["valor_desejado"] - g["valor_guardado"])
      
      # Colunas para organizar o Expander de edição e o botão de excluir meta lado a lado
      col_m1, col_m2 = st.columns([4, 1])
      
      with col_m1:
        with st.expander(f"🎯 {g['nome']} | Guardado: R$ {g['valor_guardado']:.2f} / R$ {g['valor_desejado']:.2f}"):
          with st.form(key=f"form_edit_meta_{g['id']}"):
            novo_nome_meta = st.text_input("Nome da Meta", value=g["nome"])
            novo_val_desejado = st.number_input("Valor Desejado (R$)", min_value=0.0, format="%.2f", value=float(g["valor_desejado"]))
            novo_prazo = st.text_input("Prazo", value=g.get("prazo", "Indefinido"))

            if st.form_submit_button("Atualizar Meta"):
              g["nome"] = novo_nome_meta
              g["valor_desejado"] = novo_val_desejado
              g["prazo"] = novo_prazo
              save_local_data(local_data)
              st.success("Meta atualizada com sucesso!")
              st.rerun()

      with col_m2:
        st.write("")
        if st.button("🗑️ Excluir", key=f"del_meta_{g['id']}"):
          local_data["goals"] = [x for x in local_data["goals"] if x["id"] != g["id"]]
          save_local_data(local_data)
          st.rerun()

      # Área de depósito de valores na meta
      col_dep1, col_dep2 = st.columns([3, 1])
      add_val = col_dep1.number_input(
          "Adicionar valor",
          min_value=0.0,
          format="%.2f",
          key=f"add_g_{g['id']}",
      )
      if col_dep2.button("Depositar", key=f"btn_dep_{g['id']}"):
        if add_val > 0:
          g["valor_guardado"] += add_val
          save_local_data(local_data)
          st.success("Valor adicionado à meta!")
          st.rerun()

      st.markdown("---")
  else:
    st.info("Nenhuma meta cadastrada.")


# --- ABA 5: RELATÓRIOS (PLOTLY INTERATIVO) ---
with tab_relatorios:
    st.subheader("Relatórios e Gráficos Interativos")

    import plotly.express as px
    import plotly.graph_objects as go

    despesas = [t for t in transactions if t["tipo"] == "Despesa"] + [
        {"categoria": f["categoria"], "valor": f["valor"]}
        for f in local_data.get("fixed_expenses", [])
    ]

    if despesas or local_data.get("goals", []):
        col_r1, col_r2 = st.columns(2)

        # Gráfico 1: Pizza de Despesas por Categoria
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
                st.info("Sem despesas para exibir no gráfico de categorias.")

        # Gráfico 2: Barras de Progresso das Metas
        with col_r2:
            goals = local_data.get("goals", [])
            if goals:
                nomes = [g["name"] if "name" in g else g["nome"] for g in goals]
                guardados = [g["valor_guardado"] for g in goals]
                desejados = [g["valor_desejado"] for g in goals]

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
                st.info("Nenhuma meta cadastrada para exibir.")
    else:
        st.info("Adicione despesas ou metas para visualizar os relatórios interativos.")
