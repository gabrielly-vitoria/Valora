import datetime
import json
import os
import matplotlib.pyplot as plt
import streamlit as st

# ---- ADICIONE ESTAS LINHAS LOGO ABAIXO ----
from supabase import create_client, Client

url = st.secrets["supabase"]["url"]
key = st.secrets["supabase"]["key"]

@st.cache_resource
def init_supabase() -> Client:
    return create_client(url, key)

supabase: Client = init_supabase()

# Configuração da Página
st.set_page_config(
    page_title="Meu Financeiro", page_icon="💰", layout="centered"
)

# Estilização visual inspirada no tema original (tons de roxo/lilás)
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

FILE_NAME = "finance_data.json"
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


def load_data():
  if os.path.exists(FILE_NAME):
    try:
      with open(FILE_NAME, "r", encoding="utf-8") as f:
        content = json.load(f)
        if "transactions" not in content:
          content["transactions"] = []
        if "goals" not in content:
          content["goals"] = []
        if "fixed_expenses" not in content:
          content["fixed_expenses"] = []
        if "budgets" not in content:
          content["budgets"] = {}
        return content
    except:
      pass
  return {"transactions": [], "goals": [], "fixed_expenses": [], "budgets": {}}


def save_data(data):
  with open(FILE_NAME, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=4)


# Inicializar dados na sessão
if "data" not in st.session_state:
  st.session_state.data = load_data()

data = st.session_state.data

st.title("💰 Meu Financeiro")

# Navegação por Abas
tab_inicio, tab_mov, tab_fixos, tab_metas, tab_relatorios = st.tabs(
    ["Início", "Movimentações", "Gastos Fixos", "Metas", "Relatórios"]
)

# --- ABA 1: INÍCIO ---
with tab_inicio:
  st.subheader("Visão Geral")

  # Gestão de Orçamentos (Expander para substituir a janela pop-up)
  with st.expander("⚙️ Definir Limites de Orçamento por Categoria"):
    col_orc1, col_orc2 = st.columns(2)
    with col_orc1:
      cat_orc = st.selectbox("Categoria", CATEGORIAS_FIXAS, key="cat_orc_sel")
      val_orc = st.number_input(
          "Limite Mensal (R$)", min_value=0.0, format="%.2f", key="val_orc_input"
      )
      if st.button("Salvar Orçamento"):
        if val_orc > 0:
          data["budgets"][cat_orc] = val_orc
          st.success(f"Orçamento para '{cat_orc}' definido para R$ {val_orc:.2f}!")
        else:
          if cat_orc in data["budgets"]:
            del data["budgets"][cat_orc]
          st.success(f"Orçamento para '{cat_orc}' removido!")
        save_data(data)
        st.rerun()

    with col_orc2:
      st.markdown("**Orçamentos Atuais:**")
      if data.get("budgets"):
        for c, v in data["budgets"].items():
          col_b1, col_b2 = st.columns([3, 1])
          col_b1.write(f"- {c}: R$ {v:.2f}")
          if col_b2.button("❌", key=f"del_bud_{c}"):
            del data["budgets"][c]
            save_data(data)
            st.rerun()
      else:
        st.info("Nenhum orçamento definido.")

  # Cálculos de Totais
  total_receitas = sum(
      t["valor"] for t in data["transactions"] if t["tipo"] == "Receita"
  )
  total_despesas = sum(
      t["valor"] for t in data["transactions"] if t["tipo"] == "Despesa"
  )
  saldo_atual = total_receitas - total_despesas

  total_fixos_mensal = 0.0
  for f in data.get("fixed_expenses", []):
    val = f["valor"]
    freq = f["frequencia"]
    if freq == "Semanal":
      total_fixos_mensal += val * 4.33
    elif freq == "Anual":
      total_fixos_mensal += val / 12.0
    else:
      total_fixos_mensal += val

  total_guardado_metas = sum(
      g.get("valor_guardado", 0.0) for g in data.get("goals", [])
  )
  valor_estimado = saldo_atual - total_fixos_mensal - total_guardado_metas

  # Exibição de Cards Estilizados
  st.metric(label="💳 Saldo Virtual", value=f"R$ {saldo_atual:.2f}")
  st.metric(
      label="✨ Valor Estimado Disponível (Livre de Fixos e Metas)",
      value=f"R$ {valor_estimado:.2f}",
  )

  col_res1, col_res2 = st.columns(2)
  col_res1.metric(label="Receitas Totais", value=f"R$ {total_receitas:.2f}")
  col_res2.metric(label="Despesas Totais", value=f"R$ {total_despesas:.2f}")

  st.markdown("### Últimas Movimentações")
  if data["transactions"]:
    for t in reversed(data["transactions"][-4:]):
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

  # Filtro por Mês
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
        # Alerta de Orçamento
        if (
            tipo == "Despesa"
            and categoria in data.get("budgets", {})
            and data["budgets"][categoria] > 0
        ):
          limite = data["budgets"][categoria]
          gasto_atual_cat = sum(
              t["valor"]
              for t in data["transactions"]
              if t["tipo"] == "Despesa" and t["categoria"] == categoria
          )
          if (gasto_atual_cat + valor) > limite:
            st.warning(
                f"⚠️ Atenção! Vai ultrapassar o limite configurado de R$"
                f" {limite:.2f} para a categoria '{categoria}'."
            )

        new_id = (
            max([t.get("id", 0) for t in data["transactions"]], default=0) + 1
        )
        data["transactions"].append({
            "id": new_id,
            "tipo": tipo,
            "valor": valor,
            "categoria": categoria,
            "descricao": descricao,
            "data": data_mov,
        })
        save_data(data)
        st.success("Movimentação registada com sucesso!")
        st.rerun()

  st.markdown("### Histórico")
  if data["transactions"]:
    for t in reversed(data["transactions"]):
      if filtro_mes and not t["data"].endswith(filtro_mes):
        continue
      col_m1, col_m2 = st.columns([5, 1])
      col_m1.write(
          f"[{t['id']}] **{t['tipo']}** | {t['categoria']} | R$ {t['valor']:.2f}"
          f" | {t['data']} | *{t['descricao']}*"
      )
      if col_m2.button("Excluir", key=f"del_trans_{t['id']}"):
        data["transactions"] = [
            x for x in data["transactions"] if x["id"] != t["id"]
        ]
        save_data(data)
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
            max([f.get("id", 0) for f in data["fixed_expenses"]], default=0) + 1
        )
        data["fixed_expenses"].append({
            "id": new_id,
            "nome": nome_fixo,
            "valor": valor_fixo,
            "frequencia": freq_fixo,
            "categoria": cat_fixo,
        })
        save_data(data)
        st.success("Gasto fixo cadastrado com sucesso!")
        st.rerun()

  st.markdown("### Lista de Gastos Fixos")
  if data.get("fixed_expenses"):
    for f in data["fixed_expenses"]:
      col_f1, col_f2 = st.columns([5, 1])
      col_f1.write(
          f"🔹 **{f['nome']}** - R$ {f['valor']:.2f} ({f['frequencia']}) |"
          f" {f['categoria']}"
      )
      if col_f2.button("Excluir", key=f"del_fixo_{f['id']}"):
        data["fixed_expenses"] = [
            x for x in data["fixed_expenses"] if x["id"] != f["id"]
        ]
        save_data(data)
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
        new_id = max([g.get("id", 0) for g in data["goals"]], default=0) + 1
        data["goals"].append({
            "id": new_id,
            "nome": nome_meta,
            "valor_desejado": val_desejado,
            "valor_guardado": val_guardado,
            "prazo": prazo_meta if prazo_meta else "Indefinido",
        })
        save_data(data)
        st.success("Meta criada com sucesso!")
        st.rerun()

  st.markdown("### Acompanhamento")
  if data.get("goals"):
    for g in data["goals"]:
      falta = max(0.0, g["valor_desejado"] - g["valor_guardado"])
      st.write(
          f"🎯 **{g['nome']}** | Desejado: R$ {g['valor_desejado']:.2f} |"
          f" Guardado: **R$ {g['valor_guardado']:.2f}** | Falta: R$ {falta:.2f}"
          f" | Prazo: {g['prazo']}"
      )

      col_g1, col_g2 = st.columns([3, 1])
      add_val = col_g1.number_input(
          "Adicionar valor",
          min_value=0.0,
          format="%.2f",
          key=f"add_g_{g['id']}",
      )
      if col_g2.button("Depositar", key=f"btn_dep_{g['id']}"):
        if add_val > 0:
          g["valor_guardado"] += add_val
          save_data(data)
          st.success("Valor adicionado à meta!")
          st.rerun()

      if st.button("Excluir Meta", key=f"del_meta_{g['id']}"):
        data["goals"] = [x for x in data["goals"] if x["id"] != g["id"]]
        save_data(data)
        st.rerun()
      st.markdown("---")
  else:
    st.info("Nenhuma meta cadastrada.")


# --- ABA 5: RELATÓRIOS ---
with tab_relatorios:
  st.subheader("Relatórios e Gráficos")

  despesas = [t for t in data["transactions"] if t["tipo"] == "Despesa"] + [
      {"categoria": f["categoria"], "valor": f["valor"]}
      for f in data.get("fixed_expenses", [])
  ]

  if despesas:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    fig.patch.set_facecolor("#ffffff")

    # Gráfico de Pizza (Despesas por Categoria)
    categorias = {}
    for d in despesas:
      cat = d["categoria"]
      categorias[cat] = categorias.get(cat, 0.0) + d["valor"]

    ax1.pie(
        list(categorias.values()),
        labels=list(categorias.keys()),
        autopct="%1.1f%%",
        startangle=90,
        colors=[
            "#9b72cf",
            "#7b52ae",
            "#b39ddb",
            "#d1c4e9",
            "#e1bee7",
            "#512da8",
        ],
    )
    ax1.set_title("Despesas Totais por Categoria", fontsize=10, color="#3a2e5c")

    # Gráfico de Barras (Progresso das Metas)
    goals = data.get("goals", [])
    if goals:
      nomes = [g["nome"] for g in goals]
      guardados = [g["valor_guardado"] for g in goals]
      desejados = [g["valor_desejado"] for g in goals]

      x = range(len(nomes))
      ax2.bar(x, desejados, label="Desejado", color="#e2d7f8", width=0.4)
      ax2.bar(
          [i + 0.2 for i in x],
          guardados,
          label="Guardado",
          color="#7b52ae",
          width=0.4,
      )
      ax2.set_xticks([i + 0.1 for i in x])
      ax2.set_xticklabels(nomes, rotation=15, fontsize=8)
      ax2.set_title("Progresso das Metas", fontsize=10, color="#3a2e5c")
      ax2.legend(fontsize=8)
    else:
      ax2.text(
          0.5,
          0.5,
          "Sem metas",
          horizontalalignment="center",
          verticalalignment="center",
      )
      ax2.set_title("Progresso das Metas", fontsize=10, color="#3a2e5c")

    plt.tight_layout()
    st.pyplot(fig)
  else:
    st.info(
        "Adiciona despesas ou gastos fixos para visualizar os relatórios e"
        " gráficos."
    )
