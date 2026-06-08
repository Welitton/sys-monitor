import os
import time
import threading
import psutil

def obter_total_nucleos() -> int:
    """
    Retorna o número total de núcleos lógicos disponíveis no processador.
    O main.py vai usar isso para configurar o limite máximo do slider.
    """
    return os.cpu_count() or 1

def obter_uso_cpu() -> float:
    """
    Coleta a porcentagem atual de uso da CPU (leitura imediata).
    Usado tanto no gráfico em tempo real quanto na barra do teste de estresse.
    """
    try:
        return psutil.cpu_percent(interval=None)
    except Exception:
        return 0.0

def _trabalho_estresse(duracao_seg: int):
    """
    Função interna (worker). Cada thread criada vai rodar esse loop calculando
    contas matemáticas inúteis em velocidade máxima para forçar o uso da CPU a 100%.
    Note o '_' no início: indica que é uma função de uso interno deste arquivo.
    """
    fim = time.time() + duracao_seg
    while time.time() < fim:
        x = 0
        for i in range(100_000):
            x += i * i

def disparar_threads_estresse(nucleos: int, duracao_seg: int) -> list:
    """
    Cria e inicia as threads de estresse de forma assíncrona com base
    na quantidade de núcleos e tempo que o usuário escolheu na tela.
    Retorna a lista de threads criadas para que o main.py possa monitorá-las.
    """
    threads = [threading.Thread(target=_trabalho_estresse, args=(duracao_seg,)) for _ in range(nucleos)]
    for t in threads:
        t.start()
    return threads