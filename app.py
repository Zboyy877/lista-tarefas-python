import tkinter as tk
from tkinter import font
import json
import os

arquivo_json = "tarefas.json"

janela = tk.Tk()
janela.title("Lista de Tarefas")
janela.geometry("420x560")

fonte_normal = font.Font(size=10)
fonte_riscada = font.Font(size=10, overstrike=True)

tema_escuro = True


# =========================
# CARREGAR CONFIGURAÇÃO JSON
# =========================

def carregar_json():

    if not os.path.exists(arquivo_json):

        return {"tema": "escuro", "tarefas": []}

    with open(arquivo_json, "r", encoding="utf-8") as arquivo:

        try:

            return json.load(arquivo)

        except:

            return {"tema": "escuro", "tarefas": []}


# =========================
# SALVAR JSON COMPLETO
# =========================

def salvar_json():

    tarefas = []

    itens = lista.get(0, tk.END)

    for item in itens:

        tarefas.append({

            "texto": item[2:],

            "concluida": item.startswith("☑")

        })

    dados = {

        "tema": "escuro" if tema_escuro else "claro",

        "tarefas": tarefas

    }

    with open(arquivo_json, "w", encoding="utf-8") as arquivo:

        json.dump(dados, arquivo, indent=4, ensure_ascii=False)


# =========================
# CONTADOR
# =========================

def atualizar_contador():

    tarefas = lista.get(0, tk.END)

    pendentes = 0

    for tarefa in tarefas:

        if tarefa.startswith("☐"):

            pendentes += 1

    contador_label.config(

        text=f"Tarefas pendentes: {pendentes}"

    )


# =========================
# TEMA
# =========================

def aplicar_tema():

    global cor_fundo
    global cor_texto
    global cor_lista
    global cor_botao
    global cor_botao_hover

    if tema_escuro:

        cor_fundo = "#1e1e1e"
        cor_texto = "#ffffff"
        cor_lista = "#2b2b2b"
        cor_botao = "#3c3f41"
        cor_botao_hover = "#505357"

    else:

        cor_fundo = "#f5f5f5"
        cor_texto = "#000000"
        cor_lista = "#ffffff"
        cor_botao = "#d6d6d6"
        cor_botao_hover = "#bfbfbf"

    atualizar_interface()


def atualizar_interface():

    janela.configure(bg=cor_fundo)

    entrada.configure(

        bg=cor_lista,

        fg=cor_texto,

        insertbackground=cor_texto

    )

    lista.configure(

        bg=cor_lista,

        fg=cor_texto

    )

    contador_label.configure(

        bg=cor_fundo,

        fg=cor_texto

    )

    for botao in botoes:

        botao.configure(

            bg=cor_botao,

            fg=cor_texto,

            activebackground=cor_botao_hover

        )


def alternar_tema():

    global tema_escuro

    tema_escuro = not tema_escuro

    aplicar_tema()

    salvar_json()


# =========================
# INTERFACE
# =========================

entrada = tk.Entry(janela, width=30)
entrada.pack(pady=10)

lista = tk.Listbox(janela, width=40)
lista.pack(pady=10)

contador_label = tk.Label(

    janela,

    text="Tarefas pendentes: 0",

    font=("Arial", 10, "bold")

)

contador_label.pack(pady=5)


# =========================
# FUNÇÕES TAREFA
# =========================

def adicionar():

    tarefa = entrada.get()

    if tarefa != "":

        lista.insert(

            tk.END,

            "☐ " + tarefa

        )

        entrada.delete(0, tk.END)

        salvar_json()

        atualizar_contador()


def remover():

    selecionado = lista.curselection()

    if selecionado:

        lista.delete(selecionado)

        salvar_json()

        atualizar_contador()


def concluir():

    selecionado = lista.curselection()

    if selecionado:

        index = selecionado[0]

        texto = lista.get(index)

        if texto.startswith("☐"):

            novo = texto.replace("☐", "☑", 1)

            lista.delete(index)

            lista.insert(index, novo)

            lista.itemconfig(index, font=fonte_riscada)

        else:

            novo = texto.replace("☑", "☐", 1)

            lista.delete(index)

            lista.insert(index, novo)

            lista.itemconfig(index, font=fonte_normal)

        salvar_json()

        atualizar_contador()


def limpar_concluidas():

    tarefas = lista.get(0, tk.END)

    lista.delete(0, tk.END)

    for tarefa in tarefas:

        if not tarefa.startswith("☑"):

            lista.insert(tk.END, tarefa)

    salvar_json()

    atualizar_contador()


# =========================
# BOTÕES
# =========================

botoes = []

def criar_botao(texto, comando):

    botao = tk.Button(

        janela,

        text=texto,

        command=comando,

        relief="flat",

        width=22

    )

    botao.pack(pady=5)

    botoes.append(botao)


criar_botao("Adicionar", adicionar)

criar_botao("Remover", remover)

criar_botao("Concluir tarefa ✔", concluir)

criar_botao("Limpar concluídas 🧹", limpar_concluidas)

criar_botao("Alternar tema 🌙☀️", alternar_tema)


# =========================
# INICIAR APP
# =========================

dados = carregar_json()

tema_escuro = dados["tema"] == "escuro"

aplicar_tema()

for tarefa in dados["tarefas"]:

    if tarefa["concluida"]:

        lista.insert(tk.END, "☑ " + tarefa["texto"])

        lista.itemconfig(tk.END, font=fonte_riscada)

    else:

        lista.insert(tk.END, "☐ " + tarefa["texto"])


atualizar_contador()

janela.mainloop()