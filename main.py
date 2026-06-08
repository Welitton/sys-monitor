import streamlit as st
import pandas as pd
import time

# ── IMPORTAÇÃO DOS SEUS MÓDULOS PROFISSIONAIS ──────────────────
from modulos import cpu, ram, disco, logs

st.set_page_config(
    page_title="Monitor do Sistema",
    page_icon="🖥️",
    layout="wide"
)

st.title("🖥️ Monitor Avançado de Sistema")

# ── CRIAÇÃO DAS ABAS GLOBAIS ──────────────────────────────────
aba_monitor, aba_disco, aba_ram, aba_stress, aba_logs = st.tabs([
    "📊 Monitor", "💾 Disco", "🧠 RAM", "🔥 Stress CPU", "📋 Logs"
])


# ── ABA 1: MONITOR (TEMPO REAL VIA FRAGMENTO) ─────────────────
with aba_monitor:
    st.subheader("Monitoramento em tempo real")
    st.caption("Atualiza automaticamente a cada 1 segundo sem travar as outras abas")

    @st.fragment(run_every=1)
    def renderizar_dashboard_tempo_real():
        col1, col2, col3 = st.columns(3)
        
        # Coleta das funções dos módulos isolados
        valor_cpu = cpu.obter_uso_cpu()
        valor_ram = ram.obter_uso_ram()
        particoes = disco.obter_uso_particoes()
        valor_disco = particoes[0]["percentual"] if particoes else 0.0
        
        # Renderiza os blocos visuais de métricas
        col1.metric("🔲 CPU", f"{valor_cpu:.1f}%")
        col2.metric("🧠 RAM", f"{valor_ram:.1f}%")
        col3.metric("💾 Disco Principal", f"{valor_disco:.1f}%")
        
        # Barras de progresso horizontais
        st.progress(int(valor_cpu), text=f"CPU: {valor_cpu:.1f}%")
        st.progress(int(valor_ram), text=f"RAM: {valor_ram:.1f}%")
        st.progress(int(valor_disco), text=f"Disco: {valor_disco:.1f}%")
        
        # Gerenciamento do histórico usando o estado da sessão (Session State)
        if "historico_cpu" not in st.session_state:
            st.session_state.historico_cpu = []
            st.session_state.historico_ram = []
            st.session_state.historico_disco = []
            
        st.session_state.historico_cpu.append(valor_cpu)
        st.session_state.historico_ram.append(valor_ram)
        st.session_state.historico_disco.append(valor_disco)
        
        # Mantém apenas a janela dos últimos 60 segundos no gráfico
        if len(st.session_state.historico_cpu) > 60:
            st.session_state.historico_cpu.pop(0)
            st.session_state.historico_ram.pop(0)
            st.session_state.historico_disco.pop(0)
            
        # Desenha o gráfico de linhas histórico
        df_historico = pd.DataFrame({
            "CPU %": st.session_state.historico_cpu,
            "RAM %": st.session_state.historico_ram,
            "Disco %": st.session_state.historico_disco
        })
        st.line_chart(df_historico, height=220)

    # Executa o fragmento do monitor de forma isolada
    renderizar_dashboard_tempo_real()


# ── ABA 2: DISCO ──────────────────────────────────────────────
with aba_disco:
    st.subheader("💾 Diagnóstico de Armazenamento")

    # — Uso de Partições —
    st.markdown("#### Uso por partição")
    lista_particoes = disco.obter_uso_particoes()
    for p in lista_particoes:
        col_a, col_b = st.columns([2, 3])
        col_a.markdown(f"**{p['ponto_montagem']}** `{p['sistema_arquivos']}`")
        col_b.progress(
            p['percentual'],
            text=f"{p['percentual']}% | {p['usado_gb']:.1f} GB / {p['total_gb']:.1f} GB"
        )

    st.divider()

    # — Teste de Saúde SMART —
    st.markdown("#### 🩺 Saúde do Disco (SMART)")
    st.info("Requer `smartmontools` instalado no sistema local.")
    disco_input = st.text_input("Dispositivo a analisar:", value="/dev/sda")
    
    if st.button("🔍 Verificar saúde SMART", key="btn_smart"):
        with st.spinner("Analisando hardware..."):
            status, logs_smart = disco.verificar_saude_smart(disco_input)
            
            if status == "SUCESSO":
                st.success("✅ O disco passou nos testes operacionais do SMART!")
            elif status == "FALHA":
                st.error("❌ Alerta iminente de falha física no HD/SSD!")
            else:
                st.warning(f"⚠️ Status retornado: {status}")
                
            with st.expander("Ver relatório completo do smartctl"):
                st.code(logs_smart)
            logs.registrar_log("SMART", f"{disco_input} — {status}")

    st.divider()

    # — Teste Benchmark de Velocidade —
    st.markdown("#### ⚡ Teste Benchmark de Velocidade (Leitura & Escrita)")
    tamanho_arq = st.slider("Tamanho do arquivo de teste (MB):", 10, 500, 100, key="slider_disco")
    
    if st.button("▶️ Iniciar Teste de Disco", key="btn_benchmark_disco"):
        with st.spinner("Executando blocos de escrita e leitura temporária..."):
            v_esc, t_esc, v_lei, t_lei = disco.testar_velocidade_disco(tamanho_arq)
            
            c1, c2 = st.columns(2)
            c1.metric("✍️ Velocidade de Escrita", f"{v_esc:.1f} MB/s", f"Tempo: {t_esc:.2f}s")
            c2.metric("📖 Velocidade de Leitura", f"{v_lei:.1f} MB/s", f"Tempo: {t_lei:.2f}s")

            logs.registrar_log("DISCO", f"Escrita: {v_esc:.1f} MB/s | Leitura: {v_lei:.1f} MB/s")
            st.success("Benchmark concluído!")


# ── ABA 3: RAM ────────────────────────────────────────────────
with aba_ram:
    st.subheader("🧠 Diagnóstico Avançado da RAM")

    # — Informações de Consumo Atual —
    dados_mem = ram.obter_dados_memoria()
    if dados_mem:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total", f"{dados_mem['total_gb']:.1f} GB")
        c2.metric("Usada", f"{dados_mem['usada_gb']:.1f} GB")
        c3.metric("Disponível", f"{dados_mem['disponivel_gb']:.1f} GB")
        c4.metric("Uso %", f"{dados_mem['percentual']:.1f}%")

        st.progress(int(dados_mem['percentual']), text=f"RAM: {dados_mem['percentual']:.1f}%")

        if dados_mem['swap_total_mb'] > 0:
            st.markdown(f"**Swap:** {dados_mem['swap_usada_mb']:.0f} MB usados de {dados_mem['swap_total_mb']:.0f} MB")
            st.progress(int(dados_mem['swap_percentual']), text=f"Swap: {dados_mem['swap_percentual']:.1f}%")

    st.divider()

    # — Teste de Velocidade da RAM —
    st.markdown("#### ⚡ Teste de Largura de Banda da RAM")
    tamanho_bloco = st.slider("Tamanho do bloco de teste (MB):", 64, 1024, 256, key="slider_ram")

    if st.button("▶️ Iniciar teste de RAM", key="btn_teste_ram"):
        with st.spinner("Processando blocos na memória física..."):
            v_escrita, v_leitura = ram.testar_velocidade_ram(tamanho_bloco)
            
            col_res1, col_res2 = st.columns(2)
            col_res1.metric("✍️ Escrita na RAM", f"{v_escrita:.0f} MB/s")
            col_res2.metric("📖 Leitura da RAM", f"{v_leitura:.0f} MB/s")

            logs.registrar_log("RAM", f"Escrita: {v_escrita:.0f} MB/s | Leitura: {v_leitura:.0f} MB/s")
            st.success("Teste concluído com sucesso!")

    st.divider()

    # — Top 10 Processos por RAM —
    st.markdown("#### 🔎 Top 10 Processos por Consumo de RAM")
    container_tabela = st.container()
    
    if st.button("🔄 Atualizar Lista de Processos", key="btn_refresh_processos"):
        with st.spinner("Varrendo sistema..."):
            lista_proc = ram.obter_top_processos_ram()
            if lista_proc:
                container_tabela.dataframe(pd.DataFrame(lista_proc), use_container_width=True)


# ── ABA 4: STRESS CPU ─────────────────────────────────────────
with aba_stress:
    st.subheader("🔥 Teste de Estresse do Processador")
    st.warning("⚠️ Isso vai elevar o uso da CPU intencionalmente. Use com cuidado.")

    total_nucleos = cpu.obter_total_nucleos()
    col_n, col_d = st.columns(2)
    nucleos_teste = col_n.slider("Núcleos a usar:", 1, total_nucleos, total_nucleos // 2, key="slider_nucleos")
    duracao_teste = col_d.slider("Duração (segundos):", 5, 120, 30, key="slider_duracao")

    if "stress_rodando" not in st.session_state:
        st.session_state["stress_rodando"] = False

    if not st.session_state["stress_rodando"]:
        if st.button("🚀 Iniciar Stress Test", key="btn_iniciar_stress"):
            st.session_state["stress_rodando"] = True
            logs.registrar_log("STRESS", f"Iniciado — {nucleos_teste} núcleos por {duracao_teste}s")

            barra_tempo = st.progress(0, text="Iniciando motores de estresse...")
            lista_threads = cpu.disparar_threads_estresse(nucleos_teste, duracao_teste)

            for i in range(duracao_teste):
                time.sleep(1)
                cpu_atual = cpu.obter_uso_cpu()
                progresso = (i + 1) / duracao_teste
                barra_tempo.progress(
                    progresso,
                    text=f"Progresso: {i+1}/{duracao_teste}s | Carga atual da CPU: {cpu_atual:.1f}%"
                )

            for t in lista_threads:
                t.join()

            cpu_final = cpu.obter_uso_cpu()
            st.success(f"✅ Teste concluído com sucesso!")
            logs.registrar_log("STRESS", f"Concluído — CPU pós-teste: {cpu_final:.1f}%")
            st.session_state["stress_rodando"] = False
    else:
        st.info("⏳ Um teste de estresse já está sendo executado...")


# ── ABA 5: LOGS ───────────────────────────────────────────────
with aba_logs:
    st.subheader("📋 Histórico de Logs do Sistema")
    caminho_completo = logs.obter_caminho_absoluto()
    
    col_cap, col_btn = st.columns([3, 1])
    col_cap.caption(f"Arquivo de auditoria: `{caminho_completo}`")

    if col_btn.button("🗑️ Limpar Todos os Logs", key="btn_limpar_logs"):
        logs.clean_logs() if hasattr(logs, 'clean_logs') else logs.limpar_logs()
        st.success("Arquivo de log redefinido!")
        st.rerun()

    # Coleta as categorias existentes para o filtro
    _, lista_categorias, _ = logs.extrair_logs_e_categorias("Todos")

    if len(lista_categorias) > 1:
        categoria_selecionada = st.selectbox("Filtrar registros por categoria:", lista_categorias, key="select_log_cat")
        linhas_filtradas, _, conteudo_bruto = logs.extrair_logs_e_categorias(categoria_selecionada)

        st.caption(f"{len(linhas_filtradas)} registros encontrados")
        st.code("\n".join(linhas_filtradas[-100:]), language=None)

        st.download_button(
            label="⬇️ Exportar Relatório de Log (.txt)",
            data=conteudo_bruto,
            file_name="monitor_sistema_log.txt",
            mime="text/plain",
            key="btn_download_logs"
        )
    else:
        st.info("Nenhum registro armazenado no banco local até o momento.")