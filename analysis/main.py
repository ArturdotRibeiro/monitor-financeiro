import streamlit as st
import pandas as pd
import mysql.connector
import os

# Configurações de conexão (pegando do Docker)
DB_HOST = os.getenv('DB_HOST', 'db')
DB_USER = os.getenv('DB_USER', 'root')
DB_PASS = os.getenv('DB_PASS', 'rootpassword')
DB_NAME = os.getenv('DB_NAME', 'financeiro_db')

# Configuração da página do Streamlit
st.set_page_config(page_title="Crypto Analysis Dashboard", layout="wide")

st.title("📊 Dashboard de Análise Financeira")
st.markdown("Este dashboard analisa os preços de criptomoedas coletados via API.")

def get_data():
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASS,
            database=DB_NAME
        )
        query = "SELECT * FROM precos"
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Erro ao conectar ao banco de dados: {e}")
        return pd.DataFrame()

# Botão para atualizar os dados
if st.button('Atualizar Dados'):
    st.rerun()

df = get_data()

if not df.empty:
    # --- SEÇÃO 1: VISÃO GERAL ---
    st.subheader("📈 Resumo de Mercado")
    
    # Agrupa por moeda para calcular estatísticas
    analise = df.groupby('moeda')['preco'].agg(['mean', 'max', 'min', 'count']).reset_index()
    analise.columns = ['Moeda', 'Preço Médio', 'Preço Máximo', 'Preço Mínimo', 'Qtd Coletas']
    
    # Exibe a tabela de análise
    st.dataframe(analise, use_container_width=True)

    # --- SEÇÃO 2: INSIGHTS DE VOLATILIDADE ---
    st.subheader("🔍 Insights de Volatilidade")
    col1, col2 = st.columns(2)

    for i, moeda in enumerate(df['moeda'].unique()):
        dados_moeda = df[df['moeda'] == moeda].sort_values('data_coleta')
        preco_inicial = dados_moeda['preco'].iloc[0]
        preco_final = dados_moeda['preco'].iloc[-1]
        variacao = ((preco_final - preco_inicial) / preco_inicial) * 100
        
        # Alterna entre a coluna 1 e 2 para exibir as métricas
        with (col1 if i % 2 == 0 else col2):
            st.metric(
                label=f"Variação {moeda.upper()}", 
                value=f"{variacao:.2f}%", 
                delta=f"{preco_final - preco_inicial:.2f} USD"
            )

    # --- SEÇÃO 3: DADOS BRUTOS ---
    with st.expander("Ver todos os dados coletados"):
        st.table(df)
else:
    st.warning("Aguardando dados... Use a API no Insomnia para coletar preços primeiro!")
