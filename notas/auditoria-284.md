# Auditoría de #284 (9-12-2026, agente, sólo CPU, sin reentrenar)
Scripts: C:/Users/Fabri/AppData/Local/Temp/claude/b399ac7ee8fa1aeb/9fb9cab6-e734-4ace-84cd-2ee8a00133b0/scratchpad/a1.py … a6.py. Reproduje eval284: +7,63 p 0,0006 (2017-26), +3,51 p 0,023 (2021-26), igual al registro.

## Veredicto: DUDOSO. No encontré fuga del futuro, pero la ganancia es casi entera de 4 acciones en 2019-2020 y de una apuesta de un solo modelo en 2026.

## 1. Rasgos del mes m (sin fuga)
- Precio del mes = mediana de los precios diarios de fails-to-deliver de ese mes. Rasgos usan p[s]; la etiqueta va de p[s+1] a p[s+4] (un mes salteado). No se pisan.
- Balances: valor del PRIMER 10-K (construir.py, `anuales`), fecha = primera presentación; mes270 toma el último presentado ≤ s y ≤ 18 meses. Rasgos de historia (crec_ventas_3, tendencia_roa, estab_margen, dilucion_3) miran sólo t−4..t. Columnas con futuro (estado_final, sobrevive_10, duplica_6) están excluidas.
- Percentiles: dentro de cada mes, no con todo el panel. Tasa a 10 años: sin huecos 2010-2026 (el bfill sólo toca 2009). Estado, top10, e=log(w·n): del mismo mes.
- Fugas menores sin efecto práctico: (a) la detección de splits usa acciones reportadas hasta 9 meses después (equivale a saber del split, que es público); (b) la fila existe sólo si al mes siguiente precio ≥ 5 y valor ≥ 1e8 (irrelevante en las 500 grandes); (c) un campo faltante en el 10-K original puede venir de un 10-K posterior con la fecha del primero.
- Ningún rasgo es casi la etiqueta: IC medio por mes de los 58 rasgos con EX entre −0,034 y +0,045. IC de la inclinación g con EX: ~0,06 en 2014-20, ~0,015 en 2021-26 (una fuga daría IC alto y parejo).

## 2. Etiqueta y purga (bien)
- Entrena con meses ≤ a·12−6: la etiqueta más tardía termina en la mediana de dic. de a−1 (con el respaldo t+4, ene.). El test empieza con rasgos de enero y compra en febrero. Alcanza.
- Elección anual: meses ≤ a·12−4, etiqueta hasta ene./feb. de a; la primera compra del año es en feb. No se pisa (justo).
- Entre aprendizaje y validación la purga de 3 meses es menor que los 4 de la etiqueta; sólo afecta la parada temprana, no el test.
- 2026: rasgos ene-jun 2026, etiqueta 3 meses completa salvo jun-2026 (2 meses, `justo`=0). Muertas no se pueden marcar después de ~2025 (hace falta t+14), pero en las 500 sólo quedan afuera 0-7 por mes: no explica nada.

## 3. Universo y pesos W (sin futuro; con errores de datos)
- Top 500 por valor del mes s con acciones presentadas ≤ s. Excluidas por falta de etiqueta: 6-24 por año (no es sesgo de sobrevivientes relevante).
- ERROR de datos en el «SPY»: ADR con acciones ordinarias × precio del ADR → valor inflado ~10×. Toyota ADR 3,3-4,5 % de peso, Alibaba ADR 3,4-4,4 % (cae a 0,36 % en may-2026), BeiGene ADR 0,6-0,8 % (real ~0,05 %). No es el SPY real. La red gana +1,5 pts en 2026 subponderando Toyota y Alibaba, y +6,2 pts en 2020 con BeiGene al 15 %.

## 4. A quién sobrepondera (concentración extrema)
- 2019 (+22,0): Apple 3,9 % → 28,9 % (aporta +11,6) y Microsoft 4,1 % → 21,2 % (+5,7) = 17,3 de 22,2.
- 2020 (+21,8): Tesla 1,0 % → 8,0 % (+11,1, Tesla subió 51 % por trimestre) y BeiGene 0,8 % → 15 % (+6,2).
- 2026 (+19,1, 6 meses): compra software que venía de caer 20-37 % (Snowflake, CrowdStrike, Palo Alto, ServiceNow, Salesforce, Marvell, UnitedHealth, 1-5 % cada una) y rebota 40-100 % en 3 meses. Las 10 mejores dan 17,8 de 19,4. Se aparta 38-41 % (0,11-0,14 en 2025).
- Sin los aportes de Apple, Microsoft, Tesla y BeiGene: 2017-2026 baja de +8,8 a +1,9 pts/año, y casi todo es 2026 (+18,9).
- Rasgo absurdo: ninguno. El patrón es apuesta a gigantes (perilla top10, g hasta ±3 = ×20 de peso) y a perdedores recientes de calidad.

## 5. Placebo
- EX barajado entre acciones dentro del mes con g fijo: media −0,02, desvío 1,29, máx. 95 % +2,09 contra +8,77 real. g no gana por azar, pero este placebo no ve fugas que estén en g.
- No hay rasgo casi-etiqueta (punto 1). Sin reentrenar no puedo hacer el placebo completo (entrenar con EX barajado).

## 6. ¿De dónde sale? Pocos meses y pocas acciones
| Recorte | pts/año | p (bloques 6) |
|---|---|---|
| 2017-2026 (114 meses) | +7,63 | 0,0006 |
| sin 2026 | +6,99 | 0,001 |
| sin 2019-2020 | +3,83 | 0,03 |
| sin 2019, 2020, 2026 | +2,74 | 0,087 |
| 2021-2025 (60 meses) | +1,95 | 0,19 |
- 2026 depende de un solo modelo: λ5 da +19,06 y λ15 +0,32. Muy frágil.
- Elección λ5 todos los años menos 2023 (SPY); λ5 fija tiene 2015 −7,0 y 2016 +14,2: mucha varianza por año.

## 7. Evaluación
- Sin mezcla: eval lee sólo f284_real_* (13 años, sin duplicados entre carpetas); datos277 y datos282 son idénticos en x, w, ex_real, ii, meses y estado; filas alineadas con spy274_real.
- ×400 es correcto (retorno de 3 meses medido cada mes ×4 ×100). Costo: rotación contra el mes anterior; medida contra 3 meses atrás (lo correcto con etiqueta de 3 meses) baja apenas 0,1-0,2 pts. Sin costo +7,94: no es el problema.
- Sesgo de selección: 2017-2020 (+13,3, más de la mitad del total) se miró en #262-#283 al diseñar la red.

## Qué hacer
Confirmar sólo con lista sellada hacia adelante; poner un tope de peso por acción (p. ej. ±5 puntos) y volver a medir; arreglar el valor de los ADR (acciones por ADS) o sacar las extranjeras del «SPY».
