import os
import time
import tempfile
import psutil
import subprocess

def obter_uso_particoes():
    """
    Varre o sistema operacional buscando todas as partições de disco ativas.
    Calcula o espaço total, usado e livre em Gigabytes (GB).
    """
    dados_particoes = []
    for p in psutil.disk_partitions():
        try:
            uso = psutil.disk_usage(p.mountpoint)
            dados_particoes.append({
                "ponto_montagem": p.mountpoint,
                "sistema_arquivos": p.fstype,
                "percentual": int(uso.percent),
                "total_gb": uso.total / 1024**3,
                "usado_gb": uso.used / 1024**3,
                "livre_gb": uso.free / 1024**3
            })
        except PermissionError:
            # Ignora partições do sistema que o usuário atual não tem permissão para ler
            pass
    return dados_particoes

def verificar_saude_smart(dispositivo):
    """
    Chama o utilitário externo 'smartctl' via prompt de comando para analisar
    a saúde física do HD ou SSD. Requer privilégios de administrador (sudo).
    """
    try:
        resultado = subprocess.run(
            ["sudo", "smartctl", "-H", "-A", dispositivo],
            capture_output=True, text=True, timeout=15
        )
        saida = resultado.stdout or resultado.stderr
        
        # Analisa a resposta do comando para simplificar o resultado para a interface
        if "PASSED" in saida:
            status = "SUCESSO"
        elif "FAILED" in saida:
            status = "FALHA"
        else:
            status = "INDETERMINADO"
            
        return status, saida
    except FileNotFoundError:
        return "FALTA_FERRAMENTA", "smartctl não encontrado no sistema. Instale com: sudo apt install smartmontools"
    except subprocess.TimeoutExpired:
        return "TIMEOUT", "O dispositivo demorou muito para responder."

def testar_velocidade_disco(tamanho_mb):
    """
    Cria um arquivo temporário preenchido com dados aleatórios pesados
    para forçar e medir a taxa real de escrita e leitura do disco em MB/s.
    """
    caminho_teste = tempfile.mktemp(suffix=".bin")
    dados = os.urandom(1024 * 1024)   # Gera exatamente 1 MB de dados aleatórios na RAM
    
    # --- Teste de Escrita ---
    inicio_escrita = time.perf_counter()
    with open(caminho_teste, "wb") as f:
        for _ in range(tamanho_mb):
            f.write(dados)
        f.flush()
        os.fsync(f.fileno())  # Força o Linux a gravar fisicamente no disco antes de parar o cronômetro
    tempo_escrita = time.perf_counter() - inicio_escrita
    vel_escrita = tamanho_mb / tempo_escrita

    # --- Teste de Leitura ---
    inicio_leitura = time.perf_counter()
    with open(caminho_teste, "rb") as f:
        while f.read(1024 * 1024):
            pass
    tempo_leitura = time.perf_counter() - inicio_leitura
    vel_leitura = tamanho_mb / tempo_leitura

    # Apaga o arquivo temporário para não deixar lixo no HD do seu PC
    if os.path.exists(caminho_teste):
        os.remove(caminho_teste)
        
    return vel_escrita, tempo_escrita, vel_leitura, tempo_leitura