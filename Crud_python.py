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


# ---------------- FUNÇÕES CRUD ----------------
def cadastrar():
    nome = entry_nome.get()
    descricao = entry_descricao.get()
    carga = entry_carga.get()
    totaulas = entry_totaulas.get()
    ano = entry_ano.get()
    professor = entry_professor.get()

    if not nome or not descricao or not carga or not totaulas or not ano or not professor:
        messagebox.showwarning("Aviso", "Preencha todos os campos!")
        return

    try:
        conexao = conectar()
        cursor = conexao.cursor()
        comando = """INSERT INTO cursos 
                     (nome, descricao, carga, totaulas, ano, professor) 
                     VALUES (%s, %s, %s, %s, %s, %s)"""
        cursor.execute(comando, (nome, descricao, carga, totaulas, ano, professor))
        conexao.commit()
        cursor.close()
        conexao.close()
        messagebox.showinfo("Sucesso", "Curso cadastrado com sucesso!")
        limpar_campos_cadastro()
    except Exception as e:
        messagebox.showerror("Erro", str(e))


def listar():
    for item in tree.get_children():
        tree.delete(item)

    try:
        conexao = conectar()
        cursor = conexao.cursor()
        cursor.execute("SELECT * FROM cursos")
        for row in cursor.fetchall():
            tree.insert("", "end", values=row)
        cursor.close()
        conexao.close()
    except Exception as e:
        messagebox.showerror("Erro", str(e))


def deletar():
    selecionado = tree.selection()
    if not selecionado:
        messagebox.showwarning("Aviso", "Selecione um curso para excluir!")
        return

    item = tree.item(selecionado)
    idcurso = item["values"][0]

    try:
        conexao = conectar()
        cursor = conexao.cursor()
        cursor.execute("DELETE FROM cursos WHERE idcurso = %s", (idcurso,))
        conexao.commit()
        cursor.close()
        conexao.close()
        messagebox.showinfo("Sucesso", "Curso deletado!")
        listar()
    except Exception as e:
        messagebox.showerror("Erro", str(e))


def atualizar():
    idcurso = entry_id_update.get()
    nome = entry_nome_update.get()
    descricao = entry_descricao_update.get()
    carga = entry_carga_update.get()
    totaulas = entry_totaulas_update.get()
    ano = entry_ano_update.get()
    professor = entry_professor_update.get()

    if not idcurso:
        messagebox.showwarning("Aviso", "Informe o ID do curso para atualizar!")
        return

    try:
        conexao = conectar()
        cursor = conexao.cursor()
        comando = """UPDATE cursos 
                     SET nome=%s, descricao=%s, carga=%s, totaulas=%s, ano=%s, professor=%s 
                     WHERE idcurso=%s"""
        cursor.execute(comando, (nome, descricao, carga, totaulas, ano, professor, idcurso))
        conexao.commit()
        cursor.close()
        conexao.close()
        messagebox.showinfo("Sucesso", "Curso atualizado!")
    except Exception as e:
        messagebox.showerror("Erro", str(e))


# ---------------- INTERFACE ----------------
ctk.set_appearance_mode("dark")  # "light" ou "dark"
ctk.set_default_color_theme("blue")  # cores: blue, dark-blue, green

root = ctk.CTk()
root.title("Sistema de Cadastro de Cursos")
root.geometry("950x650")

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
    global entry_nome, entry_descricao, entry_carga, entry_totaulas, entry_ano, entry_professor

    tk_frame = ctk.CTkFrame(conteudo_frame)
    tk_frame.pack(pady=20)

    campos = ["Nome", "Descrição", "Carga", "Total de Aulas", "Ano", "Professor"]
    entries = []
    for i, texto in enumerate(campos):
        ctk.CTkLabel(tk_frame, text=texto).grid(row=i, column=0, padx=10, pady=10, sticky="e")
        entry = ctk.CTkEntry(tk_frame, width=300)
        entry.grid(row=i, column=1, padx=10, pady=10)
        entries.append(entry)

    entry_nome, entry_descricao, entry_carga, entry_totaulas, entry_ano, entry_professor = entries

    ctk.CTkButton(tk_frame, text="Cadastrar Curso", command=cadastrar).grid(row=len(campos), columnspan=2, pady=20)


def limpar_campos_cadastro():
    entry_nome.delete(0, "end")
    entry_descricao.delete(0, "end")
    entry_carga.delete(0, "end")
    entry_totaulas.delete(0, "end")
    entry_ano.delete(0, "end")
    entry_professor.delete(0, "end")


# -------- LISTAR --------
def tela_listar():
    limpar_conteudo()
    global tree
    colunas = ("ID", "Nome", "Descrição", "Carga", "Total Aulas", "Ano", "Professor")
    tree = ttk.Treeview(conteudo_frame, columns=colunas, show="headings", height=20)

    # Função para ordenar colunas
    def ordenar(col, reverse=False):
        dados = [(tree.set(k, col), k) for k in tree.get_children("")]
        try:
            dados.sort(key=lambda t: int(t[0]), reverse=reverse)  # numérico
        except ValueError:
            dados.sort(key=lambda t: t[0].lower(), reverse=reverse)  # texto

        for index, (val, k) in enumerate(dados):
            tree.move(k, "", index)

        tree.heading(col, command=lambda: ordenar(col, not reverse))  # alterna asc/desc

    for col in colunas:
        tree.heading(col, text=col, command=lambda _col=col: ordenar(_col, False))
        tree.column(col, width=120)

    tree.pack(expand=True, fill="both", padx=10, pady=10)

    ctk.CTkButton(conteudo_frame, text="Recarregar", command=listar).pack(pady=10)
    listar()


# -------- ATUALIZAR --------
def tela_atualizar():
    limpar_conteudo()
    global entry_id_update, entry_nome_update, entry_descricao_update, entry_carga_update, entry_totaulas_update, entry_ano_update, entry_professor_update

    tk_frame = ctk.CTkFrame(conteudo_frame)
    tk_frame.pack(pady=20)

    campos = ["ID do Curso", "Nome", "Descrição", "Carga", "Total de Aulas", "Ano", "Professor"]
    entries = []
    for i, texto in enumerate(campos):
        ctk.CTkLabel(tk_frame, text=texto).grid(row=i, column=0, padx=10, pady=10, sticky="e")
        entry = ctk.CTkEntry(tk_frame, width=300)
        entry.grid(row=i, column=1, padx=10, pady=10)
        entries.append(entry)

    entry_id_update, entry_nome_update, entry_descricao_update, entry_carga_update, entry_totaulas_update, entry_ano_update, entry_professor_update = entries

    ctk.CTkButton(tk_frame, text="Atualizar Curso", command=atualizar).grid(row=len(campos), columnspan=2, pady=20)


# -------- DELETAR --------
def tela_deletar():
    limpar_conteudo()
    tela_listar()
    ctk.CTkButton(conteudo_frame, text="Deletar Selecionado", command=deletar).pack(pady=10)


# Botões do menu lateral
ctk.CTkButton(menu_frame, text="Cadastrar", command=tela_cadastro, width=180).pack(pady=20)
ctk.CTkButton(menu_frame, text="Listar", command=tela_listar, width=180).pack(pady=20)
ctk.CTkButton(menu_frame, text="Atualizar", command=tela_atualizar, width=180).pack(pady=20)
ctk.CTkButton(menu_frame, text="Deletar", command=tela_deletar, width=180).pack(pady=20)

root.mainloop()
