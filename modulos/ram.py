import time
import array
import psutil

def obter_uso_ram() -> float:
    """Retorna apenas a porcentagem de uso atual da RAM para o gráfico em tempo real."""
    try:
        return psutil.virtual_memory().percent
    except Exception:
        return 0.0

def obter_dados_memoria():
    """Coleta informações detalhadas de capacidade e consumo de RAM e Swap."""
    try:
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        return {
            "total_gb": mem.total / 1024**3,
            "usada_gb": mem.used / 1024**3,
            "disponivel_gb": mem.available / 1024**3,
            "percentual": mem.percent,
            "swap_total_mb": swap.total / 1024**2,
            "swap_usada_mb": swap.used / 1024**2,
            "swap_percentual": swap.percent
        }
    except Exception:
        return {}

def testar_velocidade_ram(tamanho_mb: int):
    """Aloca um bloco numérico na memória física e mede as taxas de escrita e leitura."""
    n_elementos = (tamanho_mb * 1024 * 1024) // 8  # Aloca floats de 8 bytes
    
    # --- Teste de Escrita ---
    inicio = time.perf_counter()
    bloco = array.array('d', [0.0] * n_elementos)
    for i in range(0, n_elementos, 1024):
        bloco[i] = float(i)
    tempo_escrita = time.perf_counter() - inicio

    # --- Teste de Leitura ---
    inicio = time.perf_counter()
    soma = 0.0
    for i in range(0, n_elementos, 1024):
        soma += bloco[i]
    tempo_leitura = time.perf_counter() - inicio

    # Libera a memória usada no teste imediatamente
    del bloco
    
    vel_escrita = tamanho_mb / tempo_escrita
    vel_leitura = tamanho_mb / tempo_leitura
    
    return vel_escrita, vel_leitura

def obter_top_processos_ram(quantidade=10):
    """Varre os processos ativos e descobre quais os 10 que mais pesam na RAM."""
    processos = []
    for proc in psutil.process_iter(['pid', 'name', 'memory_percent', 'memory_info']):
        try:
            if proc.info['memory_info'] is None:
                continue
            processos.append({
                "PID": proc.info['pid'],
                "Nome": proc.info['name'],
                "RAM %": round(proc.info['memory_percent'], 2),
                "RAM MB": round(proc.info['memory_info'].rss / 1024**2, 1),
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, KeyError):
            pass

    processos.sort(key=lambda x: x["RAM %"], reverse=True)
    return procesos[:quantidade]