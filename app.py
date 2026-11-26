import datetime
import json
import os
import matplotlib.pyplot as plt
import streamlit as st

# Configuração da página
st.set_page_config(
    page_title="Meu Financeiro", page_icon="💰", layout="centered"
)

# Estilização básica com CSS personalizado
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


data = load_data()

# Navegação por abas
st.title("💰 Meu Financeiro")
tab_inicio, tab_mov, tab_fixos, tab_metas, tab_relatorios = st.tabs(
    ["Início", "Movimentações", "Gastos Fixos", "Metas", "Relatórios"]
)

# --- ABA INÍCIO ---
with tab_inicio:
  st.subheader("Resumo Financeiro")

  total_receitas = sum(
      t["valor"] for t in data["transactions"] if t["tipo"] == "Receita"
  )
  total_despesas = sum(
      t["valor"] for t in data["transactions"] if t["tipo"] == "Despesa"
  )
  saldo_atual = total_receitas - total_despesas

  col1, col2, col3 = st.columns(3)
  col1.metric("Saldo Virtual", f"R$ {saldo_atual:.2f}")
  col2.metric("Receitas", f"R$ {total_receitas:.2f}")
  col3.metric("Despesas", f"R$ {total_despesas:.2f}")

  st.markdown("### Últimas Movimentações")
  if data["transactions"]:
    ultimas = data["transactions"][-5:]
    for t in reversed(ultimas):
      sinal = "+ " if t["tipo"] == "Receita" else "- "
      st.write(
          f"**{t['data']}** - {t['categoria']} ({t['descricao']}):"
          f" `{sinal}R$ {t['valor']:.2f}`"
      )
  else:
    st.info("Ainda sem movimentações registadas.")

# --- ABA MOVIMENTAÇÕES ---
with tab_mov:
  st.subheader("Adicionar Movimentação")
  with st.form("form_mov"):
    tipo = st.selectbox("Tipo", ["Receita", "Despesa"])
    valor = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")
    categoria = st.selectbox("Categoria", CATEGORIAS_FIXAS)
    descricao = st.text_input("Descrição")
    data_mov = st.text_input(
        "Data (DD/MM/AAAA)", datetime.date.today().strftime("%d/%m/%Y")
    )

    submitted = st.form_submit_button("Salvar Movimentação")
    if submitted:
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
      st.success("Movimentação adicionada com sucesso!")
      st.rerun()

  st.markdown("### Histórico de Movimentações")
  if data["transactions"]:
    for t in reversed(data["transactions"]):
      st.write(
          f"[{t['id']}] **{t['tipo']}** | {t['categoria']} | R$ {t['valor']:.2f}"
          f" | {t['data']} | {t['descricao']}"
      )
  else:
    st.info("Sem registos.")

# --- ABA GASTOS FIXOS ---
with tab_fixos:
  st.subheader("Gastos Fixos Recorrentes")
  with st.form("form_fixo"):
    nome_fixo = st.text_input("Identificação (ex: Aluguer, Netflix)")
    valor_fixo = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")
    freq_fixo = st.selectbox("Frequência", ["Semanal", "Mensal", "Anual"])
    cat_fixo = st.selectbox("Categoria", CATEGORIAS_FIXAS, key="cat_fixo")

    sub_fixo = st.form_submit_button("Adicionar Gasto Fixo")
    if sub_fixo:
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
      st.success("Gasto fixo adicionado!")
      st.rerun()

  for f in data.get("fixed_expenses", []):
    st.write(
        f"- **{f['nome']}**: R$ {f['valor']:.2f} ({f['frequencia']}) - Categoria:"
        f" {f['categoria']}"
    )

# --- ABA METAS ---
with tab_metas:
  st.subheader("Metas de Poupança")
  with st.form("form_meta"):
    nome_meta = st.text_input("Nome da Meta")
    val_desejado = st.number_input(
        "Valor Desejado (R$)", min_value=0.0, format="%.2f"
    )
    val_guardado = st.number_input("Já Guardado (R$)", min_value=0.0, format="%.2f")
    prazo_meta = st.text_input("Prazo (ex: Dezembro/2026)")

    sub_meta = st.form_submit_button("Salvar Meta")
    if sub_meta:
      new_id = max([g.get("id", 0) for g in data["goals"]], default=0) + 1
      data["goals"].append({
          "id": new_id,
          "nome": nome_meta,
          "valor_desejado": val_desejado,
          "valor_guardado": val_guardado,
          "prazo": prazo_meta,
      })
      save_data(data)
      st.success("Meta guardada!")
      st.rerun()

  for g in data.get("goals", []):
    falta = max(0.0, g["valor_desejado"] - g["valor_guardado"])
    st.write(
        f"🎯 **{g['nome']}**: R$ {g['valor_guardado']:.2f} / R$"
        f" {g['valor_desejado']:.2f} (Falta: R$ {falta:.2f})"
    )

# --- ABA RELATÓRIOS ---
with tab_relatorios:
  st.subheader("Gráficos e Relatórios")
  despesas = [t for t in data["transactions"] if t["tipo"] == "Despesa"]

  if despesas:
    fig, ax = plt.subplots(figsize=(6, 4))
    categorias = {}
    for d in despesas:
      cat = d["categoria"]
      categorias[cat] = categorias.get(cat, 0.0) + d["valor"]

    ax.pie(
        list(categorias.values()),
        labels=list(categorias.keys()),
        autopct="%1.1f%%",
        startangle=90,
    )
    ax.set_title("Despesas por Categoria")
    st.pyplot(fig)
  else:
    st.info("Adiciona despesas para visualizar os gráficos.")

