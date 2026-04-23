# Prueba de Hipótesis

Repositorio académico para el desarrollo de cuatro contrastes estadísticos, con datos, código, gráficos, resultados e informes por hipótesis. El proyecto está organizado para que el proceso sea entendible, reproducible y fácil de auditar en GitHub.

## Objetivo

Documentar de forma ordenada el análisis de:

- `Hipótesis 1`: prueba t de Student para muestras independientes.
- `Hipótesis 2`: prueba U de Mann-Whitney.
- `Hipótesis 3`: ANOVA de una vía.
- `Hipótesis 4`: correlación de Pearson.

## Estructura del proyecto

```text
Prueba de Hipótesis/
├── Hipótesis 1/
├── Hipótesis 2/
├── Hipótesis 3/
├── Hipótesis 4/
├── docs/
├── pipeline.py
├── requirements.txt
├── resumen_general.csv
└── resumen_general.md
```

Cada carpeta de hipótesis mantiene la misma organización:

- `datos/`: archivos `.csv` de trabajo.
- `codigo/`: scripts y notebooks del análisis.
- `graficos/`: histogramas, boxplots, Q-Q plots y visualizaciones.
- `resultados/`: tablas y salidas de pruebas estadísticas.
- `informe/`: informe técnico por hipótesis.

## Ejecución

Desde la raíz del repositorio:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 pipeline.py
```

El pipeline regenera los archivos operativos del entregable y actualiza el consolidado general.

## Versionamiento

La evidencia de organización, commits y publicación en GitHub está documentada en [docs/EVIDENCIA_VERSIONAMIENTO.md](docs/EVIDENCIA_VERSIONAMIENTO.md).
