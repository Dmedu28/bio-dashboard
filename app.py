import pandas as pd
import plotly.express as px
import streamlit as st

# ----
# configuración de la página
# ----
st.set_page_config(page_title="Dashboard", page_icon="🧬", layout="wide")

# titulo y texto
#
st.title("Interactive Bio-Dashboard")
st.title("This web was created using Streamlit")


# carga de datos usando Pandas
#
@st.cache_data
def cargar_datos(url):
    df = pd.read_csv(url)
    return df


df_iris = cargar_datos("iris.csv")

st.header("Exploring Dataset 'Iris'")
st.write("Data loaded:", df_iris.shape[0], "rows")

# muestra la tabla en la app
st.dataframe(df_iris)

# creación de gráfico con Plotly
#
st.header("Interactive Dispersion graphic")
st.write("You can move, make zoom and select the data!")

# figura con plotly express
fig = px.scatter(
    df_iris,
    x="sepal.length",
    y="sepal.width",
    color="variety",  # Colorea los puntos según la especie
    size="petal.length",  # El tamaño del punto depende de otra variable
    hover_name="variety",  # Qué mostrar al pasar el mouse por encima
    title="Relación entre Ancho y Largo del Sépalo",
)

# Mostramos la figura en la app de Streamlit
st.plotly_chart(fig, use_container_width=True)

# Un Botón de "Bonus"
#
if st.button("Clic to celebrate!"):
    st.balloons()
    st.success("Congrats for build your first app!")
