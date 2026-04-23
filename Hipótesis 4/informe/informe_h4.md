# Informe técnico H4

## Contexto
Relación entre carga concurrente y tiempo de respuesta de un servidor web.

- H0: rho = 0
- H1: rho > 0
- Nivel de significancia: α = 0.05

## Análisis exploratorio
El dataset contiene n = 30 observaciones emparejadas con dos variables cuantitativas: solicitudes concurrentes y tiempo de respuesta (ms). Los histogramas (`graficos/histogramas_h4.png`) y el boxplot (`graficos/boxplot_h4.png`) muestran distribuciones sin outliers extremos; los Q-Q plots (`graficos/h4_qq_1.png`, `graficos/h4_qq_2.png`) son compatibles con normalidad. El diagrama de dispersión (`graficos/scatter_h4.png`) muestra una nube de puntos alineada sobre la recta de tendencia, lo que sugiere una relación lineal muy marcada.

| variable | n | media | desviacion_std | mediana | q1 | q3 | iqr | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Solicitudes_Concurrentes | 30 | 775.0000 | 440.1704 | 775.0000 | 412.5000 | 1137.5000 | 725.0000 | 50.0000 | 1500.0000 |
| Tiempo_Respuesta_ms | 30 | 1547.1267 | 873.5142 | 1563.2000 | 812.2500 | 2267.5750 | 1455.3250 | 95.4000 | 3015.9000 |

## Justificación de la prueba
La correlación de Pearson es apropiada cuando ambas variables son cuantitativas, la relación es aproximadamente lineal y las distribuciones marginales son razonablemente normales, condiciones que se cumplen tras el análisis exploratorio. Se utiliza el contraste unilateral positivo porque la hipótesis de investigación plantea que un mayor número de solicitudes concurrentes se asocia con un mayor tiempo de respuesta.

## Verificación de supuestos
Se evaluó la normalidad de cada variable y de los residuales del ajuste lineal con Shapiro-Wilk. La linealidad se revisó con el diagrama de dispersión y se controlaron valores influyentes mediante residuales estandarizados (|z| > 3).

| grupo | estadistico | p_valor | normalidad_al_5pct |
| --- | --- | --- | --- |
| Solicitudes concurrentes | 0.9575 | 0.2662 | Sí |
| Tiempo de respuesta | 0.9590 | 0.2922 | Sí |
| Residuales del ajuste lineal | 0.9539 | 0.2147 | Sí |

## Resultado de la prueba

- Coeficiente r: 0.9996
- p unilateral: 3.757e-45
- IC 95% para r: [0.9991, 0.9998]
- Fuerza de la relación: muy fuerte
- Outliers influyentes detectados: 0
- Decisión: Se rechaza H0

## Interpretación
El coeficiente r = 0.9996 indica una asociación lineal muy fuerte entre carga y tiempo de respuesta, y el p unilateral = 3.757e-45 es prácticamente cero, por lo que se rechaza H0. El IC 95% para r, [0.9991, 0.9998], no incluye cero, reforzando que la relación positiva es estable y no atribuible al azar muestral.

## Conclusión
Existe una correlación lineal positiva significativa entre las solicitudes concurrentes y el tiempo de respuesta.

## Limitaciones
- No se identificaron limitaciones críticas adicionales.
