import tkinter as tk
import json
import os
from datetime import datetime
from tkcalendar import DateEntry


APP_VERSION = "2.9"
import sys
import os

def caminho_recurso(relativo):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relativo)


ARQUIVO_DADOS = caminho_recurso("dados.json")


# =========================
# PLACEHOLDER PROFISSIONAL
# =========================

def aplicar_placeholder(entry, texto):

    entry.insert(0, texto)
    entry.config(fg="gray")

    def on_focus_in(event):

        if entry.get() == texto:

            entry.delete(0, tk.END)
            entry.config(fg="black")

    def on_focus_out(event):

        if entry.get() == "":

            entry.insert(0, texto)
            entry.config(fg="gray")

    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)


# =========================
# CARREGAR DADOS
# =========================

def carregar_dados():

    if os.path.exists(ARQUIVO_DADOS):

        with open(ARQUIVO_DADOS, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)

    return {

        "tarefas": [],
        "tema_escuro": True

    }


dados = carregar_dados()

tarefas = dados["tarefas"]
tema_escuro = dados["tema_escuro"]

prioridade_atual = "Intermediário"
categoria_atual = "Pessoal"
filtro_atual = "todas"
texto_busca = ""


# =========================
# CORES PRIORIDADE
# =========================

cores_prioridade = {

    "Não muito importante": "#2ecc71",
    "Intermediário": "#f1c40f",
    "Muito importante": "#e74c3c"

}


# =========================
# SALVAR
# =========================

def salvar_dados():

    dados["tarefas"] = tarefas
    dados["tema_escuro"] = tema_escuro

    with open(ARQUIVO_DADOS, "w", encoding="utf-8") as arquivo:

        json.dump(
            dados,
            arquivo,
            indent=4,
            ensure_ascii=False
        )


# =========================
# BUSCA
# =========================

def atualizar_busca(event=None):

    global texto_busca

    texto_busca = entrada_busca.get()

    atualizar_lista()


# =========================
# FILTRO
# =========================

def definir_filtro(valor):

    global filtro_atual

    filtro_atual = valor

    atualizar_lista()


# =========================
# PRIORIDADE
# =========================

def selecionar_prioridade(valor):

    global prioridade_atual

    prioridade_atual = valor

    for nome in botoes_prioridade:

        botoes_prioridade[nome]["relief"] = "raised"

    botoes_prioridade[valor]["relief"] = "sunken"


# =========================
# CATEGORIA
# =========================

def selecionar_categoria(valor):

    global categoria_atual

    categoria_atual = valor

    for nome in botoes_categoria:

        botoes_categoria[nome]["relief"] = "raised"

    botoes_categoria[valor]["relief"] = "sunken"


# =========================
# ADICIONAR TAREFA
# =========================

def adicionar_tarefa():

    texto = entrada.get().strip()

    if texto == "" or texto == "✍ Digite uma tarefa...":
        return

    prazo = entrada_prazo.get_date().strftime("%Y-%m-%d")

    data_criacao = datetime.now().strftime("%Y-%m-%d")

    tarefas.append({

        "texto": texto,
        "concluida": False,
        "prioridade": prioridade_atual,
        "categoria": categoria_atual,
        "criacao": data_criacao,
        "prazo": prazo

    })

    entrada.delete(0, tk.END)

    atualizar_interface()


# =========================
# CONCLUIR
# =========================

def concluir_tarefa():

    selecionado = lista.curselection()

    if not selecionado:
        return

    tarefas_filtradas[selecionado[0]]["concluida"] = True

    atualizar_interface()


# =========================
# REMOVER
# =========================

def remover_tarefa(event=None):

    selecionado = lista.curselection()

    if not selecionado:
        return

    tarefas.remove(tarefas_filtradas[selecionado[0]])

    atualizar_interface()


# =========================
# LIMPAR CONCLUÍDAS
# =========================

def limpar_concluidas():

    global tarefas

    tarefas = [t for t in tarefas if not t["concluida"]]

    atualizar_interface()


# =========================
# FILTRO + BUSCA
# =========================

def aplicar_filtro(lista_original):

    resultado = lista_original

    if filtro_atual == "pendentes":

        resultado = [t for t in resultado if not t["concluida"]]

    elif filtro_atual == "concluidas":

        resultado = [t for t in resultado if t["concluida"]]

    if texto_busca and texto_busca != "🔍 Buscar tarefa...":

        resultado = [

            t for t in resultado
            if texto_busca.lower() in t["texto"].lower()

        ]

    return resultado


# =========================
# LISTA
# =========================

def atualizar_lista():

    global tarefas_filtradas

    lista.delete(0, tk.END)

    tarefas_filtradas = aplicar_filtro(tarefas)

    hoje = datetime.now().strftime("%Y-%m-%d")

    for i, tarefa in enumerate(tarefas_filtradas):

        texto = tarefa["texto"]

        prazo = tarefa.get("prazo", "Sem prazo")

        prioridade = tarefa["prioridade"]

        cor = cores_prioridade[prioridade]

        if prazo < hoje and not tarefa["concluida"]:

            texto = "⚠ ATRASADA: " + texto

        if tarefa["concluida"]:

            texto = "✔ " + texto

        lista.insert(tk.END, f"{texto} | 📅 {prazo}")

        lista.itemconfig(i, fg=cor)


# =========================
# CONTADOR
# =========================

def atualizar_contador():

    restantes = sum(not t["concluida"] for t in tarefas)

    contador_label.config(text=f"{restantes} tarefas pendentes")


# =========================
# INTERFACE UPDATE
# =========================

def atualizar_interface():

    atualizar_lista()
    atualizar_contador()
    salvar_dados()


# =========================
# TEMA
# =========================

def alternar_tema():

    global tema_escuro

    tema_escuro = not tema_escuro

    aplicar_tema()
    salvar_dados()


def aplicar_tema():

    if tema_escuro:

        bg = "#000000"
        fg = "white"

    else:

        bg = "white"
        fg = "black"

    root.config(bg=bg)

    for widget in root.winfo_children():

        try:
            widget.config(bg=bg, fg=fg)
        except:
            pass


# =========================
# APP
# =========================

root = tk.Tk()

root.title(f"Lista Inteligente v{APP_VERSION}")

root.state("zoomed")


titulo = tk.Label(

    root,
    text="Lista Inteligente de Tarefas",
    font=("Segoe UI", 24, "bold")

)

titulo.pack(pady=15)


contador_label = tk.Label(root, font=("Segoe UI", 12))

contador_label.pack()


# BUSCA

entrada_busca = tk.Entry(root, font=("Segoe UI", 12))

entrada_busca.pack(fill="x", padx=40, pady=5)

entrada_busca.bind("<KeyRelease>", atualizar_busca)

aplicar_placeholder(entrada_busca, "🔍 Buscar tarefa...")


# INPUT TAREFA

frame_input = tk.Frame(root)

frame_input.pack(pady=10)


entrada = tk.Entry(frame_input, font=("Segoe UI", 14), width=40)

entrada.pack(side="left", padx=10)

entrada.bind("<Return>", lambda e: adicionar_tarefa())

aplicar_placeholder(entrada, "✍ Digite uma tarefa...")


entrada_prazo = DateEntry(

    frame_input,
    font=("Segoe UI", 12),
    width=18,
    date_pattern="yyyy-mm-dd",
    background="black",
    foreground="white",
    borderwidth=2

)

entrada_prazo.pack(side="left", padx=5)


tk.Button(

    frame_input,
    text="Adicionar",
    bg="black",
    fg="white",
    command=adicionar_tarefa

).pack(side="left", padx=10)


# PRIORIDADE

frame_prioridade = tk.Frame(root)

frame_prioridade.pack(pady=10)

botoes_prioridade = {}

for prioridade, cor in cores_prioridade.items():

    btn = tk.Button(

        frame_prioridade,
        text=prioridade,
        width=20,
        bg=cor,
        fg="black",
        relief="raised",
        command=lambda x=prioridade:
        selecionar_prioridade(x)

    )

    btn.pack(side="left", padx=6)

    botoes_prioridade[prioridade] = btn


botoes_prioridade[prioridade_atual].config(relief="sunken")


# CATEGORIA

frame_categoria = tk.Frame(root)

frame_categoria.pack()

botoes_categoria = {}

for c in ["Trabalho", "Estudo", "Pessoal"]:

    btn = tk.Button(

        frame_categoria,
        text=c,
        width=15,
        bg="white",
        fg="black",
        command=lambda x=c:
        selecionar_categoria(x)

    )

    btn.pack(side="left", padx=5)

    botoes_categoria[c] = btn


# FILTROS

frame_filtros = tk.Frame(root)

frame_filtros.pack(pady=5)

for f in ["todas", "pendentes", "concluidas"]:

    tk.Button(

        frame_filtros,
        text=f.capitalize(),
        command=lambda x=f:
        definir_filtro(x)

    ).pack(side="left", padx=5)


# LISTA

lista = tk.Listbox(root, font=("Segoe UI", 14))

lista.pack(fill="both", expand=True, padx=40, pady=20)

lista.bind("<Delete>", remover_tarefa)


# RODAPÉ

frame_footer = tk.Frame(root)

frame_footer.pack(pady=10)


tk.Button(frame_footer, text="Concluir", command=concluir_tarefa).pack(side="left", padx=5)

tk.Button(frame_footer, text="Remover", command=remover_tarefa).pack(side="left", padx=5)

tk.Button(frame_footer, text="Limpar concluídas", command=limpar_concluidas).pack(side="left", padx=5)

tk.Button(frame_footer, text="Alternar tema", command=alternar_tema).pack(side="left", padx=5)


aplicar_tema()

atualizar_interface()

entrada.focus()

root.mainloop()