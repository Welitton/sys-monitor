import datetime
import os

LOG_FILE = "monitor_log.txt"

def registrar_log(categoria: str, mensagem: str):
    """
    Escreve um evento formatado no arquivo de logs local.
    Adiciona a data e hora (timestamp) automaticamente.
    """
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linha = f"[{ts}] [{categoria.upper()}] {mensagem}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(linha)

def obter_caminho_absoluto() -> str:
    """
    Retorna o caminho real e completo do arquivo no HD da máquina.
    O main.py usa isso para mostrar ao usuário onde o arquivo físico está guardado.
    """
    return os.path.abspath(LOG_FILE)

def limpar_logs():
    """
    Zera completamente o conteúdo do arquivo de logs,
    deixando-o limpo para novos registros.
    """
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.close()

def extrair_logs_e_categorias(filtro_categoria: str = "Todos"):
    """
    Lê o arquivo de texto, descobre quais tags/categorias existem lá dentro
    (ex: SMART, RAM, STRESS) e filtra as linhas de acordo com o que o usuário
    selecionou na caixinha do painel web.
    
    Retorna: (linhas_filtradas, lista_de_categorias, conteudo_total_bruto)
    """
    if not os.path.exists(LOG_FILE):
        return [], ["Todos"], ""
        
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        conteudo_total = f.read()
        
    if not conteudo_total.strip():
        return [], ["Todos"], ""
        
    # Transforma o bloco de texto em uma lista linha por linha
    linhas_todas = conteudo_total.strip().split("\n")
    
    # Varre as linhas procurando as tags entre colchetes para montar o filtro dinâmico
    categorias_encontradas = set()
    for linha in linhas_todas:
        if "]" in linha:
            try:
                # Captura a tag dentro dos segundos colchetes, ex: [STRESS]
                categoria = linha.split("]")[1].strip(" [")
                if categoria:
                    categorias_encontradas.add(categoria)
            except IndexError:
                pass
                
    lista_categorias = ["Todos"] + sorted(list(categorias_encontradas))
    
    # Aplica o filtro de exibição
    if filtro_categoria != "Todos":
        linhas_filtradas = [l for l in linhas_todas if f"[{filtro_categoria}]" in l]
    else:
        linhas_filtradas = lines_todas if 'lines_todas' in locals() else linhas_todas
        
    return linhas_filtradas, lista_categorias, conteudo_total