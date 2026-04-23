# Informe técnico H1

## Contexto
Comparación del rendimiento en operaciones por segundo entre dos algoritmos de búsqueda independientes.

- H0: mu_A <= mu_B
- H1: mu_A > mu_B
- Nivel de significancia: α = 0.05

## Análisis exploratorio
Ambas muestras son independientes, con n = 150 por grupo y escala continua (operaciones por segundo). Los descriptivos muestran medias claramente separadas y dispersiones comparables; los histogramas (`graficos/histogramas_h1.png`) y los Q-Q plots (`graficos/h1_qq_1.png`, `graficos/h1_qq_2.png`) sugieren distribuciones aproximadamente normales, y el boxplot (`graficos/boxplot_h1.png`) evidencia que el Algoritmo A se ubica por encima del B sin solapamiento marcado de las cajas.

| grupo | n | media | desviacion_std | mediana | q1 | q3 | iqr | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Algoritmo A | 150 | 845.9247 | 32.1787 | 844.3500 | 825.8750 | 866.6750 | 40.8000 | 769.8000 | 930.8000 |
| Algoritmo B | 150 | 781.5433 | 27.3750 | 785.5500 | 764.5250 | 800.5500 | 36.0250 | 709.4000 | 848.0000 |

## Justificación de la prueba
Se compara la media de dos grupos independientes con variable cuantitativa continua y tamaño muestral grande (n₁ = n₂ = 150). La t de Student es la prueba paramétrica indicada cuando los datos son aproximadamente normales e independientes; la homocedasticidad se verificó con Levene y la normalidad con Shapiro-Wilk para decidir entre la versión clásica y la corrección de Welch. Como Levene arrojó p = 0.0706, se utilizó la t de Student con varianzas iguales. El contraste es unilateral superior porque la hipótesis de investigación sostiene que A es más rápido que B.

## Verificación de supuestos
| grupo | estadistico | p_valor | normalidad_al_5pct |
| --- | --- | --- | --- |
| Algoritmo A | 0.9907 | 0.4280 | Sí |
| Algoritmo B | 0.9870 | 0.1760 | Sí |
| Levene | 3.2919 | 0.0706 | Varianzas iguales |

## Resultado de la prueba

- Estadístico t: 18.6639
- gl: 298.0000
- p unilateral: 2.487e-52
- Diferencia de medias (A − B): 64.3813
- IC 95% de la diferencia: [57.5929, 71.1698]
- Decisión: Se rechaza H0

## Interpretación
El estadístico t = 18.6639 con 298.0000 grados de libertad arroja un p unilateral = 2.487e-52, muy por debajo de α = 0.05. Esto significa que, bajo H0, la probabilidad de observar una diferencia de medias igual o mayor a la obtenida es prácticamente nula, por lo que se rechaza H0. La diferencia estimada (A − B) = 64.3813 ops/s con IC 95% [57.5929, 71.1698] respalda la magnitud práctica del efecto.

## Conclusión
El Algoritmo A es significativamente más rápido que el Algoritmo B.

## Limitaciones
- No se identificaron limitaciones críticas adicionales.
