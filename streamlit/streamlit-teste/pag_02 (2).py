import streamlit as st 
import pandas as pd # cria tabelas
import matplotlib.pyplot as plt # monta grafico 

st.markdown("# Minha Pagina 1 - texto corpo")

st.sidebar.markdown("Meu site 01 - texto menu")

#---------------------------------------------------
# edicao de tabelas  usando Pandas
data = {
    'Nome':['João', 'Pedro', 'tiago', 'Alicia'],
    'idade':[16, 15, 22, 18],
    'salario':[5000, 4500, 6000, 5800],
    'altura':[1.70, 1.65, 1.80, 1.75]
    }

df = pd.DataFrame(data) # "data" nome da nossa tabela 
st.dataframe(df) # tabela interativa
st.table(df) # tabela simplificada