import customtkinter as ctk
from tkinter import ttk, messagebox
import mysql.connector


# ---------------- FUNÇÃO DE CONEXÃO ----------------
def conectar():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='cadastro',
    )


# ---------------- FUNÇÕES AUXILIARES ----------------
def carregar_tabelas():
    """Retorna todas as tabelas do banco"""
    try:
        conexao = conectar()
        cursor = conexao.cursor()
        cursor.execute("SHOW TABLES")
        tabelas = [t[0] for t in cursor.fetchall()]
        cursor.close()
        conexao.close()
        return tabelas
    except Exception as e:
        messagebox.showerror("Erro", str(e))
        return []


def carregar_campos(tabela):
    """Retorna as colunas da tabela (exceto AUTO_INCREMENT)"""
    try:
        conexao = conectar()
        cursor = conexao.cursor()
        cursor.execute(f"DESCRIBE {tabela}")
        colunas = cursor.fetchall()
        cursor.close()
        conexao.close()

        # Ignora AUTO_INCREMENT
        campos = [c[0] for c in colunas if "auto_increment" not in c[5].lower()]
        return campos
    except Exception as e:
        messagebox.showerror("Erro", str(e))
        return []


# ---------------- FUNÇÕES CRUD ----------------
def cadastrar(tabela, entries, campos):
    valores = [entries[c].get() for c in campos]
    if not tabela:
        messagebox.showwarning("Aviso", "Selecione uma tabela!")
        return
    if not all(valores):
        messagebox.showwarning("Aviso", "Preencha todos os campos!")
        return

    try:
        conexao = conectar()
        cursor = conexao.cursor()
        placeholders = ", ".join(["%s"] * len(campos))
        comando = f"INSERT INTO {tabela} ({', '.join(campos)}) VALUES ({placeholders})"
        cursor.execute(comando, tuple(valores))
        conexao.commit()
        cursor.close()
        conexao.close()
        messagebox.showinfo("Sucesso", f"Registro cadastrado em '{tabela}' com sucesso!")
        for c in campos:
            entries[c].delete(0, "end")
    except Exception as e:
        messagebox.showerror("Erro", str(e))


def listar(tree, tabela):
    for item in tree.get_children():
        tree.delete(item)

    if not tabela:
        return

    try:
        conexao = conectar()
        cursor = conexao.cursor()
        cursor.execute(f"SELECT * FROM {tabela}")
        colunas = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()

        # Atualiza cabeçalhos dinamicamente
        tree["columns"] = colunas
        tree["show"] = "headings"
        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=120)

        for row in rows:
            tree.insert("", "end", values=row)

        cursor.close()
        conexao.close()
    except Exception as e:
        messagebox.showerror("Erro", str(e))


def deletar(tree, tabela):
    if not tabela:
        messagebox.showwarning("Aviso", "Selecione uma tabela!")
        return

    selecionado = tree.selection()
    if not selecionado:
        messagebox.showwarning("Aviso", "Selecione um registro para excluir!")
        return

    item = tree.item(selecionado)
    valores = item["values"]

    try:
        conexao = conectar()
        cursor = conexao.cursor()
        # Usa a primeira coluna como chave primária
        pk_col = tree["columns"][0]
        cursor.execute(f"DELETE FROM {tabela} WHERE {pk_col} = %s", (valores[0],))
        conexao.commit()
        cursor.close()
        conexao.close()
        messagebox.showinfo("Sucesso", f"Registro deletado de '{tabela}'!")
        listar(tree, tabela)
    except Exception as e:
        messagebox.showerror("Erro", str(e))


def atualizar(tabela, entries, campos):
    if not tabela:
        messagebox.showwarning("Aviso", "Selecione uma tabela!")
        return

    valores = [entries[c].get() for c in campos]

    if not valores[0]:
        messagebox.showwarning("Aviso", "Informe o ID (primeira coluna) para atualizar!")
        return

    try:
        conexao = conectar()
        cursor = conexao.cursor()
        pk = campos[0]  # usa a primeira coluna como chave primária
        set_clause = ", ".join([f"{c}=%s" for c in campos[1:]])
        comando = f"UPDATE {tabela} SET {set_clause} WHERE {pk}=%s"
        cursor.execute(comando, tuple(valores[1:] + [valores[0]]))
        conexao.commit()
        cursor.close()
        conexao.close()
        messagebox.showinfo("Sucesso", f"Registro atualizado em '{tabela}'!")
    except Exception as e:
        messagebox.showerror("Erro", str(e))


# ---------------- INTERFACE ----------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

root = ctk.CTk()
root.title("Sistema de Cadastro - Multi Tabelas")
root.geometry("1100x700")

# Menu lateral
menu_frame = ctk.CTkFrame(root, width=200, corner_radius=10)
menu_frame.pack(side="left", fill="y", padx=10, pady=10)

conteudo_frame = ctk.CTkFrame(root, corner_radius=10)
conteudo_frame.pack(side="right", expand=True, fill="both", padx=10, pady=10)


def limpar_conteudo():
    for widget in conteudo_frame.winfo_children():
        widget.destroy()


# -------- CADASTRO --------
def tela_cadastro():
    limpar_conteudo()

    tabelas = carregar_tabelas()
    combo = ctk.CTkComboBox(conteudo_frame, values=tabelas)
    combo.pack(pady=10)

    form_frame = ctk.CTkFrame(conteudo_frame)
    form_frame.pack(pady=20)

    entries = {}

    def montar_form():
        for widget in form_frame.winfo_children():
            widget.destroy()
        entries.clear()
        tabela = combo.get()
        if not tabela:
            return
        campos = carregar_campos(tabela)
        for i, c in enumerate(campos):
            ctk.CTkLabel(form_frame, text=c).grid(row=i, column=0, padx=10, pady=10, sticky="e")
            entry = ctk.CTkEntry(form_frame, width=300)
            entry.grid(row=i, column=1, padx=10, pady=10)
            entries[c] = entry
        ctk.CTkButton(form_frame, text="Cadastrar",
                      command=lambda: cadastrar(tabela, entries, campos)).grid(row=len(campos), columnspan=2, pady=20)

    combo.configure(command=lambda _: montar_form())

    if tabelas:  # já abre com a primeira tabela
        combo.set(tabelas[0])
        montar_form()


# -------- LISTAR --------
def tela_listar():
    limpar_conteudo()

    tabelas = carregar_tabelas()
    combo = ctk.CTkComboBox(conteudo_frame, values=tabelas)
    combo.pack(pady=10)

    tree = ttk.Treeview(conteudo_frame, height=20)
    tree.pack(expand=True, fill="both", padx=10, pady=10)

    ctk.CTkButton(conteudo_frame, text="Recarregar",
                  command=lambda: listar(tree, combo.get())).pack(pady=10)

    if tabelas:  # já mostra a primeira tabela ao abrir
        combo.set(tabelas[0])
        listar(tree, tabelas[0])


# -------- ATUALIZAR --------
def tela_atualizar():
    limpar_conteudo()

    tabelas = carregar_tabelas()
    combo = ctk.CTkComboBox(conteudo_frame, values=tabelas)
    combo.pack(pady=10)

    form_frame = ctk.CTkFrame(conteudo_frame)
    form_frame.pack(pady=20)

    entries = {}

    def montar_form():
        for widget in form_frame.winfo_children():
            widget.destroy()
        entries.clear()
        tabela = combo.get()
        if not tabela:
            return
        campos = carregar_campos(tabela)
        for i, c in enumerate(campos):
            ctk.CTkLabel(form_frame, text=c).grid(row=i, column=0, padx=10, pady=10, sticky="e")
            entry = ctk.CTkEntry(form_frame, width=300)
            entry.grid(row=i, column=1, padx=10, pady=10)
            entries[c] = entry
        ctk.CTkButton(form_frame, text="Atualizar",
                      command=lambda: atualizar(tabela, entries, campos)).grid(row=len(campos), columnspan=2, pady=20)

    combo.configure(command=lambda _: montar_form())

    if tabelas:  # já abre com a primeira tabela
        combo.set(tabelas[0])
        montar_form()


# -------- DELETAR --------
def tela_deletar():
    limpar_conteudo()

    tabelas = carregar_tabelas()
    combo = ctk.CTkComboBox(conteudo_frame, values=tabelas)
    combo.pack(pady=10)

    tree = ttk.Treeview(conteudo_frame, height=20)
    tree.pack(expand=True, fill="both", padx=10, pady=10)
    
    ctk.CTkButton(conteudo_frame, text="Recarregar",
                  command=lambda: listar(tree, combo.get())).pack(pady=10)
    ctk.CTkButton(conteudo_frame, text="Deletar Selecionado",
                  command=lambda: deletar(tree, combo.get())).pack(pady=10)

    if tabelas:  # já abre com a primeira tabela
        combo.set(tabelas[0])
        listar(tree, tabelas[0])


# Botões do menu lateral
ctk.CTkButton(menu_frame, text="Cadastrar", command=tela_cadastro, width=180).pack(pady=20)
ctk.CTkButton(menu_frame, text="Listar", command=tela_listar, width=180).pack(pady=20)
ctk.CTkButton(menu_frame, text="Atualizar", command=tela_atualizar, width=180).pack(pady=20)
ctk.CTkButton(menu_frame, text="Deletar", command=tela_deletar, width=180).pack(pady=20)

root.mainloop()
