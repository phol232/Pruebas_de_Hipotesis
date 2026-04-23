# Resumen general de hipótesis

Este resumen integra los resultados principales generados por `pipeline.py`. Los materiales previos del repositorio se conservaron intactos como auditoría y el análisis operativo se ejecutó exclusivamente sobre archivos CSV derivados.

| id | method | statistic | p_value | decision | conclusion | warning |
| --- | --- | --- | --- | --- | --- | --- |
| H1 | t-Student independiente | t = 18.6639 | 2.487e-52 | Se rechaza H0 | El Algoritmo A es significativamente más rápido que el Algoritmo B. | Sin advertencias críticas |
| H2 | Mann-Whitney U | U = 536.5000 | 1.922e-46 | Se rechaza H0 | La Red X presenta una latencia significativamente menor que la Red Y. | Shapiro-Wilk no rechazó normalidad en ninguno de los grupos; se mantiene Mann-Whitney por requerimiento de la actividad y como enfoque no paramétrico conservador. |
| H3 | ANOVA de una vía | F = 2059.9760 | 2.613e-226 | Se rechaza H0 | Existen diferencias significativas en el consumo de CPU entre los algoritmos evaluados. | Levene rechazó homocedasticidad; el ANOVA y el Tukey se reportan por requerimiento de la actividad y deben interpretarse con cautela. |
| H4 | Correlación de Pearson | r = 0.9996 | 3.757e-45 | Se rechaza H0 | Existe una correlación lineal positiva significativa entre las solicitudes concurrentes y el tiempo de respuesta. | Sin advertencias críticas |
