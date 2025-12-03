# =============================================================================
# TRABALHO DE MACROECONOMIA II - SIMULAÇÃO DE POLÍTICA MONETÁRIA
# Modelo: Blanchard (Lei de Okun, Curva de Phillips e Demanda Agregada)
# Objetivo: Convergência da Inflação Acumulada
# =============================================================================

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Simulador Macro - Grupo 4", layout="wide")

st.title("📊 Simulador de Política Monetária")
st.markdown("""
**Simulação 2:** Ajuste do crescimento da moeda ($g_m$) para convergência da inflação.
""")

# =============================================================================
# 1. PARÂMETROS
# =============================================================================
st.sidebar.header("1. Parâmetros")

# Preset
preset = st.sidebar.selectbox("Carregar Dados:", ["Grupo 4", "Personalizado"])

# Defaults Grupo 4
defaults = {
    'alpha': 0.90, 'beta': 0.40, 'gy_bar': 0.60, 'un': 5.00,
    'u0': 6.00, 'pi0': 2.50, 'gy0': 0.50, 'gm0': 3.00, 'meta': 1.01
}

# Inputs
st.sidebar.markdown("### Coeficientes")
alpha = st.sidebar.number_input(r"$\alpha$ (Alpha)", value=defaults['alpha'], step=0.01)
beta = st.sidebar.number_input(r"$\beta$ (Beta)", value=defaults['beta'], step=0.01)
gy_bar = st.sidebar.number_input(r"$\bar{g}_y$ (Prod. Normal)", value=defaults['gy_bar'], step=0.1)
un = st.sidebar.number_input(r"$u_n$ (Desemp. Natural)", value=defaults['un'], step=0.1)

st.sidebar.markdown("### Metas e Iniciais")
meta_acum = st.sidebar.number_input("Meta Acumulada (4 tri)", value=defaults['meta'], step=0.01)
col_a, col_b = st.sidebar.columns(2)
u0 = col_a.number_input(r"$u_0$", value=defaults['u0'])
pi0 = col_b.number_input(r"$\pi_0$", value=defaults['pi0'])
gm0 = col_a.number_input(r"$g_{m0}$", value=defaults['gm0'])
gy0 = col_b.number_input(r"$g_{y0}$", value=defaults['gy0'])

# =============================================================================
# 2. POLÍTICA MONETÁRIA
# =============================================================================
st.subheader(r"2. Definição da Trajetória da Moeda ($g_m$)")

gm_ref = (meta_acum / 4) + gy_bar
T = 20
gm_path = np.zeros(T)
gm_path[0] = gm0

col1, col2 = st.columns([1, 2])
with col1:
    st.info(f"Referência de Longo Prazo para $g_m$: **{gm_ref:.2f}%**")
    estrategia = st.radio("Estratégia:", ("Gradualismo", "Manual"))

with col2:
    if estrategia == "Gradualismo":
        periodos = st.slider("Ajustar em (trimestres):", 1, 12, 5)
        step = (gm0 - gm_ref) / periodos
        for t in range(1, T):
            gm_path[t] = gm0 - (step * t) if t <= periodos else gm_ref
    else:
        alvo = st.number_input("Alvo Final $g_m$:", value=gm_ref, step=0.1)
        pers = st.slider("Alcançar em:", 1, 15, 1)
        step = (gm0 - alvo) / pers
        for t in range(1, T):
            gm_path[t] = gm0 - (step * t) if t <= pers else alvo
            
    st.line_chart(pd.DataFrame({"Trajetória gm": gm_path}), height=100)

# =============================================================================
# 3. SIMULAÇÃO
# =============================================================================
u = np.zeros(T)
pi = np.zeros(T)
gy = np.zeros(T)
pi_acum = np.zeros(T)
gy_acum = np.zeros(T) # Novo: Produto Acumulado

u[0], pi[0], gy[0] = u0, pi0, gy0
pi_acum[0] = pi0 * 4
gy_acum[0] = gy0 * 4 # Simplificação t=0

for t in range(1, T):
    # Okun
    termo = u[t-1] - beta * (gm_path[t] - pi[t-1] - alpha * un - gy_bar)
    u[t] = (1 / (1 + beta * alpha)) * termo
    
    # Phillips
    pi[t] = pi[t-1] - alpha * (u[t] - un)
    
    # Demanda Agregada
    gy[t] = gm_path[t] - pi[t]
    
    # Acumulados (Soma Móvel 4 tri)
    soma_pi = 0
    soma_gy = 0
    for k in range(4):
        idx = t - k
        if idx >= 0:
            soma_pi += pi[idx]
            soma_gy += gy[idx]
        else:
            soma_pi += pi0
            soma_gy += gy0
    pi_acum[t] = soma_pi
    gy_acum[t] = soma_gy

# =============================================================================
# 4. RESULTADOS VISUAIS (GRÁFICOS)
# =============================================================================
st.markdown("---")
st.subheader("3. Painel de Resultados")

# Criando abas para organizar melhor ou mostrando tudo junto (vamos mostrar em grid)
row1_col1, row1_col2 = st.columns(2)
row2_col1, row2_col2 = st.columns(2)

# --- GRÁFICO 1: INFLAÇÃO ---
with row1_col1:
    fig1, ax1 = plt.subplots(figsize=(6, 4))
    ax1.plot(range(T), pi, label='Trimestral', marker='.', color='#1f77b4')
    ax1.plot(range(T), pi_acum, label='Acumulada (4 tri)', marker='o', color='#d62728', linewidth=2)
    ax1.axhline(y=meta_acum, color='green', linestyle='--', label=f'Meta ({meta_acum}%)', alpha=0.7)
    
    # Destaque da janela alvo
    ax1.axvspan(6, 8, color='green', alpha=0.1)
    
    ax1.set_title("Trajetória da Inflação (%)")
    ax1.set_xlabel("Trimestre")
    ax1.set_ylabel("%")
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    st.pyplot(fig1)

# --- GRÁFICO 2: DESEMPREGO ---
with row1_col2:
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    ax2.plot(range(T), u, label='Desemprego', marker='d', color='#2ca02c')
    ax2.axhline(y=un, color='gray', linestyle='--', label='Natural (u_n)')
    
    ax2.set_title("Trajetória do Desemprego (%)")
    ax2.set_xlabel("Trimestre")
    ax2.set_ylabel("%")
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    st.pyplot(fig2)

# --- GRÁFICO 3: PRODUTO ---
with row2_col1:
    fig3, ax3 = plt.subplots(figsize=(6, 4))
    ax3.plot(range(T), gy, label='Variação Trimestral', marker='.', color='#17becf')
    ax3.plot(range(T), gy_acum, label='Acumulado (4 tri)', marker='s', color='#8c564b')
    ax3.axhline(y=gy_bar, color='gray', linestyle=':', label='Normal (gy_bar)')
    
    ax3.set_title("Crescimento do Produto (%)")
    ax3.set_xlabel("Trimestre")
    ax3.set_ylabel("%")
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    st.pyplot(fig3)

# --- GRÁFICO 4: MOEDA ---
with row2_col2:
    fig4, ax4 = plt.subplots(figsize=(6, 4))
    ax4.plot(range(T), gm_path, label='Cresc. Moeda (gm)', marker='x', color='#9467bd', linewidth=2)
    
    ax4.set_title("Crescimento da Moeda (%)")
    ax4.set_xlabel("Trimestre")
    ax4.set_ylabel("%")
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    st.pyplot(fig4)

# --- TABELA DE DADOS ---
st.markdown("### Dados Detalhados")
df_res = pd.DataFrame({
    't': range(T),
    'gm': gm_path,
    'pi (Tri)': pi,
    'pi (Acum)': pi_acum,
    'u': u,
    'gy (Tri)': gy,
    'gy (Acum)': gy_acum
})
st.dataframe(df_res.style.format("{:.2f}"))