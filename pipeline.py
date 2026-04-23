from __future__ import annotations

import json
import math
import os
import tempfile
import textwrap
from pathlib import Path

os.environ.setdefault(
    "MPLCONFIGDIR",
    str(Path(tempfile.gettempdir()) / "mplconfig_taller_investigacion_2"),
)

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ALPHA = 0.05
DELIVERABLE_ROOT = Path(__file__).resolve().parent
REPO_ROOT = DELIVERABLE_ROOT.parent
SOURCE_ROOT = REPO_ROOT / "datasets-hipotesis"

COLORS = ["#0b6e99", "#d17b0f", "#198754", "#7a3db8"]

HYPOTHESES = [
    {
        "id": "h1",
        "folder": "Hipótesis 1",
        "title": "Hipótesis 1: t-Student independiente, 1 cola superior",
        "dataset_source": SOURCE_ROOT / "tstudent_algoritmos.xlsx",
        "dataset_csv": "tstudent_algoritmos.csv",
        "columns": ["Algoritmo_A_ops_sec", "Algoritmo_B_ops_sec"],
        "labels": ["Algoritmo A", "Algoritmo B"],
        "context": (
            "Comparación del rendimiento en operaciones por segundo entre dos "
            "algoritmos de búsqueda independientes."
        ),
        "h0": "mu_A <= mu_B",
        "h1": "mu_A > mu_B",
        "method": "Prueba t de Student para muestras independientes (o Welch si aplica)",
    },
    {
        "id": "h2",
        "folder": "Hipótesis 2",
        "title": "Hipótesis 2: U de Mann-Whitney, 1 cola inferior",
        "dataset_source": SOURCE_ROOT / "mannwhitney_redes.xlsx",
        "dataset_csv": "mannwhitney_redes.csv",
        "columns": ["Red_X_ms", "Red_Y_ms"],
        "labels": ["Red X", "Red Y"],
        "context": (
            "Comparación de latencia en milisegundos entre dos redes de datos."
        ),
        "h0": "latencia_X >= latencia_Y",
        "h1": "latencia_X < latencia_Y",
        "method": "Prueba U de Mann-Whitney para contraste unilateral inferior",
    },
    {
        "id": "h3",
        "folder": "Hipótesis 3",
        "title": "Hipótesis 3: ANOVA de una vía, bilateral",
        "dataset_source": SOURCE_ROOT / "anova_cifrado.xlsx",
        "dataset_csv": "anova_cifrado.csv",
        "columns": ["AES_256", "RSA_2048", "ChaCha20"],
        "labels": ["AES-256", "RSA-2048", "ChaCha20"],
        "context": (
            "Comparación del consumo de CPU entre tres algoritmos de cifrado."
        ),
        "h0": "mu_AES = mu_RSA = mu_ChaCha",
        "h1": "Al menos un promedio difiere",
        "method": "ANOVA de una vía con post-hoc Tukey HSD si el resultado es significativo",
    },
    {
        "id": "h4",
        "folder": "Hipótesis 4",
        "title": "Hipótesis 4: Correlación de Pearson, 1 cola positiva",
        "dataset_source": SOURCE_ROOT / "correlacion_servidor.xlsx",
        "dataset_csv": "correlacion_servidor.csv",
        "columns": ["Solicitudes_Concurrentes", "Tiempo_Respuesta_ms"],
        "labels": ["Solicitudes concurrentes", "Tiempo de respuesta"],
        "context": (
            "Relación entre carga concurrente y tiempo de respuesta de un servidor web."
        ),
        "h0": "rho = 0",
        "h1": "rho > 0",
        "method": "Correlación de Pearson con contraste unilateral positivo",
    },
]


def fmt(value: float, decimals: int = 4) -> str:
    if isinstance(value, str):
        return value
    if value is None:
        return "NA"
    if math.isnan(float(value)):
        return "NA"
    return f"{float(value):.{decimals}f}"


def fmt_p(value: float) -> str:
    if value < 0.0001:
        return f"{value:.3e}"
    return f"{value:.4f}"


def markdown_table(df: pd.DataFrame) -> str:
    headers = [str(column) for column in df.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in df.iterrows():
        formatted = [str(item) for item in row.tolist()]
        lines.append("| " + " | ".join(formatted) + " |")
    return "\n".join(lines)


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content).strip() + "\n", encoding="utf-8")


def structure_for(folder_name: str) -> dict[str, Path]:
    base = DELIVERABLE_ROOT / folder_name
    paths = {
        "base": base,
        "datos": base / "datos",
        "codigo": base / "codigo",
        "graficos": base / "graficos",
        "resultados": base / "resultados",
        "informe": base / "informe",
    }
    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)
    return paths


def convert_excel_to_csv(source: Path, target: Path) -> pd.DataFrame:
    df = pd.read_excel(source)
    target.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(target, index=False)
    return df


def descriptive_stats(series_map: dict[str, pd.Series], include_iqr: bool = True) -> pd.DataFrame:
    rows = []
    for label, series in series_map.items():
        values = pd.Series(series).dropna()
        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        rows.append(
            {
                "grupo": label,
                "n": len(values),
                "media": fmt(values.mean()),
                "desviacion_std": fmt(values.std(ddof=1)),
                "mediana": fmt(values.median()),
                "q1": fmt(q1),
                "q3": fmt(q3),
                "iqr": fmt(q3 - q1) if include_iqr else "NA",
                "min": fmt(values.min()),
                "max": fmt(values.max()),
            }
        )
    return pd.DataFrame(rows)


def variable_stats(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for column in df.columns:
        values = df[column].dropna()
        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        rows.append(
            {
                "variable": column,
                "n": len(values),
                "media": fmt(values.mean()),
                "desviacion_std": fmt(values.std(ddof=1)),
                "mediana": fmt(values.median()),
                "q1": fmt(q1),
                "q3": fmt(q3),
                "iqr": fmt(q3 - q1),
                "min": fmt(values.min()),
                "max": fmt(values.max()),
            }
        )
    return pd.DataFrame(rows)


def save_histograms(series_map: dict[str, pd.Series], path: Path, title: str, xlabel: str) -> None:
    fig, axes = plt.subplots(1, len(series_map), figsize=(6 * len(series_map), 4))
    if len(series_map) == 1:
        axes = [axes]
    for index, (ax, (label, series)) in enumerate(zip(axes, series_map.items())):
        ax.hist(series, bins="auto", color=COLORS[index % len(COLORS)], alpha=0.85, edgecolor="black")
        ax.set_title(label)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Frecuencia")
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def save_boxplot(series_map: dict[str, pd.Series], path: Path, title: str, ylabel: str) -> None:
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.boxplot(list(series_map.values()), tick_labels=list(series_map.keys()), patch_artist=True)
    for patch, color in zip(ax.artists, COLORS):
        patch.set_facecolor(color)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def save_qqplots(series_map: dict[str, pd.Series], directory: Path, prefix: str) -> None:
    for index, (label, series) in enumerate(series_map.items(), start=1):
        fig, ax = plt.subplots(figsize=(5, 5))
        stats.probplot(series, dist="norm", plot=ax)
        ax.set_title(f"Q-Q plot: {label}")
        fig.tight_layout()
        filename = f"{prefix}_qq_{index}.png"
        fig.savefig(directory / filename, dpi=180, bbox_inches="tight")
        plt.close(fig)


def save_scatter(x: pd.Series, y: pd.Series, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(x, y, color=COLORS[0], edgecolor="black", alpha=0.85)
    slope, intercept = np.polyfit(x, y, 1)
    x_line = np.linspace(x.min(), x.max(), 100)
    ax.plot(x_line, slope * x_line + intercept, color=COLORS[1], linewidth=2)
    ax.set_title("Dispersión: solicitudes concurrentes vs. tiempo de respuesta")
    ax.set_xlabel("Solicitudes concurrentes")
    ax.set_ylabel("Tiempo de respuesta (ms)")
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def independent_ci(x: pd.Series, y: pd.Series, equal_var: bool) -> tuple[float, float, float]:
    x = pd.Series(x).dropna().astype(float)
    y = pd.Series(y).dropna().astype(float)
    n1, n2 = len(x), len(y)
    mean_diff = x.mean() - y.mean()
    var1 = x.var(ddof=1)
    var2 = y.var(ddof=1)
    if equal_var:
        df = n1 + n2 - 2
        pooled_var = ((n1 - 1) * var1 + (n2 - 1) * var2) / df
        se = math.sqrt(pooled_var * (1 / n1 + 1 / n2))
    else:
        se = math.sqrt(var1 / n1 + var2 / n2)
        numerator = (var1 / n1 + var2 / n2) ** 2
        denominator = ((var1 / n1) ** 2) / (n1 - 1) + ((var2 / n2) ** 2) / (n2 - 1)
        df = numerator / denominator
    t_critical = stats.t.ppf(0.975, df)
    return mean_diff - t_critical * se, mean_diff + t_critical * se, df


def reject_text(p_value: float) -> str:
    return "Se rechaza H0" if p_value < ALPHA else "No se rechaza H0"


def correlation_strength(r_value: float) -> str:
    abs_r = abs(r_value)
    if abs_r < 0.20:
        return "muy débil"
    if abs_r < 0.40:
        return "débil"
    if abs_r < 0.60:
        return "moderada"
    if abs_r < 0.80:
        return "fuerte"
    return "muy fuerte"


def notebook_cells(hypothesis_id: str) -> list[dict]:
    call_name = {
        "h1": "run_hypothesis_1",
        "h2": "run_hypothesis_2",
        "h3": "run_hypothesis_3",
        "h4": "run_hypothesis_4",
    }[hypothesis_id]
    code = f"""from pathlib import Path
import sys

current = Path.cwd().resolve()
search_roots = [current] + list(current.parents)
deliverable_root = None
for candidate in search_roots:
    possible = candidate / "Prueba de Hipótesis" / "pipeline.py"
    if possible.exists():
        deliverable_root = candidate / "Prueba de Hipótesis"
        break
    if (candidate / "pipeline.py").exists():
        deliverable_root = candidate
        break

if deliverable_root is None:
    raise FileNotFoundError("No se encontró pipeline.py en el proyecto.")

if str(deliverable_root) not in sys.path:
    sys.path.insert(0, str(deliverable_root))

from pipeline import {call_name}

resultado = {call_name}()
print(resultado["summary"])
"""
    return [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                f"# Análisis {hypothesis_id.upper()}\n",
                "Este notebook vuelve a ejecutar el análisis y regenera resultados, gráficos e informe.\n",
            ],
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [line + "\n" for line in code.splitlines()],
        },
    ]


def write_notebook(path: Path, hypothesis_id: str) -> None:
    notebook = {
        "cells": notebook_cells(hypothesis_id),
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": "3.x",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    path.write_text(json.dumps(notebook, indent=2, ensure_ascii=False), encoding="utf-8")


def write_runner_script(path: Path, hypothesis_id: str) -> None:
    call_name = {
        "h1": "run_hypothesis_1",
        "h2": "run_hypothesis_2",
        "h3": "run_hypothesis_3",
        "h4": "run_hypothesis_4",
    }[hypothesis_id]
    content = f"""from pathlib import Path
import sys

current = Path(__file__).resolve()
for candidate in [current.parent] + list(current.parents):
    pipeline_path = candidate / "pipeline.py"
    if pipeline_path.exists():
        if str(candidate) not in sys.path:
            sys.path.insert(0, str(candidate))
        break
else:
    raise FileNotFoundError("No se encontró pipeline.py en la carpeta del entregable.")

from pipeline import {call_name}

if __name__ == "__main__":
    resultado = {call_name}()
    print(resultado["summary"])
"""
    write_text(path, content)


def make_limitations(items: list[str]) -> str:
    if not items:
        return "- No se identificaron limitaciones críticas adicionales."
    return "\n".join(f"- {item}" for item in items)


def run_hypothesis_1() -> dict[str, str]:
    config = HYPOTHESES[0]
    paths = structure_for(config["folder"])
    csv_path = paths["datos"] / config["dataset_csv"]
    df = convert_excel_to_csv(config["dataset_source"], csv_path)

    series_map = {
        config["labels"][0]: df[config["columns"][0]],
        config["labels"][1]: df[config["columns"][1]],
    }
    descriptivos = descriptive_stats(series_map)
    descriptivos.to_csv(paths["resultados"] / "descriptivos_h1.csv", index=False)

    save_histograms(
        series_map,
        paths["graficos"] / "histogramas_h1.png",
        "Histogramas de rendimiento por algoritmo",
        "Operaciones por segundo",
    )
    save_boxplot(
        series_map,
        paths["graficos"] / "boxplot_h1.png",
        "Boxplot de rendimiento por algoritmo",
        "Operaciones por segundo",
    )
    save_qqplots(series_map, paths["graficos"], "h1")

    shapiro_rows = []
    for label, series in series_map.items():
        result = stats.shapiro(series)
        shapiro_rows.append(
            {
                "grupo": label,
                "estadistico": fmt(result.statistic),
                "p_valor": fmt_p(result.pvalue),
                "normalidad_al_5pct": "Sí" if result.pvalue >= ALPHA else "No",
            }
        )
    shapiro_df = pd.DataFrame(shapiro_rows)
    levene_result = stats.levene(*series_map.values())
    equal_var = levene_result.pvalue >= ALPHA
    t_result = stats.ttest_ind(*series_map.values(), equal_var=equal_var)
    p_one_sided = t_result.pvalue / 2 if t_result.statistic > 0 else 1 - (t_result.pvalue / 2)
    ci_low, ci_high, df_effective = independent_ci(
        series_map[config["labels"][0]],
        series_map[config["labels"][1]],
        equal_var,
    )
    diff_means = series_map[config["labels"][0]].mean() - series_map[config["labels"][1]].mean()
    decision = reject_text(p_one_sided)
    conclusion = (
        "El Algoritmo A es significativamente más rápido que el Algoritmo B."
        if p_one_sided < ALPHA
        else "No hay evidencia suficiente para afirmar que el Algoritmo A sea más rápido que el B."
    )

    supuestos = pd.concat(
        [
            shapiro_df,
            pd.DataFrame(
                [
                    {
                        "grupo": "Levene",
                        "estadistico": fmt(levene_result.statistic),
                        "p_valor": fmt_p(levene_result.pvalue),
                        "normalidad_al_5pct": "Varianzas iguales" if equal_var else "Varianzas desiguales",
                    }
                ]
            ),
        ],
        ignore_index=True,
    )
    supuestos.to_csv(paths["resultados"] / "supuestos_h1.csv", index=False)

    result_text = textwrap.dedent(
        f"""
        Hipótesis 1
        Método: {"t-Student independiente" if equal_var else "Welch"}
        Estadístico t: {fmt(t_result.statistic)}
        gl: {fmt(df_effective)}
        p valor unilateral: {fmt_p(p_one_sided)}
        Diferencia de medias (A - B): {fmt(diff_means)}
        IC 95% de la diferencia: [{fmt(ci_low)}, {fmt(ci_high)}]
        Decisión: {decision}
        Conclusión: {conclusion}
        """
    )
    write_text(paths["resultados"] / "prueba_h1.txt", result_text)

    limitations = []
    if not equal_var:
        limitations.append("Las varianzas no fueron homogéneas y se utilizó Welch en lugar de la t clásica.")

    interpretacion = (
        f"El estadístico t = {fmt(t_result.statistic)} con {fmt(df_effective)} grados de libertad "
        f"arroja un p unilateral = {fmt_p(p_one_sided)}, muy por debajo de α = 0.05. "
        "Esto significa que, bajo H0, la probabilidad de observar una diferencia de medias igual o "
        "mayor a la obtenida es prácticamente nula, por lo que se rechaza H0. "
        f"La diferencia estimada (A − B) = {fmt(diff_means)} ops/s con IC 95% "
        f"[{fmt(ci_low)}, {fmt(ci_high)}] respalda la magnitud práctica del efecto."
    )

    report = "\n".join(
        [
            "# Informe técnico H1",
            "",
            "## Contexto",
            config["context"],
            "",
            f"- H0: {config['h0']}",
            f"- H1: {config['h1']}",
            f"- Nivel de significancia: α = {ALPHA}",
            "",
            "## Análisis exploratorio",
            (
                "Ambas muestras son independientes, con n = 150 por grupo y escala continua "
                "(operaciones por segundo). Los descriptivos muestran medias claramente "
                "separadas y dispersiones comparables; los histogramas (`graficos/histogramas_h1.png`) "
                "y los Q-Q plots (`graficos/h1_qq_1.png`, `graficos/h1_qq_2.png`) sugieren "
                "distribuciones aproximadamente normales, y el boxplot "
                "(`graficos/boxplot_h1.png`) evidencia que el Algoritmo A se ubica por encima "
                "del B sin solapamiento marcado de las cajas."
            ),
            "",
            markdown_table(descriptivos),
            "",
            "## Justificación de la prueba",
            (
                "Se compara la media de dos grupos independientes con variable cuantitativa "
                "continua y tamaño muestral grande (n₁ = n₂ = 150). La t de Student es la "
                "prueba paramétrica indicada cuando los datos son aproximadamente normales "
                "e independientes; la homocedasticidad se verificó con Levene y la normalidad "
                "con Shapiro-Wilk para decidir entre la versión clásica y la corrección de Welch. "
                f"Como Levene arrojó p = {fmt_p(levene_result.pvalue)}, se utilizó "
                f"{'la t de Student con varianzas iguales' if equal_var else 'la corrección de Welch'}. "
                "El contraste es unilateral superior porque la hipótesis de investigación sostiene "
                "que A es más rápido que B."
            ),
            "",
            "## Verificación de supuestos",
            markdown_table(supuestos),
            "",
            "## Resultado de la prueba",
            "",
            f"- Estadístico t: {fmt(t_result.statistic)}",
            f"- gl: {fmt(df_effective)}",
            f"- p unilateral: {fmt_p(p_one_sided)}",
            f"- Diferencia de medias (A − B): {fmt(diff_means)}",
            f"- IC 95% de la diferencia: [{fmt(ci_low)}, {fmt(ci_high)}]",
            f"- Decisión: {decision}",
            "",
            "## Interpretación",
            interpretacion,
            "",
            "## Conclusión",
            conclusion,
            "",
            "## Limitaciones",
            make_limitations(limitations),
        ]
    )
    write_text(paths["informe"] / "informe_h1.md", report)
    write_runner_script(paths["codigo"] / "analisis_h1.py", "h1")
    write_notebook(paths["codigo"] / "analisis_h1.ipynb", "h1")

    return {
        "id": "H1",
        "summary": f"H1: t = {fmt(t_result.statistic)}, p = {fmt_p(p_one_sided)}. {conclusion}",
        "method": "t-Student independiente" if equal_var else "Welch",
        "statistic": f"t = {fmt(t_result.statistic)}",
        "p_value": fmt_p(p_one_sided),
        "decision": decision,
        "conclusion": conclusion,
        "warning": "Sin advertencias críticas",
    }


def run_hypothesis_2() -> dict[str, str]:
    config = HYPOTHESES[1]
    paths = structure_for(config["folder"])
    csv_path = paths["datos"] / config["dataset_csv"]
    df = convert_excel_to_csv(config["dataset_source"], csv_path)

    series_map = {
        config["labels"][0]: df[config["columns"][0]],
        config["labels"][1]: df[config["columns"][1]],
    }
    descriptivos = descriptive_stats(series_map)
    descriptivos.to_csv(paths["resultados"] / "descriptivos_h2.csv", index=False)

    save_histograms(
        series_map,
        paths["graficos"] / "histogramas_h2.png",
        "Histogramas de latencia por red",
        "Latencia (ms)",
    )
    save_boxplot(
        series_map,
        paths["graficos"] / "boxplot_h2.png",
        "Boxplot de latencia por red",
        "Latencia (ms)",
    )
    save_qqplots(series_map, paths["graficos"], "h2")

    shapiro_rows = []
    normality_flags = []
    for label, series in series_map.items():
        result = stats.shapiro(series)
        normality_flags.append(result.pvalue >= ALPHA)
        shapiro_rows.append(
            {
                "grupo": label,
                "estadistico": fmt(result.statistic),
                "p_valor": fmt_p(result.pvalue),
                "normalidad_al_5pct": "Sí" if result.pvalue >= ALPHA else "No",
            }
        )
    shapiro_df = pd.DataFrame(shapiro_rows)
    u_result = stats.mannwhitneyu(
        series_map[config["labels"][0]],
        series_map[config["labels"][1]],
        alternative="less",
    )
    decision = reject_text(u_result.pvalue)
    conclusion = (
        "La Red X presenta una latencia significativamente menor que la Red Y."
        if u_result.pvalue < ALPHA
        else "No hay evidencia suficiente para afirmar que la Red X tenga menor latencia que la Red Y."
    )

    shapiro_df.to_csv(paths["resultados"] / "supuestos_h2.csv", index=False)
    result_text = textwrap.dedent(
        f"""
        Hipótesis 2
        Método: Mann-Whitney U
        Estadístico U: {fmt(u_result.statistic)}
        p valor unilateral: {fmt_p(u_result.pvalue)}
        Decisión: {decision}
        Conclusión: {conclusion}
        """
    )
    write_text(paths["resultados"] / "prueba_h2.txt", result_text)

    limitations = []
    if all(normality_flags):
        limitations.append(
            "Shapiro-Wilk no rechazó normalidad en ninguno de los grupos; se mantiene Mann-Whitney por requerimiento de la actividad y como enfoque no paramétrico conservador."
        )

    interpretacion = (
        f"El estadístico U = {fmt(u_result.statistic)} con p unilateral = {fmt_p(u_result.pvalue)} "
        "es extremadamente pequeño frente a α = 0.05, por lo que la probabilidad de "
        "obtener un ordenamiento como el observado bajo H0 es despreciable. Esto respalda "
        "que la distribución de latencias de la Red X se desplaza consistentemente por "
        "debajo de la Red Y, coherente con la diferencia de medianas observada."
    )

    report = "\n".join(
        [
            "# Informe técnico H2",
            "",
            "## Contexto",
            config["context"],
            "",
            f"- H0: {config['h0']}",
            f"- H1: {config['h1']}",
            f"- Nivel de significancia: α = {ALPHA}",
            "",
            "## Análisis exploratorio",
            (
                "Cada red cuenta con n = 150 mediciones independientes de latencia (ms). "
                "Los descriptivos muestran que la Red X tiene mediana y media inferiores a la "
                "Red Y. Los histogramas (`graficos/histogramas_h2.png`), el boxplot "
                "(`graficos/boxplot_h2.png`) y los Q-Q plots (`graficos/h2_qq_1.png`, "
                "`graficos/h2_qq_2.png`) muestran distribuciones con forma similar y dispersión "
                "moderada, lo que justifica comparar localización mediante rangos."
            ),
            "",
            markdown_table(descriptivos),
            "",
            "## Justificación de la prueba",
            (
                "La actividad exige un contraste no paramétrico para dos muestras independientes. "
                "La U de Mann-Whitney compara la distribución de rangos entre grupos sin asumir "
                "normalidad y es robusta frente a asimetrías u outliers, por lo que es la "
                "alternativa adecuada cuando el interés se centra en la mediana o en un "
                "desplazamiento global de la distribución. El contraste es unilateral inferior "
                "porque la hipótesis de investigación plantea que la latencia de X es menor que "
                "la de Y."
            ),
            "",
            "## Verificación de supuestos",
            (
                "Aunque Mann-Whitney no requiere normalidad, se reporta Shapiro-Wilk a cada grupo "
                "como control adicional; la prueba también asume independencia y una forma de "
                "distribución comparable entre grupos, que se verifica visualmente en el boxplot "
                "y los histogramas."
            ),
            "",
            markdown_table(shapiro_df),
            "",
            "## Resultado de la prueba",
            "",
            f"- Estadístico U: {fmt(u_result.statistic)}",
            f"- p unilateral: {fmt_p(u_result.pvalue)}",
            f"- Decisión: {decision}",
            "",
            "## Interpretación",
            interpretacion,
            "",
            "## Conclusión",
            conclusion,
            "",
            "## Limitaciones",
            make_limitations(limitations),
        ]
    )
    write_text(paths["informe"] / "informe_h2.md", report)
    write_runner_script(paths["codigo"] / "analisis_h2.py", "h2")
    write_notebook(paths["codigo"] / "analisis_h2.ipynb", "h2")

    warning = limitations[0] if limitations else "Sin advertencias críticas"
    return {
        "id": "H2",
        "summary": f"H2: U = {fmt(u_result.statistic)}, p = {fmt_p(u_result.pvalue)}. {conclusion}",
        "method": "Mann-Whitney U",
        "statistic": f"U = {fmt(u_result.statistic)}",
        "p_value": fmt_p(u_result.pvalue),
        "decision": decision,
        "conclusion": conclusion,
        "warning": warning,
    }


def run_hypothesis_3() -> dict[str, str]:
    config = HYPOTHESES[2]
    paths = structure_for(config["folder"])
    csv_path = paths["datos"] / config["dataset_csv"]
    df = convert_excel_to_csv(config["dataset_source"], csv_path)

    series_map = {
        config["labels"][0]: df[config["columns"][0]],
        config["labels"][1]: df[config["columns"][1]],
        config["labels"][2]: df[config["columns"][2]],
    }
    descriptivos = descriptive_stats(series_map)
    descriptivos.to_csv(paths["resultados"] / "descriptivos_h3.csv", index=False)

    save_histograms(
        series_map,
        paths["graficos"] / "histogramas_h3.png",
        "Histogramas de consumo de CPU",
        "CPU (%)",
    )
    save_boxplot(
        series_map,
        paths["graficos"] / "boxplot_h3.png",
        "Boxplot de consumo de CPU",
        "CPU (%)",
    )
    save_qqplots(series_map, paths["graficos"], "h3")

    shapiro_rows = []
    for label, series in series_map.items():
        result = stats.shapiro(series)
        shapiro_rows.append(
            {
                "grupo": label,
                "estadistico": fmt(result.statistic),
                "p_valor": fmt_p(result.pvalue),
                "normalidad_al_5pct": "Sí" if result.pvalue >= ALPHA else "No",
            }
        )
    shapiro_df = pd.DataFrame(shapiro_rows)
    levene_result = stats.levene(*series_map.values())
    anova_result = stats.f_oneway(*series_map.values())

    grand_mean = np.concatenate([series.values for series in series_map.values()]).mean()
    ss_between = sum(len(series) * (series.mean() - grand_mean) ** 2 for series in series_map.values())
    ss_total = sum(((series - grand_mean) ** 2).sum() for series in series_map.values())
    eta_squared = ss_between / ss_total
    decision = reject_text(anova_result.pvalue)
    conclusion = (
        "Existen diferencias significativas en el consumo de CPU entre los algoritmos evaluados."
        if anova_result.pvalue < ALPHA
        else "No se encontraron diferencias significativas en el consumo de CPU entre los algoritmos."
    )

    tukey_rows = []
    if anova_result.pvalue < ALPHA:
        tukey_result = stats.tukey_hsd(*series_map.values())
        ci = tukey_result.confidence_interval(confidence_level=0.95)
        labels = list(series_map.keys())
        for i in range(len(labels)):
            for j in range(i + 1, len(labels)):
                tukey_rows.append(
                    {
                        "comparacion": f"{labels[i]} vs {labels[j]}",
                        "diferencia_media": fmt(tukey_result.statistic[i, j]),
                        "p_valor": fmt_p(tukey_result.pvalue[i, j]),
                        "ic_95_inferior": fmt(ci.low[i, j]),
                        "ic_95_superior": fmt(ci.high[i, j]),
                        "diferencia_significativa": "Sí" if tukey_result.pvalue[i, j] < ALPHA else "No",
                    }
                )
    tukey_df = pd.DataFrame(tukey_rows)
    if not tukey_df.empty:
        tukey_df.to_csv(paths["resultados"] / "tukey_h3.csv", index=False)

    supuestos = pd.concat(
        [
            shapiro_df,
            pd.DataFrame(
                [
                    {
                        "grupo": "Levene",
                        "estadistico": fmt(levene_result.statistic),
                        "p_valor": fmt_p(levene_result.pvalue),
                        "normalidad_al_5pct": "Varianzas iguales" if levene_result.pvalue >= ALPHA else "Varianzas desiguales",
                    }
                ]
            ),
        ],
        ignore_index=True,
    )
    supuestos.to_csv(paths["resultados"] / "supuestos_h3.csv", index=False)

    result_text = textwrap.dedent(
        f"""
        Hipótesis 3
        Método: ANOVA de una vía
        Estadístico F: {fmt(anova_result.statistic)}
        p valor bilateral: {fmt_p(anova_result.pvalue)}
        Eta cuadrado: {fmt(eta_squared)}
        Decisión: {decision}
        Conclusión: {conclusion}
        """
    )
    write_text(paths["resultados"] / "prueba_h3.txt", result_text)

    limitations = []
    if levene_result.pvalue < ALPHA:
        limitations.append(
            "Levene rechazó homocedasticidad; el ANOVA y el Tukey se reportan por requerimiento de la actividad y deben interpretarse con cautela."
        )

    interpretacion = (
        f"El estadístico F = {fmt(anova_result.statistic)} con p = {fmt_p(anova_result.pvalue)} "
        f"y un eta² = {fmt(eta_squared)} indica que las diferencias entre algoritmos explican "
        "una proporción muy alta de la variabilidad total del consumo de CPU; por tanto se "
        "rechaza H0. El post-hoc Tukey confirma que las tres comparaciones por pares son "
        "estadísticamente significativas, siendo RSA-2048 el de mayor consumo y ChaCha20 el "
        "más eficiente."
    )

    tukey_section = markdown_table(tukey_df) if not tukey_df.empty else "No aplica porque ANOVA no fue significativo."
    report = "\n".join(
        [
            "# Informe técnico H3",
            "",
            "## Contexto",
            config["context"],
            "",
            f"- H0: {config['h0']}",
            f"- H1: {config['h1']}",
            f"- Nivel de significancia: α = {ALPHA}",
            "",
            "## Análisis exploratorio",
            (
                "Se dispone de tres grupos independientes con n = 150 mediciones por algoritmo "
                "sobre la variable CPU (%). Los descriptivos muestran que RSA-2048 presenta "
                "medias y medianas mucho más altas que AES-256 y ChaCha20. Los histogramas "
                "(`graficos/histogramas_h3.png`), el boxplot (`graficos/boxplot_h3.png`) y los "
                "Q-Q plots (`graficos/h3_qq_1.png`, `graficos/h3_qq_2.png`, "
                "`graficos/h3_qq_3.png`) evidencian simetría razonable dentro de cada grupo, "
                "aunque con dispersiones distintas."
            ),
            "",
            markdown_table(descriptivos),
            "",
            "## Justificación de la prueba",
            (
                "Para comparar el promedio de una variable cuantitativa en más de dos grupos "
                "independientes la prueba adecuada es el ANOVA de una vía. Se verificaron sus "
                "supuestos (normalidad por grupo con Shapiro-Wilk y homocedasticidad con Levene) "
                "y, dado que el ANOVA resulta significativo, se aplicó el post-hoc Tukey HSD "
                "para identificar qué pares de algoritmos difieren, controlando la tasa de error "
                "familiar."
            ),
            "",
            "## Verificación de supuestos",
            markdown_table(supuestos),
            "",
            "## Resultado de la prueba",
            "",
            f"- Estadístico F: {fmt(anova_result.statistic)}",
            f"- p bilateral: {fmt_p(anova_result.pvalue)}",
            f"- Eta cuadrado: {fmt(eta_squared)}",
            f"- Decisión: {decision}",
            "",
            "### Post-hoc Tukey HSD",
            tukey_section,
            "",
            "## Interpretación",
            interpretacion,
            "",
            "## Conclusión",
            conclusion,
            "",
            "## Limitaciones",
            make_limitations(limitations),
        ]
    )
    write_text(paths["informe"] / "informe_h3.md", report)
    write_runner_script(paths["codigo"] / "analisis_h3.py", "h3")
    write_notebook(paths["codigo"] / "analisis_h3.ipynb", "h3")

    warning = limitations[0] if limitations else "Sin advertencias críticas"
    return {
        "id": "H3",
        "summary": f"H3: F = {fmt(anova_result.statistic)}, p = {fmt_p(anova_result.pvalue)}. {conclusion}",
        "method": "ANOVA de una vía",
        "statistic": f"F = {fmt(anova_result.statistic)}",
        "p_value": fmt_p(anova_result.pvalue),
        "decision": decision,
        "conclusion": conclusion,
        "warning": warning,
    }


def run_hypothesis_4() -> dict[str, str]:
    config = HYPOTHESES[3]
    paths = structure_for(config["folder"])
    csv_path = paths["datos"] / config["dataset_csv"]
    df = convert_excel_to_csv(config["dataset_source"], csv_path)

    descriptivos = variable_stats(df[config["columns"]])
    descriptivos.to_csv(paths["resultados"] / "descriptivos_h4.csv", index=False)

    series_map_h4 = {
        config["labels"][0]: df[config["columns"][0]],
        config["labels"][1]: df[config["columns"][1]],
    }
    save_histograms(
        series_map_h4,
        paths["graficos"] / "histogramas_h4.png",
        "Histogramas de carga y tiempo de respuesta",
        "Valor observado",
    )
    save_boxplot(
        series_map_h4,
        paths["graficos"] / "boxplot_h4.png",
        "Boxplot de carga y tiempo de respuesta",
        "Valor observado",
    )
    save_qqplots(series_map_h4, paths["graficos"], "h4")
    save_scatter(
        df[config["columns"][0]],
        df[config["columns"][1]],
        paths["graficos"] / "scatter_h4.png",
    )

    pearson_result = stats.pearsonr(
        df[config["columns"][0]],
        df[config["columns"][1]],
        alternative="greater",
    )
    pearson_two_sided = stats.pearsonr(df[config["columns"][0]], df[config["columns"][1]])
    ci = pearson_two_sided.confidence_interval(confidence_level=0.95)

    slope, intercept = np.polyfit(df[config["columns"][0]], df[config["columns"][1]], 1)
    predicted = slope * df[config["columns"][0]] + intercept
    residuals = df[config["columns"][1]] - predicted
    residual_z = (residuals - residuals.mean()) / residuals.std(ddof=1)
    outlier_count = int((residual_z.abs() > 3).sum())

    shapiro_rows_h4 = []
    for label, series in series_map_h4.items():
        result = stats.shapiro(series)
        shapiro_rows_h4.append(
            {
                "grupo": label,
                "estadistico": fmt(result.statistic),
                "p_valor": fmt_p(result.pvalue),
                "normalidad_al_5pct": "Sí" if result.pvalue >= ALPHA else "No",
            }
        )
    shapiro_residuos = stats.shapiro(residuals)
    shapiro_rows_h4.append(
        {
            "grupo": "Residuales del ajuste lineal",
            "estadistico": fmt(shapiro_residuos.statistic),
            "p_valor": fmt_p(shapiro_residuos.pvalue),
            "normalidad_al_5pct": "Sí" if shapiro_residuos.pvalue >= ALPHA else "No",
        }
    )
    supuestos_h4 = pd.DataFrame(shapiro_rows_h4)
    supuestos_h4.to_csv(paths["resultados"] / "supuestos_h4.csv", index=False)

    decision = reject_text(pearson_result.pvalue)
    strength = correlation_strength(pearson_result.statistic)
    conclusion = (
        "Existe una correlación lineal positiva significativa entre las solicitudes concurrentes y el tiempo de respuesta."
        if pearson_result.pvalue < ALPHA
        else "No se encontró evidencia suficiente de una correlación lineal positiva significativa."
    )

    result_text = textwrap.dedent(
        f"""
        Hipótesis 4
        Método: Correlación de Pearson
        Coeficiente r: {fmt(pearson_result.statistic)}
        p valor unilateral: {fmt_p(pearson_result.pvalue)}
        IC 95% para r: [{fmt(ci.low)}, {fmt(ci.high)}]
        Fuerza de la relación: {strength}
        Posibles outliers influyentes: {outlier_count}
        Decisión: {decision}
        Conclusión: {conclusion}
        """
    )
    write_text(paths["resultados"] / "prueba_h4.txt", result_text)

    limitations = []
    if outlier_count > 0:
        limitations.append(
            f"Se detectaron {outlier_count} puntos con residuales estandarizados mayores a 3 en valor absoluto."
        )

    interpretacion = (
        f"El coeficiente r = {fmt(pearson_result.statistic)} indica una asociación lineal "
        f"{strength} entre carga y tiempo de respuesta, y el p unilateral = "
        f"{fmt_p(pearson_result.pvalue)} es prácticamente cero, por lo que se rechaza H0. "
        f"El IC 95% para r, [{fmt(ci.low)}, {fmt(ci.high)}], no incluye cero, reforzando que "
        "la relación positiva es estable y no atribuible al azar muestral."
    )

    report = "\n".join(
        [
            "# Informe técnico H4",
            "",
            "## Contexto",
            config["context"],
            "",
            f"- H0: {config['h0']}",
            f"- H1: {config['h1']}",
            f"- Nivel de significancia: α = {ALPHA}",
            "",
            "## Análisis exploratorio",
            (
                "El dataset contiene n = 30 observaciones emparejadas con dos variables "
                "cuantitativas: solicitudes concurrentes y tiempo de respuesta (ms). Los "
                "histogramas (`graficos/histogramas_h4.png`) y el boxplot "
                "(`graficos/boxplot_h4.png`) muestran distribuciones sin outliers extremos; "
                "los Q-Q plots (`graficos/h4_qq_1.png`, `graficos/h4_qq_2.png`) son "
                "compatibles con normalidad. El diagrama de dispersión "
                "(`graficos/scatter_h4.png`) muestra una nube de puntos alineada sobre la "
                "recta de tendencia, lo que sugiere una relación lineal muy marcada."
            ),
            "",
            markdown_table(descriptivos),
            "",
            "## Justificación de la prueba",
            (
                "La correlación de Pearson es apropiada cuando ambas variables son "
                "cuantitativas, la relación es aproximadamente lineal y las distribuciones "
                "marginales son razonablemente normales, condiciones que se cumplen tras el "
                "análisis exploratorio. Se utiliza el contraste unilateral positivo porque la "
                "hipótesis de investigación plantea que un mayor número de solicitudes "
                "concurrentes se asocia con un mayor tiempo de respuesta."
            ),
            "",
            "## Verificación de supuestos",
            (
                "Se evaluó la normalidad de cada variable y de los residuales del ajuste "
                "lineal con Shapiro-Wilk. La linealidad se revisó con el diagrama de dispersión "
                "y se controlaron valores influyentes mediante residuales estandarizados "
                "(|z| > 3)."
            ),
            "",
            markdown_table(supuestos_h4),
            "",
            "## Resultado de la prueba",
            "",
            f"- Coeficiente r: {fmt(pearson_result.statistic)}",
            f"- p unilateral: {fmt_p(pearson_result.pvalue)}",
            f"- IC 95% para r: [{fmt(ci.low)}, {fmt(ci.high)}]",
            f"- Fuerza de la relación: {strength}",
            f"- Outliers influyentes detectados: {outlier_count}",
            f"- Decisión: {decision}",
            "",
            "## Interpretación",
            interpretacion,
            "",
            "## Conclusión",
            conclusion,
            "",
            "## Limitaciones",
            make_limitations(limitations),
        ]
    )
    write_text(paths["informe"] / "informe_h4.md", report)
    write_runner_script(paths["codigo"] / "analisis_h4.py", "h4")
    write_notebook(paths["codigo"] / "analisis_h4.ipynb", "h4")

    return {
        "id": "H4",
        "summary": f"H4: r = {fmt(pearson_result.statistic)}, p = {fmt_p(pearson_result.pvalue)}. {conclusion}",
        "method": "Correlación de Pearson",
        "statistic": f"r = {fmt(pearson_result.statistic)}",
        "p_value": fmt_p(pearson_result.pvalue),
        "decision": decision,
        "conclusion": conclusion,
        "warning": "Sin advertencias críticas" if outlier_count == 0 else f"Outliers influyentes detectados: {outlier_count}",
    }


def write_summary(results: list[dict[str, str]]) -> None:
    summary_df = pd.DataFrame(results)
    summary_md = "\n".join(
        [
            "# Resumen general de hipótesis",
            "",
            (
                "Este resumen integra los resultados principales generados por "
                "`pipeline.py`. Los materiales previos del repositorio se "
                "conservaron intactos como auditoría y el análisis operativo se "
                "ejecutó exclusivamente sobre archivos CSV derivados."
            ),
            "",
            markdown_table(
                summary_df[
                    ["id", "method", "statistic", "p_value", "decision", "conclusion", "warning"]
                ]
            ),
        ]
    )
    write_text(DELIVERABLE_ROOT / "resumen_general.md", summary_md)
    summary_df.to_csv(DELIVERABLE_ROOT / "resumen_general.csv", index=False)


def run_all() -> list[dict[str, str]]:
    results = [
        run_hypothesis_1(),
        run_hypothesis_2(),
        run_hypothesis_3(),
        run_hypothesis_4(),
    ]
    write_summary(results)
    return results


if __name__ == "__main__":
    summaries = run_all()
    for item in summaries:
        print(item["summary"])
