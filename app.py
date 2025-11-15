# Bibliotecas necesarias para poder funcionar
import io  # ayuda si los datos de nanodrop se mueven
import textwrap
import time  # esto hace pausas entre llamadas
import xml.etree.ElementTree as ET  # lectura de la API en XML

import pandas as pd
import plotly.express as px
import requests  # esto se encarga de llamar a la API
import streamlit as st

# Configuración de la página

st.set_page_config(page_title="Bio-App Dashboard", page_icon="🔬", layout="wide")

# Titulo

st.title("🔬 Bio-Informatics Dashboard")
st.write("Combining the power of Streamlit and the NCBI (PubMed) APIs.")

# PubMed Trend Dashboard

st.header("📈 App 1: PubMed Publication Trend Analyzer")

# --- Columnas para los user inputs ---
col1, col2, col3 = st.columns(3)

with col1:
    search_term = st.text_input("Enter your search term", "CRISPR")

with col2:
    year_start = st.number_input("Start year", 2010, 2025, 2015)

with col3:
    year_end = st.number_input("End year", 2010, 2025, 2024)

    # la API hace el llamado de la función
    # se usa el cache para no volver a buscar si ya se hizo anteriormente


@st.cache_data
def get_pubmed_count(term, year):
    """Calls the NCBI E-utilities API to count publications for a given year."""
    try:
        # 1. Build the API URL
        base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
        params = {
            "db": "pubmed",
            "term": term,
            "mindate": f"{year}/01/01",
            "maxdate": f"{year}/12/31",
            "datetype": "pdat",
            "retmode": "xml",  # Request XML response
        }

        # 2. LLamada al API
        response = requests.get(base_url, params=params)
        response.raise_for_status()  # Stop if there is an HTTP error

        # 3. PRespuesta del XML
        # NCBI nos dará XML, no JSON.
        root = ET.fromstring(response.content)
        count_string = root.findtext("Count")  # Encuentra el <Count> tag

        return int(count_string)  # Convierte el texto "1234" a un número 1234

    except Exception as e:
        st.error(f"Error contacting NCBI for year {year}: {e}")
        return 0


# Boton de inicio del analisis
#
# Boton de inicio del analisis
if st.button("Analyze Trends 🚀"):
    if not search_term:
        st.warning("Please enter a search term.")
    elif year_start > year_end:
        st.warning("Start year must be less than or equal to end year.")
    else:
        # Carga el indicador de barra
        with st.spinner(f"Searching PubMed... This may take a moment..."):
            # ¡TODO ESTO VA ADENTRO DEL SPINNER
            years = list(range(year_start, year_end + 1))
            results = []

            # Barra de progreso para ver como va el resultasdo
            progress_bar = st.progress(0)

            # 4. Busqueda por año
            for i, year in enumerate(years):
                count = get_pubmed_count(search_term, year)
                results.append({"Year": year, "Publications": count})

                # IMPORTANTE! NO SOBRECARGAR EL API.
                time.sleep(0.4)

                # Actualiza la barra de progreso
                progress_bar.progress((i + 1) / len(years))

            # 5. Convierte resultados a datos de Pandas
            df_results = pd.DataFrame(results)

        # --- FIN DEL BLOQUE SPINNER ---

        st.success("Search complete!")

        # 6. Muestra los datos
        st.subheader(f"Results for '{search_term}' ({year_start}-{year_end})")
        st.dataframe(df_results)

        # 7. Crea el plot con Plotly
        fig = px.line(
            df_results,
            x="Year",
            y="Publications",
            title=f"Publication Trend for '{search_term}'",
            markers=True,  # ańade marcadores
        )
        st.plotly_chart(fig, use_container_width=True)

# Separador
st.divider()

# ---------
# Nanodrop QC Dashboard
# ---------

st.header("🔬 App 2: DNA Quality Control (QC) Dashboard")

# Se usa un 'expander' por si no hay espacio para verlo
with st.expander("Click to view the NanoDrop Dashboard"):
    # ¡TODO ESTO VA ADENTRO! (con una sangría)
    simulated_data = """
    Sample_ID,Concentration_ng_ul,Purity_A260_280,Purity_A260_230
    Sample_01,150.5,1.85,2.1
    Sample_02,205.2,1.90,2.2
    Sample_03,80.1,1.75,1.9
    Sample_04,190.8,1.88,2.0
    Sample_05,55.5,1.60,1.5
    Sample_06,210.0,1.86,2.1
    Sample_07,175.3,1.91,2.2
    Sample_08,95.0,2.05,1.7
    Sample_09,162.4,1.81,2.0
    Sample_10,140.7,1.87,2.1
    """

    @st.cache_data
    def load_data():
        # 'dedent' elimina toda la indentación extra del bloque de texto
        data_limpia = textwrap.dedent(simulated_data)
        df = pd.read_csv(io.StringIO(data_limpia))
        return df

    df_nanodrop = load_data()

    st.subheader("Measurement Results")
    st.dataframe(df_nanodrop)

    # --- Plot 1: Concentración
    st.subheader("DNA Concentration per Sample")
    fig_concentration = px.bar(
        df_nanodrop, x="Sample_ID", y="Concentration_ng_ul", color="Concentration_ng_ul"
    )
    st.plotly_chart(fig_concentration, use_container_width=True)

    # --- Plot 2: Quality Control
    st.subheader("Purity Quality Control Plot")
    fig_purity = px.scatter(
        df_nanodrop,
        x="Purity_A260_280",
        y="Purity_A260_230",
        color="Sample_ID",
        size="Concentration_ng_ul",
        hover_name="Sample_ID",
    )
    fig_purity.add_vline(x=1.8, line_dash="dash", line_color="green")
    fig_purity.add_hline(y=2.0, line_dash="dash", line_color="green")
    st.plotly_chart(fig_purity, use_container_width=True)

    # Easter Egg (By Aza jejejej)
    if st.button("Click for a surprise!"):
        st.balloons()
