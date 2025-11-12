import tkinter as tk
from tkinter import filedialog, messagebox
from pypdf import PdfReader
import re
import requests

def ler_pdf(caminho_pdf):
    """Lê o texto de um arquivo PDF e retorna o conteúdo."""
    try:
        leitor = PdfReader(caminho_pdf)
        texto = ""
        for pagina in leitor.pages:
            texto += pagina.extract_text() + "\n"
        return texto
    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao ler o PDF: {e}")
        return ""

def extrair_datas(texto):
    """Extrai todas as datas no formato yyyy-mm-dd do texto."""
    padrao = r"\b\d{4}-\d{2}\b"
    datas_encontradas= re.findall(padrao, texto)
    datas_formatadas =[
        f"{d[8:10]}/{d[5:7]}/{d[0:4]}" for d in datas_encontradas
    ]
    return datas_formatadas

def obter_feriados(ano):
    """Consulta a API de feriados e retorna a lista de feriados."""
    url = f"https://date.nager.at/api/v3/PublicHolidays/{ano}/BR"
    try:
        resposta = requests.get(url)
        if resposta.status_code == 200:
            return resposta.json()
        else:
            messagebox.showerror("Erro", f"Erro na API ({resposta.status_code})")
            return []
    except Exception as e:
        messagebox.showerror("Erro", f"Falha na conexão com a API: {e}")
        return []

def verificar_feriados():
    caminho_pdf = filedialog.askopenfilename(
        title="Selecione um arquivo PDF",
        filetypes=[("Arquivos PDF", "*.pdf")]
    )

    if not caminho_pdf:
        return

    texto = ler_pdf(caminho_pdf)
    if not texto:
        return

    # Extrair datas no formato yyyy-mm-dd e converter para dd/mm/yyyy
    padrao = r"\b\d{4}-\d{2}-\d{2}\b"
    datas_iso = re.findall(padrao, texto)
    datas_formatadas = [
        f"{d[8:10]}/{d[5:7]}/{d[0:4]}" for d in datas_iso
    ]

    if not datas_formatadas:
        messagebox.showinfo("Resultado", "Nenhuma data encontrada no PDF.")
        return

    # Extrair anos únicos
    anos = sorted(set([data.split("/")[-1] for data in datas_formatadas]))

    # Buscar feriados de cada ano
    feriados_formatados = []
    for ano in anos:
        feriados = obter_feriados(ano)
        feriados_datas = [f["date"] for f in feriados]
        feriados_formatados += [
            f"{d[8:10]}/{d[5:7]}/{d[0:4]}" for d in feriados_datas
        ]

    # Verificar quais datas do PDF são feriados
    feriados_no_pdf = [d for d in datas_formatadas if d in feriados_formatados]

    resultado_text.delete("1.0", tk.END)
    resultado_text.insert(tk.END, f"Arquivo: {caminho_pdf}\n\n")

    if feriados_no_pdf:
        resultado_text.insert(tk.END, "As seguintes datas são feriados:\n\n")
        for data in feriados_no_pdf:
            resultado_text.insert(tk.END, f"• {data}\n")
    else:
        resultado_text.insert(tk.END, "Nenhuma das datas do PDF é feriado.\n")

def criar_interface():
    """Cria a janela principal Tkinter."""
    global resultado_text

    root = tk.Tk()
    root.title("Verificador de Feriados (PDF)")
    root.geometry("600x500")
    root.resizable(False, False)

    titulo = tk.Label(
        root, text="Verificador de Feriados", font=("Arial", 16, "bold")
    )
    titulo.pack(pady=10)

    instrucao = tk.Label(
        root,
        text="Selecione um arquivo PDF com datas (formato dd/mm/aaaa):",
        font=("Arial", 11),
    )
    instrucao.pack(pady=5)

    botao = tk.Button(
        root,
        text="Selecionar PDF",
        command=verificar_feriados,
        font=("Arial", 12),
        bg="#4CAF50",
        fg="white",
        width=20,
        height=2
    )
    botao.pack(pady=15)

    resultado_label = tk.Label(root, text="Resultado:", font=("Arial", 12, "bold"))
    resultado_label.pack(pady=5)

    resultado_text = tk.Text(root, width=70, height=20, wrap="word", font=("Consolas", 10))
    resultado_text.pack(padx=10, pady=10)

    root.mainloop()

if __name__ == "__main__":
    criar_interface()