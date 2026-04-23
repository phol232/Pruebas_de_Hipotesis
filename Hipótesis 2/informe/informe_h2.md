# Informe técnico H2

## Contexto
Comparación de latencia en milisegundos entre dos redes de datos.

- H0: latencia_X >= latencia_Y
- H1: latencia_X < latencia_Y
- Nivel de significancia: α = 0.05

## Análisis exploratorio
Cada red cuenta con n = 150 mediciones independientes de latencia (ms). Los descriptivos muestran que la Red X tiene mediana y media inferiores a la Red Y. Los histogramas (`graficos/histogramas_h2.png`), el boxplot (`graficos/boxplot_h2.png`) y los Q-Q plots (`graficos/h2_qq_1.png`, `graficos/h2_qq_2.png`) muestran distribuciones con forma similar y dispersión moderada, lo que justifica comparar localización mediante rangos.

| grupo | n | media | desviacion_std | mediana | q1 | q3 | iqr | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Red X | 150 | 15.7513 | 2.8294 | 15.8500 | 14.0250 | 17.4750 | 3.4500 | 8.1000 | 23.4000 |
| Red Y | 150 | 25.2833 | 4.0906 | 25.5500 | 22.2250 | 27.6750 | 5.4500 | 12.0000 | 40.4000 |

## Justificación de la prueba
La actividad exige un contraste no paramétrico para dos muestras independientes. La U de Mann-Whitney compara la distribución de rangos entre grupos sin asumir normalidad y es robusta frente a asimetrías u outliers, por lo que es la alternativa adecuada cuando el interés se centra en la mediana o en un desplazamiento global de la distribución. El contraste es unilateral inferior porque la hipótesis de investigación plantea que la latencia de X es menor que la de Y.

## Verificación de supuestos
Aunque Mann-Whitney no requiere normalidad, se reporta Shapiro-Wilk a cada grupo como control adicional; la prueba también asume independencia y una forma de distribución comparable entre grupos, que se verifica visualmente en el boxplot y los histogramas.

| grupo | estadistico | p_valor | normalidad_al_5pct |
| --- | --- | --- | --- |
| Red X | 0.9957 | 0.9428 | Sí |
| Red Y | 0.9854 | 0.1133 | Sí |

## Resultado de la prueba

- Estadístico U: 536.5000
- p unilateral: 1.922e-46
- Decisión: Se rechaza H0

## Interpretación
El estadístico U = 536.5000 con p unilateral = 1.922e-46 es extremadamente pequeño frente a α = 0.05, por lo que la probabilidad de obtener un ordenamiento como el observado bajo H0 es despreciable. Esto respalda que la distribución de latencias de la Red X se desplaza consistentemente por debajo de la Red Y, coherente con la diferencia de medianas observada.

## Conclusión
La Red X presenta una latencia significativamente menor que la Red Y.

## Limitaciones
- Shapiro-Wilk no rechazó normalidad en ninguno de los grupos; se mantiene Mann-Whitney por requerimiento de la actividad y como enfoque no paramétrico conservador.
