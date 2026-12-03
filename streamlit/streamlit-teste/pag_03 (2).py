import streamlit as st 
import pandas as pd # cria tabelas
import matplotlib.pyplot as plt # monta grafico 

st.markdown("# Minha Pagina 2 - texto corpo")

st.sidebar.markdown("Meu site 02 - texto menu")

st.header("Hello Python !!")

opcao = st.selectbox (
    'Escolha um departamento:',
    ['RH', 'T.I', 'Vendas', 'Marketing']
)
st.write(f'Departamento Selecionado: {opcao}')