# Informe técnico H3

## Contexto
Comparación del consumo de CPU entre tres algoritmos de cifrado.

- H0: mu_AES = mu_RSA = mu_ChaCha
- H1: Al menos un promedio difiere
- Nivel de significancia: α = 0.05

## Análisis exploratorio
Se dispone de tres grupos independientes con n = 150 mediciones por algoritmo sobre la variable CPU (%). Los descriptivos muestran que RSA-2048 presenta medias y medianas mucho más altas que AES-256 y ChaCha20. Los histogramas (`graficos/histogramas_h3.png`), el boxplot (`graficos/boxplot_h3.png`) y los Q-Q plots (`graficos/h3_qq_1.png`, `graficos/h3_qq_2.png`, `graficos/h3_qq_3.png`) evidencian simetría razonable dentro de cada grupo, aunque con dispersiones distintas.

| grupo | n | media | desviacion_std | mediana | q1 | q3 | iqr | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AES-256 | 150 | 11.8360 | 1.8796 | 11.9000 | 10.6250 | 12.9750 | 2.3500 | 6.8000 | 16.9000 |
| RSA-2048 | 150 | 25.2140 | 3.0673 | 25.4500 | 22.9250 | 27.0000 | 4.0750 | 15.3000 | 36.6000 |
| ChaCha20 | 150 | 10.0807 | 1.4231 | 10.0500 | 9.1000 | 11.0000 | 1.9000 | 6.8000 | 13.3000 |

## Justificación de la prueba
Para comparar el promedio de una variable cuantitativa en más de dos grupos independientes la prueba adecuada es el ANOVA de una vía. Se verificaron sus supuestos (normalidad por grupo con Shapiro-Wilk y homocedasticidad con Levene) y, dado que el ANOVA resulta significativo, se aplicó el post-hoc Tukey HSD para identificar qué pares de algoritmos difieren, controlando la tasa de error familiar.

## Verificación de supuestos
| grupo | estadistico | p_valor | normalidad_al_5pct |
| --- | --- | --- | --- |
| AES-256 | 0.9957 | 0.9413 | Sí |
| RSA-2048 | 0.9853 | 0.1117 | Sí |
| ChaCha20 | 0.9925 | 0.6243 | Sí |
| Levene | 33.5165 | 2.737e-14 | Varianzas desiguales |

## Resultado de la prueba

- Estadístico F: 2059.9760
- p bilateral: 2.613e-226
- Eta cuadrado: 0.9021
- Decisión: Se rechaza H0

### Post-hoc Tukey HSD
| comparacion | diferencia_media | p_valor | ic_95_inferior | ic_95_superior | diferencia_significativa |
| --- | --- | --- | --- | --- | --- |
| AES-256 vs RSA-2048 | -13.3780 | 0.000e+00 | -13.9845 | -12.7715 | Sí |
| AES-256 vs ChaCha20 | 1.7553 | 9.710e-11 | 1.1488 | 2.3618 | Sí |
| RSA-2048 vs ChaCha20 | 15.1333 | 0.000e+00 | 14.5268 | 15.7398 | Sí |

## Interpretación
El estadístico F = 2059.9760 con p = 2.613e-226 y un eta² = 0.9021 indica que las diferencias entre algoritmos explican una proporción muy alta de la variabilidad total del consumo de CPU; por tanto se rechaza H0. El post-hoc Tukey confirma que las tres comparaciones por pares son estadísticamente significativas, siendo RSA-2048 el de mayor consumo y ChaCha20 el más eficiente.

## Conclusión
Existen diferencias significativas en el consumo de CPU entre los algoritmos evaluados.

## Limitaciones
- Levene rechazó homocedasticidad; el ANOVA y el Tukey se reportan por requerimiento de la actividad y deben interpretarse con cautela.
