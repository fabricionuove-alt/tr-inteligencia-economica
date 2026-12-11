# 16 — Por qué le gana #286 al SPY, medido (para gestores y quants)

9-12-2026. Todo número de este documento sale de un script que se corrió hoy, en CPU, sobre las salidas ya guardadas de #286 (no se reentrenó nada). Scripts en `entrenar/`:

| Script | Qué hace | Salida |
|---|---|---|
| `explica_base.py` | Reproduce la elección anual de `eval286.py` (da +6,23, igual al registro), arma pesos por mes y retornos de 1 mes | `C:/ie-cache/explica/panel.npz` |
| `explica_limpio.py` | Compara el «SPY» reconstruido con la composición histórica del S&P 500 | `limpio.txt`, máscara `limpio_sp.npy` |
| `explica_factores.py` | Serie mensual activa, métricas de gestor, factores, regresiones, concentración, capacidad (`LIMPIO=sp` para el universo limpio) | `factores.txt`, `factores_sp.txt` |
| `explica_deflactado.py` | Sharpe deflactado y Harvey-Liu-Zhu | `deflactado.txt` |
| `explica_ig.py` | Gradientes integrados (#291) por columna y redundancia | `ig.txt` |
| `explica_sectores.py` | Brinson por sector (SIC de la SEC), qué son los «faltantes», inclinación fija a tecnología | `sectores.txt` |

## Actualización 11-12-2026: la red vigente es #295

Este documento encontró empresas mal medidas: CPK a USD 3,2 billones, Ameri Metro a USD 2,4 billones y BeiGene inflada. Se corrigieron sin mirar el futuro (regla en `prep295.py`, preregistrada en `11-registro-de-senales.md`), se reentrenó y salió **#295**. Desde el 9-12, Rt y Tr usan la #295. Resultados, netos de costos, 2017-2026, todo fuera de muestra:

| | Ganancia/año vs SPY | Intervalo 95 % | p | 2021-2026 |
|---|---|---|---|---|
| #286 (la de este documento), medida en el universo corregido | +7,14 | — | 0,0020 | +2,60 |
| **#295 (datos corregidos, 5 semillas)** | **+8,41** | +3,26 a +14,19 | 0,0002 | **+4,11** |
| #296c (datos corregidos, 20 semillas) | +7,13 | — | 0,0002 | +4,39 |
| Ensayo plantado (control: tiene que encontrar la señal puesta a mano) | +13,58 | — | <0,0001 | — |

Hay tres razones de por qué mejoró, medidas como red neuronal en #296:
- **Menos ruido en el gradiente.** Las filas mal medidas llevaban entre el 0,6 y el 3,8 % del gradiente por año, pero el 17 % en 2020, con un mes al 46 %. La red aprendía de empresas que no existían a ese tamaño.
- **Es la misma función, más nítida.** Las inclinaciones de #286 y #295 correlacionan 0,89, y #295 apuesta un poco más fuerte (dispersión 1,16 contra 0,96).
- **No es suerte de semilla.** Con 20 semillas, los datos limpios dan +0,76 por año más que los sucios (vara fijada antes: 0,70).

**Lo que sigue valiendo de abajo:**
- La ganancia sigue siendo, sobre todo, asignación a tecnología y a pocas gigantes.
- La vara de las pruebas múltiples (N ≈ 295) sigue sin pasarse.
- Lo que falta es tiempo en vivo.

**Volatilidad y Sharpe de #295** (`entrenar/explica295_vol.py`): serie mensual, tres tramos, neta de costos. Su ganancia activa da +8,06 por año, contra +8,41 del registro.

| 2017-2026 | Rinde/año | Volatilidad/año | Sharpe |
|---|---|---|---|
| SPY (sin las filas mal medidas) | 11,7 % | 13,1 % | 0,70 |
| #295 | 19,8 % | 16,2 % | **1,06** |

- **Riesgo relativo, 2017-2026:** beta 1,14, error de seguimiento 6,6 %, IR 1,23.
- **2021-2026:** el SPY rinde 10,8 % con volatilidad 12,0 % y Sharpe 0,61. La #295 rinde 14,5 % con volatilidad 14,5 % y Sharpe 0,76, con IR 0,60.

**Dos límites que encontró una revisión externa el 11-12-2026**, comprobados en los datos:
- **Faltan empresas.** El «SPY» de toda la prueba es un índice reconstruido en el que faltan Alphabet y Meta (no quedaron enlazadas en la base), y Berkshire desde 2020-03. La red tampoco puede invertir en ellas. Contra el SPY real la cifra puede cambiar en cualquier dirección; no se midió.
- **Precios mensuales suavizados.** Son la mediana de los precios diarios de los archivos de «fails-to-deliver» de la SEC, no cierres. El retorno de la fila M va de la mediana de M+1 a la de M+2. Eso baja la volatilidad y sube el Sharpe de los dos lados por igual, así que los Sharpe absolutos están algo inflados y la comparación entre los dos es pareja.

Las regresiones de factores, el Brinson y el Sharpe deflactado de las secciones 1 a 3 son de #286 y **no se recorrieron para #295**.

## Resumen en cinco líneas (de #286)

1. Neto de costos, contra el «SPY» sin extranjeras, 2017-2026 (114 meses, todos fuera de muestra): **+5,5 puntos por año, IR 0,73, t 2,3**; en el universo corregido (sin empresas mal medidas) **+6,6, IR 0,99, t 2,6**.
2. **No es un factor clásico**: con 9 factores (mercado, tamaño, valor, impulso, reversión, rentabilidad, inversión, calidad, baja volatilidad) queda un alfa de +6,1 (t 2,4) / +4,5 (t 2,0), con R² 0,35. Lo que sí carga es **anti-valor** (compra caras).
3. **Pero es, en buena parte, una apuesta a tecnología y a tres acciones**: el 58 % de la ganancia bruta es asignación entre sectores (tecnología +22 puntos de peso en promedio). Apple, Microsoft y Tesla suman ~48 de los ~56 puntos acumulados. Sin las 5 acciones que más aportan quedan +0,4 / +1,1 por año.
4. **Casi todo es 2019-2020.** Sin esos dos años: +1,6 (t 0,6) / +2,1 (t 0,8). En 2021-2026: +1,7 (t 0,6) / +2,5 (t 0,9). Una inclinación fija a tecnología, sin red, dio +1,8 en el mismo tramo.
5. **Con ~291 pruebas en el registro no pasa la vara de las pruebas múltiples**: Sharpe deflactado entre 0,02 y 0,43 (hace falta > 0,95); t exigido por Bonferroni con N = 291: 3,76.

Veredicto honesto: hay una señal real y fuera de muestra (la red, entrenada sólo con el pasado, sobreponderó a las gigantes tecnológicas en el momento justo y subponderó financieras), pero la evidencia estadística de que eso sea habilidad repetible, y no un acierto de 2019-2020 sobre tres nombres, **no alcanza** para un escéptico. Lo que falta es tiempo en vivo.

---

## 0. Qué es la cartera, en términos de gestor

- **Universo y referencia.** Cada mes, las ~496 empresas más grandes por valor de mercado que presentan informes a la SEC, sin emisores extranjeros (20-F/40-F en los 60 meses previos). Ponderadas por valor = el «SPY» de referencia. **No es el S&P 500 oficial**: ver §6.
- **Etapa 1** (red-SPY): una red aprende a reproducir los pesos del índice desde los rasgos de cada empresa (softmax sobre pesos); fuera de muestra da el SPY exacto (diferencia ≤ 0,15 pts/año, correlación 1,0000; #282).
- **Etapa 2** (la mejora): peso = softmax(log peso de la etapa 1 + g), con g = 3·tanh(red 32-16-8) acotado a ±3 (un peso puede multiplicarse o dividirse hasta por e³ ≈ 20). Arranca en g = 0 = SPY exacto. Entradas: 58 rasgos en percentiles del mes (+ marca de faltante de cada uno), log del peso y puesto en el índice, 8 estilos, 2 datos del mercado y sus productos.
- **Objetivo de entrenamiento**, por mes: ganancia activa a 3 meses − 0,004 × rotación − λ·(ganancia)². Es una función de utilidad media-varianza sobre el rendimiento activo con costo de transacción (en la línea de las *parametric portfolio policies* de [Brandt, Santa-Clara y Valkanov, RFS 2009](https://econpapers.repec.org/RePEc:oup:rfinst:v:22:y:2009:i:9:p:3411-3447)).
- **Entrenamiento**: cada año a se entrena sólo con meses ≤ a·12−6, validación intercalada con purga, 5 semillas promediadas. **Elección anual** entre λ5, λ15 y «quedarse en el SPY» con el desempeño de los meses ya conocidos. Resultado: λ5 todos los años salvo 2023 (SPY).
- **Juicio**: 2017-2026 fuera de muestra (criterio enmendado antes de correr los datos reales; ver #284). Costo: 0,4 % sobre la rotación de la cartera entera (no sólo la activa: es conservador).

### Cómo paso de la cifra del registro a una serie mensual normal

La cifra del registro (+6,23 pts/año, p 0,0018) es el retorno a 3 meses medido cada mes (solapado) ×4. Para un gestor hace falta una serie mensual sin solapamiento. Uso dos implementaciones, ambas con costo 0,4 % × rotación:

- **escalonada** (principal): 1/3 del capital en cada una de las carteras de los últimos 3 meses (como [Jegadeesh y Titman, JF 1993](https://econpapers.repec.org/RePEc:bla:jfinan:v:48:y:1993:i:1:p:65-91)). Coherente con el horizonte de 3 meses con que se entrenó.
- **mensual**: se rearma todos los meses.

Control de alineación: el compuesto de los tres retornos de 1 mes coincide con la etiqueta de 3 meses (diferencia mediana 2e-8).

| 2017-2026 (universo original) | bruto | neto | rotación/mes | se aparta del SPY |
|---|---|---|---|---|
| registro (3 m solapado) | — | +6,23 | — | — |
| escalonada | +5,85 | **+5,52** | 6,8 % | 38,5 % |
| mensual | +5,49 | +4,88 | 12,7 % | 39,0 % |

La diferencia con +6,23 viene de medir el costo sobre la cartera compuesta y de pasar de 3 meses solapados a meses calendario; el orden de magnitud se mantiene.

---

## 1. ¿Alfa o factores conocidos?

**No hay factores Fama-French oficiales en el disco** (sólo `fuentes/french/Portfolios_Formed_on_ME.csv` y `..._VAR.csv`). No bajé nada: **pendiente** correr lo mismo con los factores oficiales de Ken French (FF5 + momentum). Mientras tanto armé factores aproximados **dentro del mismo universo**, long-short por quintiles ponderados por valor, con los mismos retornos de 1 mes (así comparten el mismo error de medición de precios que la cartera):

| Factor | Definición aproximada | Media 2017-2026 (pts/año) |
|---|---|---|
| MKT | SPY reconstruido − letra a 3 meses (H.15) | +10,6 |
| SMB | chicas − grandes (valor de mercado) | −6,0 |
| HML | libro/precio alto − bajo | −5,4 |
| UMD | impulso 2-12 meses | +5,0 |
| STR | perdedoras del último mes − ganadoras | +3,8 |
| RMW | ROE alto − bajo | +3,2 |
| CMA | crecimiento de ventas bajo − alto (no hay crecimiento de activos en los datos) | −1,5 |
| QMJ | calidad compuesta (ROA, margen bruto, FCO/activos, Piotroski, −devengos, −deuda, estabilidad) | +7,3 |
| BAB | baja volatilidad − alta (no es el BAB de beta) | −9,6 |

Regresión del rendimiento activo mensual neto (escalonada, elegida), errores Newey-West con 3 rezagos:

| Universo | Período | Modelo | Alfa pts/año | t | R² | Cargas significativas (t) |
|---|---|---|---|---|---|---|
| original | 2017-2026 | CAPM | +5,05 | 1,95 | 0,01 | — |
| original | 2017-2026 | FF3 + impulso | +5,97 | 2,34 | 0,33 | SMB +0,36 (2,6), HML −0,32 (−3,8) |
| original | 2017-2026 | FF5 + impulso | +6,01 | 2,31 | 0,34 | SMB +0,35 (2,6), HML −0,28 (−3,2) |
| original | 2017-2026 | 9 factores | **+6,12** | **2,39** | 0,35 | SMB +0,32 (2,2), HML −0,30 (−3,2) |
| original | 2021-2026 | 9 factores | +2,47 | 1,27 | 0,50 | HML −0,20 (−2,4), STR +0,12 (2,7) |
| limpio | 2017-2026 | CAPM | +5,16 | 1,96 | 0,09 | MKT +0,16 (2,9) |
| limpio | 2017-2026 | 9 factores | **+4,47** | **1,98** | 0,34 | HML −0,26 (−3,5) |
| limpio | 2021-2026 | 9 factores | +3,28 | 1,61 | 0,55 | HML −0,25 (−2,9), BAB +0,09 (2,7) |

Lectura:
- **Los factores clásicos explican un tercio de la varianza y nada del promedio**: el alfa con 9 factores es igual o mayor que el rendimiento activo crudo en el universo original. La exposición estable es **contra el valor** (compra empresas caras), que en 2017-2026 pagó (HML −5,4 por año en este universo).
- La carga a **tamaño** (+0,32) del universo original desaparece en el limpio (+0,07, t 0,8): era un artefacto de empresas con valor de mercado inflado que caían en el quintil «grande» (§6).
- En el universo limpio aparece una **beta de mercado de 1,16** (carga MKT +0,16, t 2,9): parte de la ventaja es estar más expuesto al mercado en años que subió.
- **El t del alfa no llega a 3 en ninguna especificación** (máximo 2,4).

### El factor que falta en esa lista: el sector

Brinson con el SIC de la ficha SEC (cartera elegida escalonada, sin costos, 2017-2026):

| Universo | Asignación entre sectores | Selección dentro del sector | Total |
|---|---|---|---|
| original | **+3,39** | +2,46 | +5,85 |
| limpio | +3,27 | +3,65 | +6,92 |

Sobrepeso medio: **tecnología +22 puntos de peso** (63 en 2018, 48 en 2019, 32 en 2021, 28 en 2022, 2-4 en 2023/2025/2026); financieras −7,6. Por año, la asignación hace 11,5 de 21,4 puntos en 2019 y 12,0 de 20,0 en 2020.

Control sin red: inclinar el SPY **fijo** +22 puntos hacia tecnología (rearmado mensual, sin costos) da **+2,18 pts/año, IR 0,73** en 2017-2026 y **+1,80 en 2021-2026**; su correlación con el activo de la red es 0,57. Con esa inclinación fija agregada a los 9 factores:

| Universo | Período | Alfa pts/año | t | carga a «tecnología fija» (t) | R² |
|---|---|---|---|---|---|
| original | 2017-2026 | +4,10 | 1,82 | +1,75 (5,9) | 0,50 |
| original | 2021-2026 | +2,09 | 1,15 | +1,03 (2,5) | 0,54 |
| limpio | 2017-2026 | +3,05 | 1,46 | +1,43 (3,5) | 0,42 |
| limpio | 2021-2026 | +2,86 | 1,57 | +0,92 (2,3) | 0,59 |

**Controlando por factores + tecnología, el alfa sigue positivo (+3 a +4 por año) pero deja de ser estadísticamente distinto de cero.** Es lo que un escéptico va a señalar primero, y tiene razón.

---

## 2. Números de gestor

Neto de costos, «SPY» sin extranjeras. Retornos de la cartera y del SPY anualizados geométricamente.

| Serie | Período | Meses | Activo pts/año | t (NW3) | Alfa CAPM (t) | Beta vs SPY | TE %/año | IR | Meses ganados | Peor caída relativa | Rotación/mes | Costo pts/año | Se aparta | SPY %/año | Cartera %/año |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| escalonada, original | 2017-2026 | 114 | **+5,52** | 2,31 | +5,05 (1,95) | 1,05 | 7,5 | **0,73** | 60 % | −10,9 % | 6,8 % | 0,33 | 38 % | 12,9 | 18,8 |
| escalonada, original | 2017-2020 | 48 | +10,74 | 2,49 | +11,46 (2,27) | 0,95 | 9,1 | 1,18 | 73 % | −10,9 % | 7,1 % | 0,34 | 54 % | 16,8 | 29,4 |
| escalonada, original | 2021-2026 | 66 | +1,73 | 0,62 | +0,65 (0,24) | 1,16 | 6,0 | 0,29 | 50 % | −7,8 % | 6,6 % | 0,32 | 28 % | 10,1 | 11,6 |
| mensual, original | 2017-2026 | 114 | +4,88 | 1,95 | +4,26 (1,65) | 1,06 | 8,7 | 0,56 | 56 % | −10,9 % | 12,7 % | 0,61 | 39 % | 12,9 | 17,9 |
| escalonada, limpio | 2017-2026 | 114 | **+6,61** | 2,58 | +5,16 (1,96) | 1,16 | 6,7 | **0,99** | 60 % | −11,8 % | 6,6 % | 0,32 | 38 % | 11,6 | 18,5 |
| escalonada, limpio | 2021-2026 | 66 | +2,54 | 0,94 | +1,51 (0,56) | 1,14 | 6,2 | 0,41 | 52 % | −5,3 % | 6,4 % | 0,31 | 27 % | 10,6 | 13,0 |
| λ5 fija escalonada, original | 2014-2026 | 150 | +4,95 | 2,51 | +4,48 (2,13) | 1,05 | 6,9 | 0,72 | 63 % | −10,9 % | 8,0 % | 0,38 | 40 % | 10,9 | 16,1 |

Por año (escalonada, original, neto; año en que se arma la cartera; el «SPY» de la columna es sobre la misma ventana desplazada, no el año calendario):

| Año | Activo (pts) | Se aparta | Rotación/mes |
|---|---|---|---|
| 2017 | +0,2 | 17 % | 5 % |
| 2018 | +2,1 | 74 % | 9 % |
| 2019 | **+21,1** | 64 % | 7 % |
| 2020 | **+19,6** | 59 % | 9 % |
| 2021 | +1,1 | 56 % | 12 % |
| 2022 | +1,7 | 42 % | 6 % |
| 2023 | +2,0 (eligió SPY; lo que da son los tramos de fines de 2022) | 6 % | 5 % |
| 2024 | +0,8 | 19 % | 5 % |
| 2025 | +0,6 | 16 % | 4 % |
| 2026 (6 meses) | +3,3 | 24 % | 7 % |

Ningún año negativo desde 2017, pero 2021-2025 suma entre +0,6 y +2 por año, que con un TE de 6 % es ruido.

### Concentración

- Peso activo: la mitad del peso activo está en **21 acciones** (mediana; rango 6-64). La mayor sobreponderación en una sola acción: mediana 8,9 puntos, **máximo 37,6 puntos**.
- Aporte acumulado 2017-2026 (suma de meses, original): **+55,6 puntos**, de los cuales **Apple +23,4, Microsoft +15,5, Tesla +8,8**, BeiGene (ONC) +3,5. **Tres acciones explican la mitad de todos los aportes positivos** (de 632 con aporte positivo). En el universo limpio: Apple +24,8, Microsoft +16,5, Tesla +11,0 de +65,8.
- **Sin las 5 acciones que más aportan: +0,36 pts/año (original) / +1,10 (limpio)**, contra +5,85 / +6,92.
- Sin 2019-2020: +1,57 pts/año, t 0,59, alfa 9 factores +0,51 (t 0,21). Sin 2019, 2020 y 2026: +1,21, t 0,44. (Limpio: +2,12 t 0,80 y +1,95 t 0,70.)

### Capacidad

Mayor tenencia de la cartera como fracción del valor de mercado de la empresa: con US$ 1.000 millones, mediana 0,02 % (peor mes 0,14 %); con US$ 10.000 millones, 0,23 % (peor 1,4 %); con US$ 100.000 millones, 2,3 % (peor 14 %). En las grandes no hay problema de capacidad hasta decenas de miles de millones. **No tengo volumen operado** para medir costo de impacto (pendiente); el 0,4 % por rotación es un supuesto, no una medición.

---

## 3. ¿Cuántas pruebas? Sharpe deflactado y pruebas múltiples

El registro tiene numeración hasta #294 (253 encabezados distintos). Instrucción de partida: N ≈ 291. No todas son intentos de ganarle al SPY con esta misma serie (muchas son señales de otros tipos), así que muestro la sensibilidad a N.

**Sharpe deflactado** ([Bailey y López de Prado, JPM 2014](https://papers.ssrn.com/abstract=2460551)): probabilidad de que el IR verdadero supere al mejor IR que se esperaría por azar al elegir entre N pruebas, corrigiendo por asimetría y colas. Necesita la dispersión del IR entre pruebas; la estimé con las 10 redes entrenadas sobre el mismo universo (#286 λ5/λ15, #287 A/B/C, #288 D/E/F, #289 G, #290 Z), llevadas igual, y con una alternativa fija (desvío 0,5 anual).

Serie: escalonada, neta, 2017-2026, T = 114. Original: IR mensual 0,211 (anual 0,73), asimetría −0,17, curtosis 5,7. Limpio: 0,286 (0,99), +0,02, 5,6. PSR contra 0 sin corregir por pruebas: 0,984 / 0,998.

| N pruebas | Dispersión | IR del azar (anual) orig. | DSR orig. | IR del azar limpio | DSR limpio |
|---|---|---|---|---|---|
| 10 | 10 variantes | 0,43 | 0,81 | 0,84 | 0,68 |
| 50 | 10 variantes | 0,62 | 0,63 | 1,21 | 0,26 |
| 100 | 10 variantes | 0,69 | 0,55 | 1,35 | 0,15 |
| 291 | 10 variantes | 0,79 | **0,43** | 1,53 | **0,06** |
| 291 | 0,5 anual | 1,44 | **0,02** | 1,44 | **0,09** |

**Harvey, Liu y Zhu** ([RFS 2016](https://econpapers.repec.org/RePEc:oup:rfinst:v:29:y:2016:i:1:p:5-68.)): piden t > 3,0 para un factor nuevo. Con Bonferroni (el ajuste más duro, válido para «la mejor de N»):

| N | t exigido (5 %, dos colas) | t observado orig. / limpio (simple) | Sharpe recortado orig. / limpio |
|---|---|---|---|
| 10 | 2,81 | 2,26 / 3,06 | 0,38 / 0,74 |
| 50 | 3,29 | 2,26 / 3,06 | 0 / 0,51 |
| 291 | 3,76 | 2,26 / 3,06 | 0 / 0,15 |

Qué sale: **ningún cálculo razonable lleva el DSR por encima de 0,95**. Sólo si se cuentan ~10 pruebas y en el universo limpio pasaría Bonferroni. Con N = 291 la ventaja es compatible con haber elegido la mejor de muchas. Atenuante (no corrige el número): la lista no son 291 variantes de la misma cartera; las pruebas anteriores a #274 eran señales distintas, y las redes de #287-#290 están muy correlacionadas entre sí (por eso su dispersión es chica). Agravante: los datos 2014-2020 se miraron al diseñar la red (#262-#283), y el criterio 2017-2026 se fijó después de ver el ensayo plantado.

---

## 4. Qué usa la red por dentro (gradientes integrados, #291) en lenguaje de finanzas

[Gradientes integrados](https://proceedings.mlr.press/v70/sundararajan17a.html) reparten exactamente la ganancia de cada mes entre las entradas (suma de aportes +6,43 vs. ganancia +6,65: 97 %). Referencia: «todas las empresas del mes iguales».

Total de aportes: 2014-2016 +4,6; 2017-2020 +11,7; 2021-2026 +2,9; 2017-2026 +6,4 pts/año.

Entradas que más aportan 2017-2026 (pts/año sobre la ganancia de 3 meses):

| Entrada | 2017-2020 | 2021-2026 | 2017-2026 |
|---|---|---|---|
| peso en el índice (log) | +2,09 | +0,40 | **+1,07** |
| **ingresos diferidos / ventas: ¿falta el dato?** | +1,68 | +0,33 | **+0,87** |
| estilo calidad × estado del mercado | +0,72 | +0,77 | +0,75 |
| **I+D / ventas: ¿falta?** | +0,97 | +0,39 | +0,62 |
| **cobertura de intereses: ¿falta?** | +1,29 | +0,12 | +0,59 |
| **Altman Z: ¿falta?** | +0,91 | +0,27 | +0,53 |
| **margen bruto: ¿falta?** | +0,79 | +0,27 | +0,48 |
| estilo baja vol. × estado | +0,70 | +0,24 | +0,42 |
| Ohlson O: ¿falta? | +0,46 | +0,14 | +0,27 |
| libro/precio | +0,44 | +0,08 | +0,23 |

Corrección a #291: el registro agrupó cada rasgo con su marca de faltante y por eso decía «ingresos diferidos/ventas +0,90, I+D/ventas +0,76». Separados, **casi todo el aporte es la marca de que la empresa NO informa ese dato**, no su valor. El valor de I+D/ventas aporta +0,14, el de ingresos diferidos ~0.

Qué significa en finanzas: que una empresa informe o no ingresos diferidos, I+D, margen bruto o gasto en intereses es una **huella del modelo de negocio**. Porcentaje de empresas SIN el dato (2017-2026):

| Sector | sin ingr. diferidos | sin I+D | sin cobertura int. | sin Altman | sin margen bruto |
|---|---|---|---|---|---|
| tecnología | 14 % | 18 % | 27 % | 29 % | 28 % |
| financieras | 71 % | 99 % | 73 % | 88 % | 94 % |
| servicios públicos | 44 % | 95 % | 36 % | 71 % | 97 % |
| energía | 62 % | 71 % | 53 % | 68 % | 100 % |
| comercio y consumo | 48 % | 93 % | 40 % | 49 % | 46 % |

La cartera pone en promedio +22 puntos de peso en las que informan I+D, +19 en las que informan ingresos diferidos, +26 en las que tienen Altman Z (= no financieras). **El «balance» que encontró #291 es, sobre todo, un detector de sector/modelo de negocio: software y tecnología con ingresos recurrentes, sin deuda que pague intereses, fuera de bancos y servicios públicos.** Junto con «peso en el índice» (+1,07), eso es sobreponderar las gigantes tecnológicas.

Después de 2020 lo que más pesa es calidad × estado del mercado (+0,77), los faltantes (más chicos) y la distancia al máximo de 12 meses (+0,29): en 2025-2026 compra perdedoras recientes de calidad (impulso del peso activo −0,2 a −0,28; ver `factores.txt`).

Ninguna entrada sola pasa +1,07 de +6,43; 64 de 137 entradas aportan positivo y 6 hacen la mitad de lo positivo.

### Por qué borrar columnas no la rompe (#287-#290)

La información está repetida entre columnas:
- R² de cada rasgo explicado linealmente por los otros 57: ROA 0,94, FCO/activos 0,90, margen operativo 0,82, libro/precio 0,79, deuda/activos 0,68, impulso 2-6 m 0,62, cobertura 0,53, Altman 0,50, tamaño 0,50.
- Correlación de rangos media: cobertura–ROA 0,75, ROA–FCO/activos 0,77, I+D–margen bruto 0,67, ingresos diferidos–obligaciones pendientes 0,56.
- Y la huella de sector está en *todas* las marcas de faltante a la vez: borrar una deja las otras.
- Correlación de la inclinación g (por mes, 2017-2026) entre #286 y la red reentrenada sin cada grupo: sin directivos 0,97, sin crecimiento 0,95, sin valor 0,92, sin tamaño/peso 0,92, sin precios 0,81, sin valor ni crecimiento 0,75; **sólo precios 0,08, sin datos de empresa 0,03**. La red rearma la misma apuesta con lo que le queda; sólo cuando se le saca todo el balance deja de poder (y pierde: #289 −0,28, #290 −0,33).

---

## 5. Contra la literatura

| Trabajo | Qué dice | Cómo se compara #286 |
|---|---|---|
| [Gu, Kelly y Xiu, RFS 2020](https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:5:p:2223-2273.) ([NBER](https://nber.org/papers/w25398)) | Redes y árboles ganan por interacciones no lineales; las señales dominantes son variantes de impulso, liquidez y volatilidad | Acá dominan las huellas de balance/sector y el peso en el índice, no el impulso (precios pasados: +0,64 de +6,43). Coincide en que la ganancia viene de combinar señales, no de una sola |
| [Avramov, Cheng y Metzker, Mgmt. Sci. 2023](https://econpapers.repec.org/RePEc:inm:ormnsc:v:69:y:2023:i:5:p:2587-2619) | La ganancia del ML sale sobre todo de microcaps, empresas en problemas y difíciles de operar; con restricciones realistas cae mucho | #286 opera sólo las ~500 más grandes, rotación 7 % por mes y costos incluidos: escapa a esa crítica. Pero la ganancia que queda es chica fuera de 2019-2020, en línea con ellos |
| [Asness, Frazzini y Pedersen, «Quality Minus Junk», RAS 2019](https://link.springer.com/10.1007/s11142-018-9470-2) | Calidad (rentable, segura, que crece) rinde ajustado por riesgo; su precio varía en el tiempo | La red carga calidad × estado (+0,75 en IG) y la exposición activa a ROA, margen bruto y cobertura es positiva casi todos los años; pero la regresión contra QMJ da carga −0,08 (t −0,9): no es QMJ |
| [Novy-Marx, JFE 2013](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:1:p:1-28) | La rentabilidad bruta predice como el valor y va en contra de él (rentables y caras) | Consistente con la carga anti-valor (HML −0,30) y con sobreponderar margen bruto alto |
| [Chan, Lakonishok y Sougiannis, JF 2001](https://econpapers.repec.org/RePEc:bla:jfinan:v:56:y:2001:i:6:p:2431-2456) | Las empresas con I+D rinden en promedio como las sin I+D; el exceso aparece en I+D alto respecto del valor y tras malos retornos | Acá lo que suma es *informar* I+D (sector), no la intensidad; la inclinación fija «informa I+D» dio +0,59 (t 0,7) |
| [Fama y French, JFE 2015](https://econpapers.repec.org/RePEc:eee:jfinec:v:116:y:2015:i:1:p:1-22) | Cinco factores; HML se vuelve redundante con rentabilidad e inversión | Con mis proxies, RMW y CMA no cargan; HML sí. Pendiente con los factores oficiales |
| [Chen y Zimmermann, CFR 2022](https://papers.ssrn.com/abstract=3604626) | Base abierta de ~200 predictores replicados | Sirve para el paso pendiente: regresar contra los ~200 long-short publicados en vez de 9 proxies |
| [Brandt, Santa-Clara y Valkanov, RFS 2009](https://econpapers.repec.org/RePEc:oup:rfinst:v:22:y:2009:i:9:p:3411-3447) | Pesos = índice + función de rasgos, optimizando utilidad | Es la arquitectura de #286 con una red como función |

Coherente con lo que encontró el agente después de #284 (Chen-Welch: mediana de 7 pb/mes para anomalías en no chicas después de 2005): una ventaja **grande** y **estable** sobre el S&P en las grandes sería excepcional. Lo de 2021-2026 (+1,7 a +2,5 pts/año, t < 1) es del tamaño que la literatura hace esperar; lo de 2019-2020 no.

---

## 6. Riesgos, errores de datos y qué falta para creerle

### Errores de datos encontrados hoy (importantes)

1. **El «SPY» no es el S&P 500.** Es el top 500 por valor de mercado, y el valor sale de acciones informadas × precio. `explica_limpio.py` compara con la composición histórica del S&P 500 (`datos/sp500/componentes.csv`) y encuentra empresas con valor absurdo dentro del índice de referencia:
   - Chesapeake Utilities (CPK): valor máximo US$ 3,2 billones, **5,3 % del «SPY» en enero de 2026** (real: ~US$ 3.000 millones).
   - Ameri Metro (cáscara sin negocio): US$ 2,4 billones, hasta 9,2 % en un mes de 2020.
   - Ensign Group (ENSG) US$ 642.000 millones, MYCB, Notis Global, Sunergy, WTBA, AGNT, una acción preferida (CTA-PB).
   - **BeiGene (ONC) sigue inflada ~10×** (US$ 130.000-510.000 millones) porque presenta 10-K, no 20-F, y la regla de #286 no la saca. La red la tuvo al 15 % en 2020 y le sacó +6,0 puntos ese año.
   Peso de estas sospechosas en el «SPY»: 3-4 % hasta 2019, 6 % en 2020, **8,5-10 % en 2025-2026**.
2. Corrección: universo sin ellas (renormalizando SPY y cartera; para la cartera eso es exactamente el softmax sobre las que quedan). **El resultado no empeora: mejora** (+6,6 vs +5,5, IR 0,99 vs 0,73) porque Ameri Metro le restaba −10,5 puntos a la red. Pero cambia el perfil: aparece beta 1,16 y desaparece la carga a tamaño. Mi regla es aproximada (ticker actual de la SEC vs. lista histórica; las que cambiaron de ticker pueden quedar mal).
3. **Precios = mediana mensual** de los precios diarios de los avisos de fallas de entrega (FTD) de la SEC (auditoría de #284). No son precios de cierre ajustados con dividendos: los retornos excluyen dividendos (igual para cartera y SPY, pero la red subpondera pagadoras como financieras y servicios públicos, así que **el activo real puede ser algo menor**) y el promedio mensual suaviza y autocorrelaciona los retornos (por eso uso Newey-West).

### Lo que un escéptico va a decir, y si tiene razón

| Objeción | ¿Se sostiene? | Número |
|---|---|---|
| «Es beta / es factor» | Parcial | Factores clásicos: R² 0,35 y no comen el alfa. Beta 1,05 (orig.) / 1,16 (limpio) |
| «Es tecnología» | **Sí, en buena parte** | 58 % asignación sectorial; con tecnología fija, alfa +3 a +4 con t 1,5-1,8 |
| «Son tres acciones en dos años» | **Sí** | AAPL+MSFT+TSLA ≈ 48 de 56 puntos; sin 2019-20: t 0,6 |
| «Minaste 291 pruebas» | **Sí** | DSR 0,02-0,43 con N = 291 |
| «Hay fuga del futuro» | No encontrada | Auditoría #284: placebo −0,02; entrenamiento con meses ≤ a·12−6; elección anual con meses ya conocidos |
| «No es implementable» | No | Grandes, 7 % rotación/mes, costo ya descontado, capacidad holgada hasta ~US$ 10.000 millones |
| «Benchmark mal medido» | **Sí, pero no a favor** | 8-10 % del «SPY» en empresas mal medidas; sacarlas sube el resultado |

### Sesgo de supervivencia y fechas de balances

- Universo armado cada mes con lo que había ese mes (top 500 por valor con informes presentados ≤ mes); las que mueren después quedan en la muestra con −30 % si no hay precio (198 casos en los retornos de 1 mes). No hay sesgo de supervivencia grueso, pero la lista histórica oficial no se usó para armar el universo.
- Balances: se usa el **primer** 10-K presentado y su fecha de presentación real (EDGAR), con hasta 18 meses de antigüedad: no hay fuga de fechas (auditoría #284). Pequeña fuga posible: un campo faltante en el 10-K original puede venir de uno posterior. **Relevante acá**, porque la red usa justamente las marcas de faltante: si un campo se rellenó desde un 10-K posterior, la marca de «faltante» podría saber algo del futuro. Pendiente medir cuántas filas cambia.

### Qué falta para creerle (en orden)

1. **Tiempo en vivo.** Rt opera la cartera #286 desde el 9-12-2026: hoy hay **cero meses** fuera de muestra real. Con IR verdadero 0,5 y TE 6-7 %, hacen falta ~16 años para t = 2; con IR 1, ~4 años. En 1-2 años sólo se puede descartar el desastre, no confirmar.
2. **Factores oficiales** (Ken French FF5 + momentum, y AQR QMJ/BAB) y los ~200 de Chen-Zimmermann: requiere bajar archivos (no lo hice sin permiso).
3. **Benchmark real**: retornos totales del SPY (o CRSP) en vez del top 500 reconstruido; arreglar BeiGene, CPK, cáscaras; precios de cierre con dividendos.
4. **Versión neutral por sector** de la red (o tope de sobrepeso sectorial) y tope por acción (±5 puntos, ya sugerido en la auditoría): si conserva ganancia, hay selección; si no, es una apuesta sectorial con buen timing.
5. Medir la posible fuga de los faltantes rellenados desde 10-K posteriores.
6. Volumen operado para costo de impacto.

### Pendientes concretos
- Factores Ken French / AQR / Chen-Zimmermann (descarga pendiente de permiso).
- Precios con dividendos y benchmark SPY real.
- Corrección de BeiGene y empresas con valor inflado en el universo (y reentrenar).
- Red neutral por sector y con tope por acción.
- Rt en vivo: primer dato mensual en enero de 2027.
