# ¿Cómo se produce la electricidad en el mundo? Dashboard de la Global Power Plant Database

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://dashboard-centrales-electricas.streamlit.app)

Este proyecto presenta en un dashboard interactivo de Streamlit el análisis exploratorio (EDA) que se hizo en la Tarea 3 del curso Programación para el análisis de datos. El tablero está pensado para directivos y profesionales que no trabajan con datos: permite filtrar las centrales por país, tipo de energía y capacidad, y explica los resultados en lenguaje sencillo.

Los datos son de la Global Power Plant Database del World Resources Institute (versión 1.3.0), una base abierta con 34 936 centrales eléctricas de 167 países. Para cada central trae la capacidad instalada en MW, el combustible principal, la ubicación, el año de puesta en marcha y, en parte de los casos, la generación anual entre 2013 y 2019.

Se eligió esta base porque mezcla variables numéricas muy asimétricas con variables categóricas, tiene suficientes registros para comparar grupos y trata un tema de interés para la planeación energética: qué tecnologías concentran realmente la capacidad de producir electricidad.

## Dashboard publicado

https://dashboard-centrales-electricas.streamlit.app

![Dashboard funcionando](captura_dashboard.png)

## Hallazgos principales

- La mitad de las centrales tiene menos de 16,7 MW, pero unas pocas plantas gigantes elevan la capacidad media a 163,4 MW.
- Las solares son el 30,5 % de las centrales y solo el 3,3 % de la capacidad; el carbón, con el 6,7 % de las plantas, reúne el 34,4 %.
- Una central de carbón tiene en promedio 844 MW y una de gas 373 MW (prueba t de Welch: t = 23,0; p < 0,001).
- La capacidad instalada y la generación de 2017 se mueven juntas (r = 0,84), aunque la relación cambia mucho según el combustible.
- Desde el año 2000 la capacidad puesta en marcha por año es cerca de cuatro veces la del periodo 1950-1999.

## Estructura del repositorio

| Archivo | Contenido |
|---|---|
| `app.py` | Código del dashboard |
| `global_power_plant_database.csv` | Dataset con las 11 columnas que usa el dashboard (3,3 MB) |
| `requirements.txt` | Librerías necesarias |
| `captura_dashboard.png` | Captura del dashboard |

El archivo original completo (36 columnas, 12 MB) se puede descargar del repositorio oficial del WRI: https://github.com/wri/global-power-plant-database (carpeta `output_database`). Para el dashboard se dejaron solo las columnas que se usan, sin quitar ninguna fila.

## Instalación y ejecución local

1. Instalar Python 3.10 o superior.
2. Clonar el repositorio:
   ```bash
   git clone https://github.com/EsnerOmarCamargo/dashboard-centrales-electricas.git
   cd dashboard-centrales-electricas
   ```
3. Instalar las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Ejecutar la aplicación:
   ```bash
   streamlit run app.py
   ```
5. Abrir http://localhost:8501 en el navegador.

## Autor

Esner Omar Camargo<br>
Curso: Programación para el análisis de datos (203008069)<br>
Universidad Nacional Abierta y a Distancia (UNAD)<br>
2 de diciembre de 2026
