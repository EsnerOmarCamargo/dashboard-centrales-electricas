import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from scipy import stats

st.set_page_config(page_title="Centrales eléctricas del mundo", layout="wide")
sns.set_style("whitegrid")

# Nombres en español para que el tablero lo entienda cualquier lector
NOMBRES = {"Solar": "Solar", "Hydro": "Hidráulica", "Wind": "Eólica", "Gas": "Gas", "Coal": "Carbón",
           "Oil": "Petróleo", "Biomass": "Biomasa", "Waste": "Residuos", "Nuclear": "Nuclear",
           "Geothermal": "Geotérmica", "Storage": "Almacenamiento", "Other": "Otros",
           "Cogeneration": "Cogeneración", "Petcoke": "Coque de petróleo", "Wave and Tidal": "Mareas y olas"}
def es(x, d=1):
    """Número con formato colombiano: punto de miles y coma decimal."""
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


TAMANOS = ["Pequeña (<10 MW)", "Mediana (10-100 MW)", "Grande (100-1000 MW)", "Muy grande (≥1000 MW)"]


@st.cache_data
def cargar_datos():
    cols = ["country_long", "name", "capacity_mw", "latitude", "longitude", "primary_fuel",
            "commissioning_year", "owner", "generation_gwh_2017"]
    df = pd.read_csv("global_power_plant_database.csv", usecols=cols, low_memory=False)
    df["combustible"] = df["primary_fuel"].map(NOMBRES)
    df["anio_puesta_marcha"] = np.floor(df["commissioning_year"])
    df["categoria_capacidad"] = pd.cut(df["capacity_mw"], bins=[0, 10, 100, 1000, np.inf],
                                       labels=TAMANOS, right=False)
    return df


df = cargar_datos()

# ---------------- Sidebar: filtros ----------------
with st.sidebar:
    st.header("Filtros")
    pais = st.selectbox("País:", ["Todos los países"] + sorted(df["country_long"].unique()),
                        help="Deja 'Todos los países' para ver la base completa.")
    orden_comb = df["combustible"].value_counts().index.tolist()
    combustibles = st.multiselect("Tipo de energía (combustible principal):", orden_comb, default=orden_comb)
    cap_min, cap_max = st.slider("Capacidad instalada de la central (MW):", min_value=0, max_value=23000,
                                 value=(0, 23000), step=50)
    st.caption("Las cifras y los gráficos se recalculan con cada cambio.")

df_f = df[df["combustible"].isin(combustibles) & df["capacity_mw"].between(cap_min, cap_max)]
if pais != "Todos los países":
    df_f = df_f[df_f["country_long"] == pais]

# ---------------- Encabezado ----------------
st.title("¿Cómo se produce la electricidad en el mundo?")
st.markdown("Tablero del análisis exploratorio de la **Global Power Plant Database** (World Resources Institute, "
            "versión 1.3.0): 34 936 centrales eléctricas de 167 países, con su capacidad, tipo de energía, "
            "ubicación, año de puesta en marcha y generación reportada.")

if df_f.empty:
    st.warning("Ninguna central cumple los filtros elegidos. Amplía el rango de capacidad o agrega tipos de energía.")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs(["Exploración de datos", "Visualizaciones", "Validación estadística", "Hallazgos"])

# ---------------- Exploración de datos ----------------
with tab1:
    st.subheader("Exploración de datos")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Centrales (registros)", es(len(df_f), 0))
    c2.metric("Capacidad media", f"{es(df_f['capacity_mw'].mean())} MW")
    desv = df_f["capacity_mw"].std() if len(df_f) > 1 else 0
    c3.metric("Desviación estándar", f"{es(desv)} MW")
    c4.metric("Capacidad total", f"{es(df_f['capacity_mw'].sum() / 1000)} GW")
    st.caption("La media se ve muy arriba de una central típica porque unas pocas plantas gigantes la elevan; "
               f"la mediana con estos filtros es {es(df_f['capacity_mw'].median())} MW.")
    tabla = (df_f[["name", "country_long", "combustible", "capacity_mw", "anio_puesta_marcha", "generation_gwh_2017"]]
             .rename(columns={"name": "Central", "country_long": "País", "combustible": "Tipo de energía",
                              "capacity_mw": "Capacidad (MW)", "anio_puesta_marcha": "Año de puesta en marcha",
                              "generation_gwh_2017": "Generación 2017 (GWh)"})
             .sort_values("Capacidad (MW)", ascending=False))
    st.dataframe(tabla, width="stretch", hide_index=True, height=380)

# ---------------- Visualizaciones (gráficos de la Tarea 3) ----------------
with tab2:
    st.subheader("Visualizaciones")
    g1, g2 = st.columns(2)

    with g1:  # Gráfico 1 de la Tarea 3: barras de frecuencias
        frec = df_f["combustible"].value_counts()
        fig, ax = plt.subplots(figsize=(7, 5))
        barras = ax.barh(frec.index[::-1], frec.values[::-1], color="gray", edgecolor="black")
        for b, v in zip(barras, frec.values[::-1]):
            ax.text(v, b.get_y() + b.get_height() / 2, " " + es(v, 0), va="center", fontsize=8)
        ax.set_title("Número de centrales eléctricas por tipo de energía")
        ax.set_xlabel("Número de centrales")
        ax.set_xlim(0, frec.max() * 1.18)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with g2:  # Gráfico 2 de la Tarea 3: boxplot por combustible
        orden = df_f.groupby("combustible")["capacity_mw"].median().sort_values(ascending=False).index
        fig, ax = plt.subplots(figsize=(7, 5))
        sns.boxplot(data=df_f, x="capacity_mw", y="combustible", order=orden, color="lightgray",
                    linecolor="black", fliersize=2, flierprops={"markerfacecolor": "gray", "alpha": 0.4}, ax=ax)
        ax.set_xscale("log")
        ax.set_title("Tamaño de las centrales según el tipo de energía")
        ax.set_xlabel("Capacidad instalada (MW, escala logarítmica)")
        ax.set_ylabel("")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    g3, g4 = st.columns(2)
    with g3:  # Gráfico 4 de la Tarea 3: dispersión capacidad vs generación
        pc = df_f[["capacity_mw", "generation_gwh_2017"]].dropna()
        pc = pc[pc["generation_gwh_2017"] > 0]
        fig, ax = plt.subplots(figsize=(7, 5))
        if len(pc) >= 3:
            ax.scatter(pc["capacity_mw"], pc["generation_gwh_2017"], s=8, color="gray", alpha=0.35, edgecolor="none")
            m, b = np.polyfit(np.log10(pc["capacity_mw"]), np.log10(pc["generation_gwh_2017"]), 1)
            xs = np.linspace(pc["capacity_mw"].min(), pc["capacity_mw"].max(), 200)
            ax.plot(xs, 10 ** (b + m * np.log10(xs)), color="black", linewidth=2, label="Tendencia")
            ax.set_xscale("log"); ax.set_yscale("log")
            ax.legend()
        else:
            ax.text(0.5, 0.5, "Sin datos de generación 2017 con estos filtros", ha="center", transform=ax.transAxes)
        ax.set_title(f"Capacidad instalada vs generación 2017 ({es(len(pc), 0)} centrales con dato)")
        ax.set_xlabel("Capacidad instalada (MW, escala log)")
        ax.set_ylabel("Generación 2017 (GWh, escala log)")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with g4:  # Gráfico 7 de la Tarea 3: tendencia temporal
        tmp = df_f.dropna(subset=["anio_puesta_marcha"])
        tmp = tmp[tmp["anio_puesta_marcha"].between(1990, 2019)]
        principales = tmp.groupby("combustible")["capacity_mw"].sum().nlargest(5).index
        piv = (tmp[tmp["combustible"].isin(principales)]
               .groupby(["anio_puesta_marcha", "combustible"])["capacity_mw"].sum().unstack().fillna(0) / 1000)
        piv = piv.reindex(range(1990, 2020), fill_value=0).rolling(3, center=True).mean()
        estilos = [("black", "-", "o"), ("dimgray", "--", "s"), ("gray", "-.", "^"), ("black", ":", "v"), ("darkgray", "-", "D")]
        fig, ax = plt.subplots(figsize=(7, 5))
        for c, (col, ls, mk) in zip(piv.columns, estilos):
            ax.plot(piv.index, piv[c], color=col, linestyle=ls, marker=mk, markersize=3, linewidth=1.4, label=c)
        ax.set_title("Capacidad puesta en marcha por año (media móvil de 3 años)")
        ax.set_xlabel("Año de puesta en marcha")
        ax.set_ylabel("Capacidad (GW por año)")
        if len(piv.columns):
            ax.legend(title="Tipo de energía", fontsize=8)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    st.caption("Solo la mitad de las centrales tiene año de puesta en marcha, por eso la curva de tendencia cae "
               "después de 2015: faltan registros recientes, no es que se haya dejado de construir.")

# ---------------- Validación estadística ----------------
with tab3:
    st.subheader("Validación estadística")
    st.markdown("**Pregunta:** ¿las centrales de carbón son, en promedio, más grandes que las de gas, o la diferencia "
                "podría ser casualidad?")
    carbon = df.loc[df["primary_fuel"] == "Coal", "capacity_mw"]
    gas = df.loc[df["primary_fuel"] == "Gas", "capacity_mw"]
    t, p = stats.ttest_ind(carbon, gas, equal_var=False)
    v1, v2, v3 = st.columns(3)
    v1.metric("Central de carbón promedio", f"{es(carbon.mean(), 0)} MW")
    v2.metric("Central de gas promedio", f"{es(gas.mean(), 0)} MW")
    v3.metric("Veces más grande", es(carbon.mean() / gas.mean()))
    st.success(
        f"Una central de carbón tiene en promedio {es(carbon.mean(), 0)} MW y una de gas {es(gas.mean(), 0)} MW, es decir, "
        "la de carbón es unas 2,3 veces más grande. La comparación se hizo con 2.330 centrales de carbón y 3.998 de gas, "
        "y una diferencia así de amplia en tantas plantas tiene menos de una probabilidad en un millón de deberse al azar. "
        "Se puede afirmar con confianza que, en el mundo, las centrales de carbón se construyen más grandes que las de gas. "
        "La prueba no explica el porqué; una razón probable es que el carbón se usa en grandes plantas que funcionan todo "
        "el día, mientras que el gas incluye muchas plantas pequeñas que se encienden en las horas de mayor consumo.")
    with st.expander("Detalle técnico (Tarea 3, Parte 1)"):
        st.markdown(f"Prueba t de Student para muestras independientes con corrección de Welch (las varianzas son "
                    f"distintas según Levene). H0: la capacidad media de carbón y gas es igual. "
                    f"t = {es(t, 3)}; p = {p:.2e}; α = 0,05, por lo que se rechaza H0. "
                    f"Con log10(capacidad) el resultado se mantiene (t = 33,05).")
    sub_c = df_f.loc[df_f["primary_fuel"] == "Coal", "capacity_mw"]
    sub_g = df_f.loc[df_f["primary_fuel"] == "Gas", "capacity_mw"]
    if len(sub_c) >= 2 and len(sub_g) >= 2:
        t2, p2 = stats.ttest_ind(sub_c, sub_g, equal_var=False)
        veredicto = ("la diferencia también es clara con estos filtros" if p2 < 0.05 and sub_c.mean() > sub_g.mean()
                     else "con estos filtros la diferencia ya no es clara (pocos datos o rangos de tamaño parecidos)")
        st.info(f"Con los filtros activos: carbón {es(sub_c.mean(), 0)} MW ({es(len(sub_c), 0)} centrales) y gas "
                f"{es(sub_g.mean(), 0)} MW ({es(len(sub_g), 0)} centrales); {veredicto}.")
    else:
        st.info("Para repetir la comparación con los filtros activos, incluye Carbón y Gas en el tipo de energía.")

# ---------------- Hallazgos (narrativa para audiencia no técnica) ----------------
with tab4:
    st.subheader("Hallazgos")
    st.caption("Esta sección resume la base completa, sin filtros.")
    st.markdown("""
#### ¿Qué analicé?
Se revisó un inventario mundial de 34 936 centrales eléctricas de 167 países, publicado por el World Resources
Institute. De cada central se conoce cuánta electricidad puede producir como máximo (su capacidad, en megavatios),
qué fuente usa (sol, agua, viento, gas, carbón y otras), dónde está, cuándo empezó a funcionar y, en parte de los
casos, cuánta energía produjo cada año entre 2013 y 2019.

#### ¿Qué encontré?
La mayoría de las centrales son pequeñas: la mitad tiene menos de 17 MW. Por número dominan las solares (3 de cada
10 plantas), pero solo aportan el 3 % de la capacidad. El carbón, con apenas el 7 % de las centrales, reúne el 34 %
de la capacidad, y le siguen el gas (26 %) y la hidráulica (19 %). Además, una central de carbón es en promedio 2,3
veces más grande que una de gas, y desde el año 2000 cada año se pone en marcha cerca de cuatro veces más capacidad
que antes.
""")
    h1, h2 = st.columns(2)
    with h1:
        resumen = pd.DataFrame({"Centrales": df["combustible"].value_counts(normalize=True) * 100,
                                "Capacidad": df.groupby("combustible")["capacity_mw"].sum() / df["capacity_mw"].sum() * 100})
        resumen = resumen.loc[["Carbón", "Gas", "Hidráulica", "Nuclear", "Eólica", "Solar"]]
        fig, ax = plt.subplots(figsize=(7, 4.5))
        resumen.plot.bar(ax=ax, color=["#bdbdbd", "#404040"], edgecolor="black", rot=0)
        ax.set_title("Muchas centrales no significa mucha energía")
        ax.set_ylabel("Porcentaje del total (%)")
        ax.set_xlabel("")
        ax.legend(["Parte de las centrales", "Parte de la capacidad para producir energía"], fontsize=8)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    with h2:
        gen = (df.dropna(subset=["generation_gwh_2017"]).groupby("categoria_capacidad", observed=True)
               ["generation_gwh_2017"].median())
        fig, ax = plt.subplots(figsize=(7, 4.5))
        ax.bar([t.split(" (")[0] for t in gen.index], gen.values, color="gray", edgecolor="black")
        ax.set_yscale("log")
        ax.set_title("Las centrales más grandes suelen producir más electricidad")
        ax.set_ylabel("Electricidad producida en 2017\n(GWh, central típica, escala log)")
        ax.set_xlabel("Tamaño de la central")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    st.markdown("""
#### ¿Qué significa?
Contar plantas da una idea equivocada de dónde sale la electricidad. Aunque hay miles de parques solares, la base
del suministro sigue en pocas centrales grandes de carbón, gas, agua y nucleares, de modo que una falla o el cierre
de una sola de ellas pesa más que el de cientos de plantas pequeñas. Las centrales con mayor capacidad suelen ser
también las que más electricidad entregan en el año, aunque esto no ocurre siempre: en las plantas de petróleo o de
respaldo la relación es débil, porque se encienden pocas horas. Que una planta sea grande no garantiza por sí solo que
produzca más; influyen también la demanda, el clima o el mantenimiento.

#### ¿Qué se recomendaría?
Para planear inversiones o medir el avance de la transición energética conviene mirar la capacidad y la energía
producida, no el número de proyectos. Las decisiones sobre reemplazar carbón deben enfocarse en las pocas centrales
grandes que concentran la capacidad. También se recomienda completar la información faltante (la mitad de las plantas
no tiene año de inicio y siete de cada diez no reportan generación) antes de usar estos datos para metas oficiales.
""")
    st.caption("Fuente: Global Power Plant Database v1.3.0, World Resources Institute (2021).")
