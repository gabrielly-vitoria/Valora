import datetime
import json
import os
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class FinanceApp:

  def __init__(self, root):
    self.root = root
    self.root.title("Meu Financeiro - Orçamentos em Branco")
    self.root.geometry("860x780")
    self.root.config(bg="#f3efff")

    self.file_name = "finance_data.json"
    self.data = self.load_data()

    self.categorias_fixas = [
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

    if "budgets" not in self.data:
      self.data["budgets"] = {}

    self.setup_styles()
    self.create_widgets()
    self.refresh_tables()

  def setup_styles(self):
    self.style = ttk.Style()
    self.style.theme_use("clam")

    self.bg_color = "#f3efff"
    self.primary_purple = "#7b52ae"

    self.style.configure(
        "TNotebook", background=self.bg_color, borderwidth=0
    )
    self.style.configure(
        "TNotebook.Tab",
        font=("Segoe UI", 10, "bold"),
        padding=[14, 8],
        background="#e2d7f8",
        foreground="#555",
    )
    self.style.map(
        "TNotebook.Tab",
        background=[("selected", self.primary_purple)],
        foreground=[("selected", "#ffffff")],
    )

    self.style.configure(
        "Treeview",
        background="#ffffff",
        foreground="#2b2b2b",
        fieldbackground="#ffffff",
        font=("Segoe UI", 9),
        rowheight=26,
    )
    self.style.configure(
        "Treeview.Heading",
        font=("Segoe UI", 10, "bold"),
        background="#e9dffc",
        foreground=self.primary_purple,
    )

  def load_data(self):
    if os.path.exists(self.file_name):
      try:
        with open(self.file_name, "r", encoding="utf-8") as f:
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
        return {
            "transactions": [],
            "goals": [],
            "fixed_expenses": [],
            "budgets": {},
        }
    return {
        "transactions": [],
        "goals": [],
        "fixed_expenses": [],
        "budgets": {},
    }

  def save_data(self):
    with open(self.file_name, "w", encoding="utf-8") as f:
      json.dump(self.data, f, ensure_ascii=False, indent=4)

  def create_widgets(self):
    self.notebook = ttk.Notebook(self.root)
    self.notebook.pack(fill="both", expand=True, padx=12, pady=12)

    self.tab_inicio = ttk.Frame(self.notebook)
    self.notebook.add(self.tab_inicio, text="  Início  ")
    self.setup_inicio_tab()

    self.tab_mov = ttk.Frame(self.notebook)
    self.notebook.add(self.tab_mov, text="  Movimentações  ")
    self.setup_mov_tab()

    self.tab_fixos = ttk.Frame(self.notebook)
    self.notebook.add(self.tab_fixos, text="  Gastos Fixos  ")
    self.setup_fixos_tab()

    self.tab_metas = ttk.Frame(self.notebook)
    self.notebook.add(self.tab_metas, text="  Metas  ")
    self.setup_metas_tab()

    self.tab_relatorios = ttk.Frame(self.notebook)
    self.notebook.add(self.tab_relatorios, text="  Relatórios  ")
    self.setup_relatorios_tab()

  def setup_inicio_tab(self):
    container = tk.Frame(self.tab_inicio, bg="#f3efff")
    container.pack(fill="both", expand=True, padx=10, pady=10)

    top_bar = tk.Frame(container, bg="#f3efff")
    top_bar.pack(fill="x", pady=5)
    tk.Label(
        top_bar,
        text="Meu Financeiro",
        font=("Segoe UI", 16, "bold"),
        bg="#f3efff",
        fg="#3a2e5c",
    ).pack(side="left")

    btn_config_orc = tk.Button(
        top_bar,
        text="⚙️ Definir Orçamentos",
        bg="#7b52ae",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        command=self.open_budget_manager,
    )
    btn_config_orc.pack(side="right")

    saldo_card = tk.Frame(container, bg="#7b52ae", padx=20, pady=15)
    saldo_card.pack(fill="x", pady=8)

    tk.Label(
        saldo_card,
        text="Saldo Virtual",
        font=("Segoe UI", 10),
        bg="#7b52ae",
        fg="#e0d4f7",
    ).pack(anchor="w")
    self.lbl_saldo_val = tk.Label(
        saldo_card,
        text="R$ 0,00",
        font=("Segoe UI", 22, "bold"),
        bg="#7b52ae",
        fg="#ffffff",
    )
    self.lbl_saldo_val.pack(anchor="w", pady=(2, 0))

    estimado_card = tk.Frame(container, bg="#ffffff", padx=15, pady=10)
    estimado_card.pack(fill="x", pady=4)
    tk.Label(
        estimado_card,
        text="Valor Estimado Disponível (Livre de Fixos e Metas):",
        font=("Segoe UI", 9),
        bg="#ffffff",
        fg="#777777",
    ).pack(anchor="w")
    self.lbl_estimado_val = tk.Label(
        estimado_card,
        text="R$ 0,00",
        font=("Segoe UI", 13, "bold"),
        bg="#ffffff",
        fg="#7b52ae",
    )
    self.lbl_estimado_val.pack(anchor="w", pady=(2, 0))

    sub_frame = tk.Frame(container, bg="#f3efff")
    sub_frame.pack(fill="x", pady=8)

    inc_frame = tk.Frame(sub_frame, bg="#eafaf1", padx=10, pady=8)
    inc_frame.pack(side="left", expand=True, fill="both", padx=(0, 5))
    tk.Label(
        inc_frame,
        text="Receitas",
        font=("Segoe UI", 9, "bold"),
        fg="#27ae60",
        bg="#eafaf1",
    ).pack(anchor="w")
    self.lbl_receitas_val = tk.Label(
        inc_frame,
        text="R$ 0,00",
        font=("Segoe UI", 12, "bold"),
        fg="#27ae60",
        bg="#eafaf1",
    )
    self.lbl_receitas_val.pack(anchor="w")

    exp_frame = tk.Frame(sub_frame, bg="#fdedec", padx=10, pady=8)
    exp_frame.pack(side="right", expand=True, fill="both", padx=(5, 0))
    tk.Label(
        exp_frame,
        text="Despesas",
        font=("Segoe UI", 9, "bold"),
        fg="#c0392b",
        bg="#fdedec",
    ).pack(anchor="w")
    self.lbl_despesas_val = tk.Label(
        exp_frame,
        text="R$ 0,00",
        font=("Segoe UI", 12, "bold"),
        fg="#c0392b",
        bg="#fdedec",
    )
    self.lbl_despesas_val.pack(anchor="w")

    tk.Label(
        container,
        text="Últimas Movimentações",
        font=("Segoe UI", 12, "bold"),
        bg="#f3efff",
        fg="#3a2e5c",
    ).pack(anchor="w", pady=(10, 5))

    self.tree_inicio = ttk.Treeview(
        container,
        columns=("Tipo", "Valor", "Data"),
        show="headings",
        height=4,
        selectmode="extended",
    )
    self.tree_inicio.heading("Tipo", text="Tipo")
    self.tree_inicio.heading("Valor", text="Valor")
    self.tree_inicio.heading("Data", text="Data")
    self.tree_inicio.column("Tipo", width=160)
    self.tree_inicio.column("Valor", width=140)
    self.tree_inicio.column("Data", width=140)
    self.tree_inicio.pack(fill="x", pady=2)

  def open_budget_manager(self):
    win = tk.Toplevel(self.root)
    win.title("Gerenciar Limites de Orçamento")
    win.geometry("420x450")
    win.config(bg="#f3efff")
    win.grab_set()

    tk.Label(
        win,
        text="Definir Limite de Gastos por Categoria",
        font=("Segoe UI", 11, "bold"),
        bg="#f3efff",
        fg="#3a2e5c",
    ).pack(pady=10)

    form = tk.Frame(win, bg="#ffffff", padx=15, pady=15)
    form.pack(fill="x", padx=15, pady=5)

    tk.Label(form, text="Categoria:", bg="#ffffff", font=("Segoe UI", 9)).grid(
        row=0, column=0, sticky="w", pady=5
    )
    cb_cat = ttk.Combobox(form, values=self.categorias_fixas, state="readonly")
    cb_cat.grid(row=0, column=1, sticky="ew", pady=5)
    if self.categorias_fixas:
      cb_cat.set(self.categorias_fixas[0])

    tk.Label(
        form, text="Valor Limite (R$):", bg="#ffffff", font=("Segoe UI", 9)
    ).grid(row=1, column=0, sticky="w", pady=5)
    ent_val = ttk.Entry(form)
    # Campo agora inicia totalmente em branco, sem "0.00"
    ent_val.grid(row=1, column=1, sticky="ew", pady=5)
    form.columnconfigure(1, weight=1)

    def salvar_orcamento():
      cat = cb_cat.get()
      val_str = ent_val.get().replace(",", ".")
      try:
        val = float(val_str)
        if val < 0:
          raise ValueError
      except ValueError:
        messagebox.showerror("Erro", "Digite um valor numérico válido!")
        return

      if val > 0:
        self.data["budgets"][cat] = val
        messagebox.showinfo(
            "Sucesso", f"Orçamento para '{cat}' definido para R$ {val:.2f}!"
        )
      else:
        if cat in self.data["budgets"]:
          del self.data["budgets"][cat]
        messagebox.showinfo("Sucesso", f"Orçamento para '{cat}' removido/zerado!")

      self.save_data()
      atualizar_lista_orc()
      ent_val.delete(0, tk.END)

    btn_salvar = tk.Button(
        form,
        text="Salvar Orçamento",
        bg="#7b52ae",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        command=salvar_orcamento,
    )
    btn_salvar.grid(row=2, column=0, columnspan=2, pady=10, sticky="ew")

    tk.Label(
        win,
        text="Orçamentos Atuais Definidos (Selecione vários para remover):",
        font=("Segoe UI", 9, "bold"),
        bg="#f3efff",
        fg="#3a2e5c",
    ).pack(anchor="w", padx=15, pady=(10, 2))

    tree_budgets = ttk.Treeview(
        win,
        columns=("Cat", "Limite"),
        show="headings",
        height=5,
        selectmode="extended",
    )
    tree_budgets.heading("Cat", text="Categoria")
    tree_budgets.heading("Limite", text="Limite Mensal")
    tree_budgets.column("Cat", width=200)
    tree_budgets.column("Limite", width=150)
    tree_budgets.pack(fill="both", expand=True, padx=15, pady=5)

    def atualizar_lista_orc():
      for row in tree_budgets.get_children():
        tree_budgets.delete(row)
      for c, v in self.data.get("budgets", {}).items():
        if v > 0:
          tree_budgets.insert("", "end", values=(c, f"R$ {v:.2f}"))

    atualizar_lista_orc()

    def remover_orcamentos_selecionados():
      selecionados = tree_budgets.selection()
      if not selecionados:
        messagebox.showwarning(
            "Aviso", "Selecione ao menos um orçamento para remover."
        )
        return

      if messagebox.askyesno(
          "Confirmar", "Deseja remover os orçamentos selecionados?"
      ):
        for sel in selecionados:
          val = tree_budgets.item(sel, "values")
          cat = val[0]
          if cat in self.data["budgets"]:
            del self.data["budgets"][cat]
        self.save_data()
        atualizar_lista_orc()
        messagebox.showinfo("Sucesso", "Orçamentos removidos com sucesso!")

    btn_rem = tk.Button(
        win,
        text="Remover Selecionados",
        bg="#e74c3c",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        command=remover_orcamentos_selecionados,
    )
    btn_rem.pack(pady=10)

  def setup_mov_tab(self):
    container = tk.Frame(self.tab_mov, bg="#f3efff")
    container.pack(fill="both", expand=True, padx=15, pady=15)

    filter_frame = tk.Frame(container, bg="#ffffff", padx=10, pady=8)
    filter_frame.pack(fill="x", pady=(0, 8))
    tk.Label(
        filter_frame,
        text="Filtrar por Mês (MM/AAAA ou 'Todos'):",
        bg="#ffffff",
        font=("Segoe UI", 9, "bold"),
    ).pack(side="left", padx=5)
    self.filtro_mes_entry = ttk.Entry(filter_frame, width=12)
    self.filtro_mes_entry.insert(0, datetime.date.today().strftime("%m/%Y"))
    self.filtro_mes_entry.pack(side="left", padx=5)

    btn_filtrar = tk.Button(
        filter_frame,
        text="Filtrar",
        bg="#7b52ae",
        fg="white",
        font=("Segoe UI", 8, "bold"),
        relief="flat",
        command=self.refresh_tables,
    )
    btn_filtrar.pack(side="left", padx=5)

    btn_limpar_filtro = tk.Button(
        filter_frame,
        text="Ver Tudo",
        bg="#ccc",
        fg="#333",
        font=("Segoe UI", 8, "bold"),
        relief="flat",
        command=lambda: (
            self.filtro_mes_entry.delete(0, tk.END),
            self.refresh_tables(),
        ),
    )
    btn_limpar_filtro.pack(side="left", padx=5)

    form_frame = tk.Frame(container, bg="#ffffff", padx=15, pady=10)
    form_frame.pack(fill="x", pady=(0, 8))

    tk.Label(
        form_frame,
        text="Nova / Editar Movimentação",
        font=("Segoe UI", 11, "bold"),
        bg="#ffffff",
        fg="#3a2e5c",
    ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 6))

    tk.Label(form_frame, text="Tipo:", bg="#ffffff", font=("Segoe UI", 9)).grid(
        row=1, column=0, sticky="w", pady=2
    )
    self.tipo_var = tk.StringVar(value="Receita")
    tipo_cb = ttk.Combobox(
        form_frame,
        textvariable=self.tipo_var,
        values=["Receita", "Despesa"],
        state="readonly",
    )
    tipo_cb.grid(row=1, column=1, sticky="ew", pady=2)

    tk.Label(
        form_frame, text="Valor (R$):", bg="#ffffff", font=("Segoe UI", 9)
    ).grid(row=2, column=0, sticky="w", pady=2)
    self.valor_entry = ttk.Entry(form_frame)
    self.valor_entry.grid(row=2, column=1, sticky="ew", pady=2)

    tk.Label(
        form_frame, text="Categoria:", bg="#ffffff", font=("Segoe UI", 9)
    ).grid(row=3, column=0, sticky="w", pady=2)
    self.cat_cb = ttk.Combobox(form_frame, values=self.categorias_fixas)
    self.cat_cb.grid(row=3, column=1, sticky="ew", pady=2)

    tk.Label(
        form_frame, text="Descrição:", bg="#ffffff", font=("Segoe UI", 9)
    ).grid(row=4, column=0, sticky="w", pady=2)
    self.desc_entry = ttk.Entry(form_frame)
    self.desc_entry.grid(row=4, column=1, sticky="ew", pady=2)

    tk.Label(
        form_frame,
        text="Data (DD/MM/AAAA):",
        bg="#ffffff",
        font=("Segoe UI", 9),
    ).grid(row=5, column=0, sticky="w", pady=2)
    self.data_entry = ttk.Entry(form_frame)
    self.data_entry.insert(0, datetime.date.today().strftime("%d/%m/%Y"))
    self.data_entry.grid(row=5, column=1, sticky="ew", pady=2)

    form_frame.columnconfigure(1, weight=1)

    btn_add = tk.Button(
        form_frame,
        text="Adicionar Movimentação",
        bg="#7b52ae",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        command=self.add_transaction,
    )
    btn_add.grid(row=6, column=0, columnspan=2, pady=(8, 0), sticky="ew")

    tk.Label(
        container,
        text="Histórico (Selecione um para editar ou vários para excluir)",
        font=("Segoe UI", 10, "bold"),
        bg="#f3efff",
        fg="#3a2e5c",
    ).pack(anchor="w", pady=(2, 2))

    self.tree_mov = ttk.Treeview(
        container,
        columns=("ID", "Tipo", "Valor", "Categoria", "Data", "Desc"),
        show="headings",
        height=5,
        selectmode="extended",
    )
    self.tree_mov.heading("ID", text="ID")
    self.tree_mov.heading("Tipo", text="Tipo")
    self.tree_mov.heading("Valor", text="Valor")
    self.tree_mov.heading("Categoria", text="Categoria")
    self.tree_mov.heading("Data", text="Data")
    self.tree_mov.heading("Desc", text="Descrição")
    self.tree_mov.column("ID", width=30)
    self.tree_mov.column("Tipo", width=80)
    self.tree_mov.column("Valor", width=90)
    self.tree_mov.column("Categoria", width=110)
    self.tree_mov.column("Data", width=80)
    self.tree_mov.column("Desc", width=120)
    self.tree_mov.pack(fill="both", expand=True, pady=2)

    btn_mov_actions = tk.Frame(container, bg="#f3efff")
    btn_mov_actions.pack(anchor="e", pady=4)

    btn_edit = tk.Button(
        btn_mov_actions,
        text="Editar Selecionada",
        bg="#f39c12",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        command=self.edit_transaction,
    )
    btn_edit.pack(side="left", padx=5)

    btn_del = tk.Button(
        btn_mov_actions,
        text="Excluir Selecionadas",
        bg="#e74c3c",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        command=self.delete_transaction,
    )
    btn_del.pack(side="left")

  def setup_fixos_tab(self):
    container = tk.Frame(self.tab_fixos, bg="#f3efff")
    container.pack(fill="both", expand=True, padx=15, pady=15)

    form_frame = tk.Frame(container, bg="#ffffff", padx=15, pady=15)
    form_frame.pack(fill="x", pady=(0, 10))

    tk.Label(
        form_frame,
        text="Cadastrar Gasto Fixo Recorrente",
        font=("Segoe UI", 12, "bold"),
        bg="#ffffff",
        fg="#3a2e5c",
    ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

    tk.Label(
        form_frame, text="Identificação:", bg="#ffffff", font=("Segoe UI", 9)
    ).grid(row=1, column=0, sticky="w", pady=4)
    self.fixo_nome_entry = ttk.Entry(form_frame)
    self.fixo_nome_entry.grid(row=1, column=1, sticky="ew", pady=4)

    tk.Label(
        form_frame, text="Valor (R$):", bg="#ffffff", font=("Segoe UI", 9)
    ).grid(row=2, column=0, sticky="w", pady=4)
    self.fixo_valor_entry = ttk.Entry(form_frame)
    self.fixo_valor_entry.grid(row=2, column=1, sticky="ew", pady=4)

    tk.Label(
        form_frame, text="Frequência:", bg="#ffffff", font=("Segoe UI", 9)
    ).grid(row=3, column=0, sticky="w", pady=4)
    self.fixo_freq_var = tk.StringVar(value="Mensal")
    freq_cb = ttk.Combobox(
        form_frame,
        textvariable=self.fixo_freq_var,
        values=["Semanal", "Mensal", "Anual"],
        state="readonly",
    )
    freq_cb.grid(row=3, column=1, sticky="ew", pady=4)

    tk.Label(
        form_frame, text="Categoria:", bg="#ffffff", font=("Segoe UI", 9)
    ).grid(row=4, column=0, sticky="w", pady=4)
    self.fixo_cat_cb = ttk.Combobox(form_frame, values=self.categorias_fixas)
    self.fixo_cat_cb.grid(row=4, column=1, sticky="ew", pady=4)

    form_frame.columnconfigure(1, weight=1)

    btn_add_fixo = tk.Button(
        form_frame,
        text="Adicionar Gasto Fixo",
        bg="#7b52ae",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        command=self.add_fixed_expense,
    )
    btn_add_fixo.grid(row=5, column=0, columnspan=2, pady=(12, 0), sticky="ew")

    tk.Label(
        container,
        text="Gastos Fixos Cadastrados",
        font=("Segoe UI", 11, "bold"),
        bg="#f3efff",
        fg="#3a2e5c",
    ).pack(anchor="w", pady=(5, 5))

    self.tree_fixos = ttk.Treeview(
        container,
        columns=("ID", "Nome", "Valor", "Frequência", "Categoria"),
        show="headings",
        height=6,
        selectmode="extended",
    )
    self.tree_fixos.heading("ID", text="ID")
    self.tree_fixos.heading("Nome", text="Nome")
    self.tree_fixos.heading("Valor", text="Valor")
    self.tree_fixos.heading("Frequência", text="Frequência")
    self.tree_fixos.heading("Categoria", text="Categoria")
    self.tree_fixos.column("ID", width=30)
    self.tree_fixos.column("Nome", width=130)
    self.tree_fixos.column("Valor", width=100)
    self.tree_fixos.column("Frequência", width=100)
    self.tree_fixos.column("Categoria", width=120)
    self.tree_fixos.pack(fill="both", expand=True, pady=5)

    btn_fixos_actions = tk.Frame(container, bg="#f3efff")
    btn_fixos_actions.pack(anchor="e", pady=5)

    btn_edit_fixo = tk.Button(
        btn_fixos_actions,
        text="Editar Selecionado",
        bg="#f39c12",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        command=self.edit_fixed_expense,
    )
    btn_edit_fixo.pack(side="left", padx=5)

    btn_del_fixo = tk.Button(
        btn_fixos_actions,
        text="Excluir Selecionados",
        bg="#e74c3c",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        command=self.delete_fixed_expense,
    )
    btn_del_fixo.pack(side="left")

  def setup_metas_tab(self):
    container = tk.Frame(self.tab_metas, bg="#f3efff")
    container.pack(fill="both", expand=True, padx=15, pady=15)

    form_frame = tk.Frame(container, bg="#ffffff", padx=15, pady=15)
    form_frame.pack(fill="x", pady=(0, 10))

    tk.Label(
        form_frame,
        text="Criar Nova Meta",
        font=("Segoe UI", 12, "bold"),
        bg="#ffffff",
        fg="#3a2e5c",
    ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

    tk.Label(
        form_frame, text="Nome da Meta:", bg="#ffffff", font=("Segoe UI", 9)
    ).grid(row=1, column=0, sticky="w", pady=4)
    self.meta_nome_entry = ttk.Entry(form_frame)
    self.meta_nome_entry.grid(row=1, column=1, sticky="ew", pady=4)

    tk.Label(
        form_frame,
        text="Valor Desejado (R$):",
        bg="#ffffff",
        font=("Segoe UI", 9),
    ).grid(row=2, column=0, sticky="w", pady=4)
    self.meta_valor_entry = ttk.Entry(form_frame)
    self.meta_valor_entry.grid(row=2, column=1, sticky="ew", pady=4)

    tk.Label(
        form_frame, text="Já Guardado (R$):", bg="#ffffff", font=("Segoe UI", 9)
    ).grid(row=3, column=0, sticky="w", pady=4)
    self.meta_guardado_entry = ttk.Entry(form_frame)
    self.meta_guardado_entry.grid(row=3, column=1, sticky="ew", pady=4)

    tk.Label(
        form_frame, text="Prazo:", bg="#ffffff", font=("Segoe UI", 9)
    ).grid(row=4, column=0, sticky="w", pady=4)
    self.meta_prazo_entry = ttk.Entry(form_frame)
    self.meta_prazo_entry.grid(row=4, column=1, sticky="ew", pady=4)

    form_frame.columnconfigure(1, weight=1)

    btn_add_meta = tk.Button(
        form_frame,
        text="Salvar Meta",
        bg="#7b52ae",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        command=self.add_goal,
    )
    btn_add_meta.grid(row=5, column=0, columnspan=2, pady=(12, 0), sticky="ew")

    tk.Label(
        container,
        text="Acompanhamento de Metas",
        font=("Segoe UI", 11, "bold"),
        bg="#f3efff",
        fg="#3a2e5c",
    ).pack(anchor="w", pady=(5, 5))

    self.tree_metas = ttk.Treeview(
        container,
        columns=("ID", "Nome", "Desejado", "Guardado", "Falta", "Prazo"),
        show="headings",
        height=5,
        selectmode="extended",
    )
    self.tree_metas.heading("ID", text="ID")
    self.tree_metas.heading("Nome", text="Nome")
    self.tree_metas.heading("Desejado", text="Desejado")
    self.tree_metas.heading("Guardado", text="Guardado")
    self.tree_metas.heading("Falta", text="Falta Fazer")
    self.tree_metas.heading("Prazo", text="Prazo")
    self.tree_metas.column("ID", width=30)
    self.tree_metas.column("Nome", width=120)
    self.tree_metas.column("Desejado", width=90)
    self.tree_metas.column("Guardado", width=90)
    self.tree_metas.column("Falta", width=90)
    self.tree_metas.column("Prazo", width=80)
    self.tree_metas.pack(fill="both", expand=True, pady=5)

    btn_metas_frame = tk.Frame(container, bg="#f3efff")
    btn_metas_frame.pack(anchor="e", pady=5)

    btn_update_goal = tk.Button(
        btn_metas_frame,
        text="Adicionar ao Guardado",
        bg="#27ae60",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        command=self.update_goal_value,
    )
    btn_update_goal.pack(side="left", padx=5)

    btn_del_meta = tk.Button(
        btn_metas_frame,
        text="Excluir Selecionadas",
        bg="#e74c3c",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        command=self.delete_goal,
    )
    btn_del_meta.pack(side="left")

  def setup_relatorios_tab(self):
    container = tk.Frame(self.tab_relatorios, bg="#f3efff")
    container.pack(fill="both", expand=True, padx=15, pady=15)

    top_frame = tk.Frame(container, bg="#f3efff")
    top_frame.pack(fill="x", pady=5)

    tk.Label(
        top_frame,
        text="Relatórios e Gráficos",
        font=("Segoe UI", 14, "bold"),
        bg="#f3efff",
        fg="#3a2e5c",
    ).pack(side="left")

    btn_refresh_charts = tk.Button(
        top_frame,
        text="Atualizar Gráficos",
        bg="#7b52ae",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        command=self.render_charts,
    )
    btn_refresh_charts.pack(side="right")

    self.chart_frame = tk.Frame(container, bg="#ffffff")
    self.chart_frame.pack(fill="both", expand=True, pady=10)

  def add_transaction(self):
    tipo = self.tipo_var.get()
    valor_str = self.valor_entry.get().replace(",", ".")
    categoria = self.cat_cb.get().strip()
    descricao = self.desc_entry.get()
    data = self.data_entry.get()

    if not valor_str or not categoria:
      messagebox.showerror(
          "Erro", "Preencha o valor e selecione/digite uma categoria!"
      )
      return

    try:
      valor = float(valor_str)
      if valor <= 0:
        raise ValueError
    except ValueError:
      messagebox.showerror("Erro", "Digite um valor numérico válido!")
      return

    if (
        tipo == "Despesa"
        and categoria in self.data.get("budgets", {})
        and self.data["budgets"][categoria] > 0
    ):
      limite = self.data["budgets"][categoria]
      gasto_atual_cat = sum(
          t["valor"]
          for t in self.data["transactions"]
          if t["tipo"] == "Despesa" and t["categoria"] == categoria
      )
      if (gasto_atual_cat + valor) > limite:
        messagebox.showwarning(
            "⚠️ Alerta de Orçamento",
            f"Atenção! Você ultrapassará o limite configurado de R$ {limite:.2f}"
            f" para a categoria '{categoria}'.",
        )

    new_id = (
        max([t.get("id", 0) for t in self.data["transactions"]], default=0) + 1
    )
    transaction = {
        "id": new_id,
        "tipo": tipo,
        "valor": valor,
        "categoria": categoria,
        "descricao": descricao,
        "data": data,
    }

    self.data["transactions"].append(transaction)
    self.save_data()
    self.refresh_tables()

    self.valor_entry.delete(0, tk.END)
    self.cat_cb.set("")
    self.desc_entry.delete(0, tk.END)
    messagebox.showinfo("Sucesso", "Movimentação registrada com sucesso!")

  def edit_transaction(self):
    selected_item = self.tree_mov.selection()
    if not selected_item or len(selected_item) > 1:
      messagebox.showwarning(
          "Aviso", "Selecione apenas UMA movimentação para editar."
      )
      return
    item_values = self.tree_mov.item(selected_item[0], "values")
    trans_id = int(item_values[0])

    trans_obj = next(
        (t for t in self.data["transactions"] if t["id"] == trans_id), None
    )
    if not trans_obj:
      return

    self.tipo_var.set(trans_obj["tipo"])
    self.valor_entry.delete(0, tk.END)
    self.valor_entry.insert(0, str(trans_obj["valor"]))
    self.cat_cb.set(trans_obj["categoria"])
    self.desc_entry.delete(0, tk.END)
    self.desc_entry.insert(0, trans_obj["descricao"])
    self.data_entry.delete(0, tk.END)
    self.data_entry.insert(0, trans_obj["data"])

    self.data["transactions"] = [
        t for t in self.data["transactions"] if t["id"] != trans_id
    ]
    self.save_data()
    self.refresh_tables()
    messagebox.showinfo(
        "Edição",
        "Dados carregados no formulário. Altere e clique em 'Adicionar"
        " Movimentação' para atualizar.",
    )

  def delete_transaction(self):
    selected_items = self.tree_mov.selection()
    if not selected_items:
      messagebox.showwarning(
          "Aviso", "Selecione ao menos uma movimentação para excluir."
      )
      return

    if messagebox.askyesno(
        "Confirmar",
        "Deseja realmente excluir todas as movimentações selecionadas?",
    ):
      ids_a_excluir = [
          int(self.tree_mov.item(item, "values")[0]) for item in selected_items
      ]
      self.data["transactions"] = [
          t for t in self.data["transactions"] if t["id"] not in ids_a_excluir
      ]
      self.save_data()
      self.refresh_tables()
      messagebox.showinfo("Sucesso", "Movimentações excluídas com sucesso!")

  def add_fixed_expense(self):
    nome = self.fixo_nome_entry.get().strip()
    valor_str = self.fixo_valor_entry.get().replace(",", ".")
    frequencia = self.fixo_freq_var.get()
    categoria = self.fixo_cat_cb.get().strip()

    if not nome or not valor_str or not categoria:
      messagebox.showerror("Erro", "Preencha todos os campos do gasto fixo!")
      return

    try:
      valor = float(valor_str)
      if valor <= 0:
        raise ValueError
    except ValueError:
      messagebox.showerror("Erro", "Digite um valor válido!")
      return

    if "fixed_expenses" not in self.data:
      self.data["fixed_expenses"] = []
    new_id = (
        max([f.get("id", 0) for f in self.data["fixed_expenses"]], default=0) + 1
    )
    fixed_expense = {
        "id": new_id,
        "nome": nome,
        "valor": valor,
        "frequencia": frequencia,
        "categoria": categoria,
    }

    self.data["fixed_expenses"].append(fixed_expense)
    self.save_data()
    self.refresh_tables()

    self.fixo_nome_entry.delete(0, tk.END)
    self.fixo_valor_entry.delete(0, tk.END)
    self.fixo_cat_cb.set("")
    messagebox.showinfo("Sucesso", "Gasto fixo cadastrado com sucesso!")

  def edit_fixed_expense(self):
    selected_item = self.tree_fixos.selection()
    if not selected_item or len(selected_item) > 1:
      messagebox.showwarning("Aviso", "Selecione apenas UM gasto fixo para editar.")
      return
    item_values = self.tree_fixos.item(selected_item[0], "values")
    fixo_id = int(item_values[0])

    fixo_obj = next(
        (f for f in self.data["fixed_expenses"] if f["id"] == fixo_id), None
    )
    if not fixo_obj:
      return

    self.fixo_nome_entry.delete(0, tk.END)
    self.fixo_nome_entry.insert(0, fixo_obj["nome"])
    self.fixo_valor_entry.delete(0, tk.END)
    self.fixo_valor_entry.insert(0, str(fixo_obj["valor"]))
    self.fixo_freq_var.set(fixo_obj["frequencia"])
    self.fixo_cat_cb.set(fixo_obj["categoria"])

    self.data["fixed_expenses"] = [
        f for f in self.data["fixed_expenses"] if f["id"] != fixo_id
    ]
    self.save_data()
    self.refresh_tables()
    messagebox.showinfo(
        "Edição",
        "Dados carregados no formulário. Altere e clique em 'Adicionar Gasto"
        " Fixo' para salvar.",
    )

  def delete_fixed_expense(self):
    selected_items = self.tree_fixos.selection()
    if not selected_items:
      messagebox.showwarning(
          "Aviso", "Selecione ao menos um gasto fixo para excluir."
      )
      return

    if messagebox.askyesno(
        "Confirmar", "Deseja realmente excluir os gastos fixos selecionados?"
    ):
      ids_a_excluir = [
          int(self.tree_fixos.item(item, "values")[0]) for item in selected_items
      ]
      self.data["fixed_expenses"] = [
          f for f in self.data["fixed_expenses"] if f["id"] not in ids_a_excluir
      ]
      self.save_data()
      self.refresh_tables()
      messagebox.showinfo("Sucesso", "Gastos fixos excluídos com sucesso!")

  def add_goal(self):
    nome = self.meta_nome_entry.get()
    desejado_str = self.meta_valor_entry.get().replace(",", ".")
    guardado_str = self.meta_guardado_entry.get().replace(",", ".")
    prazo = self.meta_prazo_entry.get()

    if not nome or not desejado_str:
      messagebox.showerror("Erro", "Preencha o nome e o valor desejado!")
      return

    try:
      desejado = float(desejado_str)
      guardado = float(guardado_str) if guardado_str else 0.0
      if desejado <= 0:
        raise ValueError
    except ValueError:
      messagebox.showerror("Erro", "Digite valores numéricos válidos!")
      return

    new_id = (
        max([g.get("id", 0) for g in self.data.get("goals", [])], default=0) + 1
    )
    goal = {
        "id": new_id,
        "nome": nome,
        "valor_desejado": desejado,
        "valor_guardado": guardado,
        "prazo": prazo if prazo else "Indefinido",
    }

    if "goals" not in self.data:
      self.data["goals"] = []
    self.data["goals"].append(goal)

    self.save_data()
    self.refresh_tables()

    self.meta_nome_entry.delete(0, tk.END)
    self.meta_valor_entry.delete(0, tk.END)
    self.meta_guardado_entry.delete(0, tk.END)
    self.meta_prazo_entry.delete(0, tk.END)
    messagebox.showinfo("Sucesso", "Meta cadastrada com sucesso!")

  def update_goal_value(self):
    selected_item = self.tree_metas.selection()
    if not selected_item or len(selected_item) > 1:
      messagebox.showwarning("Aviso", "Selecione apenas UMA meta para atualizar.")
      return
    item_values = self.tree_metas.item(selected_item[0], "values")
    goal_id = int(item_values[0])
    goal_name = item_values[1]

    adicionar_str = simpledialog.askstring(
        "Adicionar Valor à Meta",
        f"Quanto deseja ADICIONAR ao valor guardado de '{goal_name}' (R$):",
    )
    if adicionar_str is None:
      return

    try:
      valor_adicional = float(adicionar_str.replace(",", "."))
      if valor_adicional < 0:
        raise ValueError
    except ValueError:
      messagebox.showerror("Erro", "Digite um valor numérico válido!")
      return

    for g in self.data.get("goals", []):
      if g["id"] == goal_id:
        g["valor_guardado"] += valor_adicional
        break

    self.save_data()
    self.refresh_tables()
    messagebox.showinfo("Sucesso", "Valor adicionado com sucesso!")

  def delete_goal(self):
    selected_items = self.tree_metas.selection()
    if not selected_items:
      messagebox.showwarning("Aviso", "Selecione ao menos uma meta para excluir.")
      return

    if messagebox.askyesno(
        "Confirmar", "Deseja realmente excluir as metas selecionadas?"
    ):
      ids_a_excluir = [
          int(self.tree_metas.item(item, "values")[0]) for item in selected_items
      ]
      self.data["goals"] = [
          g for g in self.data["goals"] if g["id"] not in ids_a_excluir
      ]
      self.save_data()
      self.refresh_tables()
      messagebox.showinfo("Sucesso", "Metas excluídas com sucesso!")

  def refresh_tables(self):
    for row in self.tree_inicio.get_children():
      self.tree_inicio.delete(row)
    for row in self.tree_mov.get_children():
      self.tree_mov.delete(row)
    for row in self.tree_fixos.get_children():
      self.tree_fixos.delete(row)
    for row in self.tree_metas.get_children():
      self.tree_metas.delete(row)

    filtro_mes = self.filtro_mes_entry.get().strip()

    for t in reversed(self.data["transactions"]):
      if filtro_mes and not t["data"].endswith(filtro_mes):
        continue
      val_str = f"R$ {t['valor']:.2f}"
      self.tree_mov.insert(
          "",
          "end",
          values=(
              t["id"],
              t["tipo"],
              val_str,
              t["categoria"],
              t["data"],
              t["descricao"],
          ),
      )

    for t in reversed(self.data["transactions"][-3:]):
      val_str = (
          f"+ R$ {t['valor']:.2f}"
          if t["tipo"] == "Receita"
          else f"- R$ {t['valor']:.2f}"
      )
      self.tree_inicio.insert("", "end", values=(t["tipo"], val_str, t["data"]))

    for f in self.data.get("fixed_expenses", []):
      self.tree_fixos.insert(
          "",
          "end",
          values=(
              f["id"],
              f["nome"],
              f"R$ {f['valor']:.2f}",
              f["frequencia"],
              f["categoria"],
          ),
      )

    for g in self.data.get("goals", []):
      falta = max(0.0, g["valor_desejado"] - g["valor_guardado"])
      self.tree_metas.insert(
          "",
          "end",
          values=(
              g["id"],
              g["nome"],
              f"R$ {g['valor_desejado']:.2f}",
              f"R$ {g['valor_guardado']:.2f}",
              f"R$ {falta:.2f}",
              g["prazo"],
          ),
      )

    self.update_summary()
    self.render_charts()

  def update_summary(self):
    total_receitas = sum(
        t["valor"] for t in self.data["transactions"] if t["tipo"] == "Receita"
    )
    total_despesas = sum(
        t["valor"] for t in self.data["transactions"] if t["tipo"] == "Despesa"
    )
    saldo_atual = total_receitas - total_despesas

    total_fixos_mensal = 0.0
    for f in self.data.get("fixed_expenses", []):
      val = f["valor"]
      freq = f["frequencia"]
      if freq == "Semanal":
        total_fixos_mensal += val * 4.33
      elif freq == "Anual":
        total_fixos_mensal += val / 12.0
      else:
        total_fixos_mensal += val

    total_guardado_metas = sum(
        g.get("valor_guardado", 0.0) for g in self.data.get("goals", [])
    )
    valor_estimado = saldo_atual - total_fixos_mensal - total_guardado_metas

    self.lbl_receitas_val.config(text=f"R$ {total_receitas:.2f}")
    self.lbl_despesas_val.config(text=f"R$ {total_despesas:.2f}")
    self.lbl_saldo_val.config(text=f"R$ {saldo_atual:.2f}")
    self.lbl_estimado_val.config(text=f"R$ {valor_estimado:.2f}")

  def render_charts(self):
    for widget in self.chart_frame.winfo_children():
      widget.destroy()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8, 4))
    fig.patch.set_facecolor("#ffffff")

    despesas = [
        t for t in self.data["transactions"] if t["tipo"] == "Despesa"
    ] + [
        {"categoria": f["categoria"], "valor": f["valor"]}
        for f in self.data.get("fixed_expenses", [])
    ]

    if despesas:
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
    else:
      ax1.text(
          0.5,
          0.5,
          "Sem despesas cadastradas",
          horizontalalignment="center",
          verticalalignment="center",
      )
      ax1.set_title("Despesas por Categoria", fontsize=10, color="#3a2e5c")

    goals = self.data.get("goals", [])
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
          "Sem metas cadastradas",
          horizontalalignment="center",
          verticalalignment="center",
      )
      ax2.set_title("Progresso das Metas", fontsize=10, color="#3a2e5c")

    plt.tight_layout()
    canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)
    plt.close(fig)


if __name__ == "__main__":
  root = tk.Tk()
  app = FinanceApp(root)
  root.mainloop()