import mysql.connector
import customtkinter as ctk
from PIL import Image

def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="Quiz"
    )

def clear_screen(app):
    for widget in app.winfo_children():
        widget.destroy()

def criar_menu(app):
    menu_frame = ctk.CTkFrame(app)
    menu_frame.pack(fill="both", expand=True)
    img = ctk.CTkImage(light_image=Image.open("Penserapidos.png"), size=(400, 200))
    ctk.CTkLabel(menu_frame, text="", image=img).pack(pady=0)
    btn_cadastro = ctk.CTkButton(menu_frame, text="Cadastrar Perguntas", command=lambda: tela_categorias(app), width=200, height=40)
    btn_cadastro.pack(pady=20)
    btn_play = ctk.CTkButton(menu_frame, text="Inicia Quiz", command=lambda: tela_quiz(app), width=200, height=40)
    btn_play.pack(pady=20)

def tela_categorias(app):
    clear_screen(app)
    frame = ctk.CTkFrame(app)
    frame.pack(fill="both", expand=True)
    titulo = ctk.CTkLabel(frame, text="Escolha a categoria para Cadastro", font=("Arial", 20, "bold"))
    titulo.pack(pady=30)
    categorias = ["Bancos de Dados", "Português", "História", "Geografia", "Programação", "Manutenção de Software", "LGPD"]
    for cat in categorias:
        btn_cat = ctk.CTkButton(frame, text=cat, command=lambda c=cat: tela_cadastro_pergunta(app, c), width=250, height=40)
        btn_cat.pack(pady=10)
    btn_voltar = ctk.CTkButton(frame, text="Voltar ao Menu", command=lambda: voltar_menu(app))
    btn_voltar.pack(pady=20)

def tela_cadastro_pergunta(app, categoria):
    clear_screen(app)
    frame = ctk.CTkFrame(app)
    frame.pack(fill="both", expand=True)

    titulo = ctk.CTkLabel(frame, text=f"Cadastrar Pergunta - Categoria: {categoria}", font=("Arial", 20, "bold"))
    titulo.pack(pady=10)

    lbl_pergunta = ctk.CTkLabel(frame, text="Pergunta: ", font=("Arial", 14, "bold"))
    lbl_pergunta.pack(pady=5)
    pergunta_entry = ctk.CTkEntry(frame, placeholder_text="Digite a Pergunta", height=40, width=550)
    pergunta_entry.pack(pady=5)

    lbl_resposta = ctk.CTkLabel(frame, text="Resposta Correta", font=("Arial", 14, "bold"))
    lbl_resposta.pack(pady=5)

    resposta_entry = ctk.CTkEntry(frame, placeholder_text="Digite a resposta correta (texto livre)", height=40, width=550)
    resposta_entry.pack(pady=5)

    def salvar():
        pergunta = pergunta_entry.get().strip()
        resposta = resposta_entry.get().strip()

        if not pergunta or not resposta:
            aviso = ctk.CTkLabel(frame, text="Preencha a pergunta e a resposta corretamente!", text_color="red", font=("Arial", 12))
            aviso.pack(pady=10)
            return

        try:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO perguntas (pergunta, categoria, resposta) VALUES (%s, %s, %s)",
                (pergunta, categoria, resposta)
            )
            conn.commit()
            conn.close()

            sucesso = ctk.CTkLabel(frame, text="Pergunta cadastrada com sucesso", text_color="green", font=("Arial", 14))
            sucesso.pack(pady=20)

            pergunta_entry.delete(0, "end")
            resposta_entry.delete(0, "end")

        except mysql.connector.Error as err:
            erro = ctk.CTkLabel(frame, text=f"Erro no banco: {str(err)}", text_color="red", font=("Arial", 12))
            erro.pack(pady=10)

    btn_salvar = ctk.CTkButton(frame, text="Cadastrar", command=salvar, width=150, height=40)
    btn_salvar.pack(pady=20)

    def continuar():
        for widget in frame.winfo_children():
            if isinstance(widget, ctk.CTkLabel):
                texto_label = widget.cget("text").lower()
                if "sucesso" in texto_label or "erro" in texto_label or "preencha" in texto_label:
                    widget.destroy()

        pergunta_entry.delete(0, "end")
        resposta_entry.delete(0, "end")

    btn_continuar = ctk.CTkButton(frame, text="Continuar Cadastrando", command=continuar, width=200, height=40)
    btn_continuar.pack(pady=5)

    btn_voltar = ctk.CTkButton(frame, text="Voltar ao inicio", command=lambda: voltar_menu(app), width=200, height=40)
    btn_voltar.pack(pady=10)

def voltar_menu(app):
    clear_screen(app)
    criar_menu(app)

def tela_quiz(app):
    clear_screen(app)
    frame = ctk.CTkFrame(app)
    frame.pack(fill="both", expand=True)

    titulo = ctk.CTkLabel(frame, text="Selecione a categoria para o Quiz.", font=("Arial", 16))
    titulo.pack(pady=30)

    categorias = ["Bancos de Dados", "Português", "História", "Geografia", "Programação", "Manutenção de Software", "LGPD"]

    for cat in categorias:
        btn_cat = ctk.CTkButton(frame, text=cat, command=lambda c=cat: iniciar_quiz_categoria(app, c), width=250, height=40)
        btn_cat.pack(pady=10)

    btn_voltar = ctk.CTkButton(frame, text="Voltar ao Menu", command=lambda: voltar_menu(app), width=200, height=40)
    btn_voltar.pack(pady=20)

def iniciar_quiz_categoria(app, categoria):
    global perguntas_atuais, indice_pergunta_atual
    perguntas_atuais = []
    indice_pergunta_atual = 0

    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id, pergunta, resposta FROM perguntas WHERE categoria = %s ORDER BY RAND()", (categoria,))
        perguntas_atuais = cursor.fetchall()  # Corrigido: pega TODAS as perguntas como lista de tuplas
        conn.close()

        if perguntas_atuais:
            exibir_pergunta(app)  # Corrigido: chama diretamente a função para exibir a primeira pergunta
        else:
            clear_screen(app)
            frame = ctk.CTkFrame(app)
            frame.pack(fill="both", expand=True)

            label_erro = ctk.CTkLabel(frame, text="Nenhuma pergunta cadastrada nessa categoria", font=("Arial", 16))
            label_erro.pack(pady=50)

            btn_voltar = ctk.CTkButton(frame, text="Voltar ao Quiz", command=lambda: tela_quiz(app), width=200, height=40)
            btn_voltar.pack(pady=20)

    except Exception as e:
        clear_screen(app)
        label_erro = ctk.CTkLabel(app, text=f"Erro ao carregar perguntas: {str(e)}", font=("Arial", 14))
        label_erro.pack(pady=20)

def exibir_pergunta(app):  
    global indice_pergunta_atual
    clear_screen(app)

    if indice_pergunta_atual < len(perguntas_atuais):
        frame = ctk.CTkFrame(app)
        frame.pack(fill="both", expand=True)

        id_pergunta, pergunta, resposta = perguntas_atuais[indice_pergunta_atual]  # Corrigido: desempacota 3 valores

        label_pergunta = ctk.CTkLabel(frame, text=f"Pergunta {indice_pergunta_atual + 1}: {pergunta}", font=("Arial", 14))
        label_pergunta.pack(pady=20)

        mostrar_resposta_btn = ctk.CTkButton(frame, text="Mostrar Resposta", command=lambda: mostrar_resposta(app), width=200, height=40)
        mostrar_resposta_btn.pack(pady=10)
    else:
        mostrar_resultado(app)

def mostrar_resposta(app):  
    global indice_pergunta_atual
    clear_screen(app)

    if indice_pergunta_atual < len(perguntas_atuais):
        frame = ctk.CTkFrame(app)
        frame.pack(fill="both", expand=True)

        id_pergunta, pergunta, resposta_correta = perguntas_atuais[indice_pergunta_atual]  # Corrigido: desempacota 3 valores

        label_per = ctk.CTkLabel(frame, text=f"Pergunta {indice_pergunta_atual + 1}: {pergunta}", font=("Arial", 14))
        label_per.pack(pady=20)

        label_resposta = ctk.CTkLabel(frame, text=f"Resposta: {resposta_correta}", font=("Arial", 14))
        label_resposta.pack(pady=10)

        btn_proximo = ctk.CTkButton(frame, text="Próxima Pergunta", command=lambda: proxima_pergunta(app), width=200, height=40)
        btn_proximo.pack(pady=10)
    else:
        mostrar_resultado(app)

def proxima_pergunta(app): 
    global indice_pergunta_atual
    indice_pergunta_atual += 1
    exibir_pergunta(app)

def mostrar_resultado(app):  
    clear_screen(app)
    frame = ctk.CTkFrame(app)
    frame.pack(fill="both", expand=True)

    label_resultado = ctk.CTkLabel(frame, text="Quiz Finalizado!", font=("Arial", 14))
    label_resultado.pack(pady=20)

    btn_voltar = ctk.CTkButton(frame, text="Voltar ao Quiz", command=lambda: tela_quiz(app), width=200, height=40)
    btn_voltar.pack(pady=10)

if __name__ == "__main__":
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("green")
    app = ctk.CTk()
    app.title("PenseRápido")
    app.geometry("800x450")
    criar_menu(app)
    app.mainloop()