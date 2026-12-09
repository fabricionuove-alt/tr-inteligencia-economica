# Después de #284: ¿qué ventaja sobre el SPY es contundente? (09-12-2026, web + CPU, sin entrenar)

## Lo que dice la literatura
- **No hay nada contundente publicado para las grandes después de 2020.** Chen y Welch ([arXiv 2607.06502](https://arxiv.org/abs/2607.06502)) toman ~200 anomalías publicadas. En las que no son chicas, después de 2005, la mediana da 7 pb/mes, y cualquier costo la borra. Coincide con #214 (French, grandes: ninguna pasa).
- **Lo que parece enorme suele ser la reacción del mismo día.** Ejemplo: FinBERT sobre llamadas de resultados del S&P 500 ([arXiv 2604.13260](https://arxiv.org/html/2604.13260v1)), +2 %/mes con t 6,5.
  - Mide desde el cierre de ANTES de la llamada, así que no se puede operar.
  - En 2020-2021 da −0,5 %/mes.
  - Lopez-Lira y Tang ([arXiv 2304.07619](https://arxiv.org/abs/2304.07619)) le ven a las noticias más fuerza en las chicas; lo demás es el salto inmediato.
- **Por qué siempre queda en el borde.** Pasa lo mismo con el ensayo plantado de 6 % (p 0,06-0,12):
  - Contra el SPY ponderado por tamaño, la plata la deciden 10-20 gigantes (#266).
  - Con 6 años de meses, para p < 0,05 hace falta una ventaja de ~0,8 por unidad de riesgo.
  - Lo único que llega a eso son señales con MUCHAS apuestas independientes por año (eventos), juzgadas evento por evento.

## Medido hoy (CPU, nunca probado: estacionalidad de Heston y Sadka; script en el scratchpad, estacion.py)
- Señal: retorno promedio de la acción en el mismo mes del calendario en los años anteriores (hasta 20). Dentro del SPY de #274, con un mes de tenencia y sin costo.
- **Ponderada por tamaño, inclinación 0-2×:**
  - 2014-2020: +2,29 pts/año, p 0,008.
  - 2021-2026: −0,77, p 0,68 (2024: −5,2). Se da vuelta como todo.
- **Las 500 en partes iguales, quintil de arriba menos el de abajo:**
  - 2021-2025: +5,06, p 0,016.
  - Restando los otros meses (Keloharju y otros): +7,91, p 0,001.
- Lectura: la señal existe en las grandes después de 2020, pero no en las gigantes, y el SPY es casi todo gigantes. La rotación es alta (se aparta 22 % cada mes): el costo comería unos 1-2 pts/año.

## Ranking de 3

**1. Calendario de resultados (prima del anuncio).** Las acciones rinden más en el mes en que anuncian ganancias.
- Respaldo:
  - Frazzini y Lamont ([NBER w13090](https://www.nber.org/papers/w13090)), fuerte en las grandes.
  - Savor y Wilson (JF 2016).
  - S&P 500 2010-2021: 15 pb por anuncio, muy significativo ([AEA 2024](https://www.aeaweb.org/conference/2024/program/paper/5GGEki7i)).
- Es pago por riesgo, no un error de precio: por eso se gasta menos con el tiempo.
- No encontré medición pública 2022-2026 en grandes.
- Datos gratis: fecha de los 8-K ítem 2.02 en EDGAR (ya hay crawler). El mes esperado es el mismo que hace un año, conocido de antemano. Precios: los de precios273.
- Unos 2.000 eventos por año, así que tiene potencia de prueba.
- Costo: 2-3 h de CPU (índices de EDGAR + cruce). Chance de algo contundente: media.

**2. Estacionalidad del mismo mes, como rasgo 59 de la red-SPY, o en serio contra un índice parejo.**
- Datos: ya los tenemos. Costo: minutos (ya medido arriba).
- Contra el SPY ponderado no alcanza después de 2020. Contra el S&P 500 en partes iguales (RSP) sí aparece: +5 a +8, p 0,016-0,001.
- Antes de usarlo hace falta descontar costos y sellarlo hacia adelante: 2021-2026 se vio hoy con 2 variantes y 3 medidas.

**3. Ventas en corto diarias de FINRA (Reg SHO, gratis desde 2009) e interés en corto quincenal.**
- Respaldo: en 2010-2015, con el dato ya público, el flujo de cortos seguía prediciendo caídas ([Lehigh](https://www.lehigh.edu/~xuy219/research/Short_Final_Version.pdf)). Diether, Lee y Werner: −0,7 a −0,9 %/mes por cada +10 % de corto.
- Pero el efecto se concentra en chicas o en las de poca tenencia institucional. Para grandes después de 2020 no hay evidencia.
- Costo: bajar ~4.000 archivos diarios (~1 GB, el de interés en corto dio 503 en noviembre) y 1 día de CPU. Chance: baja-media.

## Descartados
- **Opciones (skew, diferencia de volatilidad implícita):** no hay datos gratis. Además Muravyev, Pearson y Pollet ([JFE 2025](https://ideas.repec.org/a/eee/jfinec/v172y2025ics0304405x25001618.html)) muestran que 2/3 del efecto viene de acciones caras de pedir prestadas, que no son las grandes.
- **Entradas y salidas del S&P:** ya probadas en #57-58 y #263-264. El efecto desapareció (Greenwood y Sammon 2022).
- **Deriva después del anuncio (PEAD):** #229 dio no. Martineau 2022; en el S&P 500 2022-2024 es «limitada y frágil».
- **Noticias o llamadas leídas por un modelo:** lo que se ve es la reacción del día (ver arriba). Ya se probaron #88 y #220-222.
- **Flujos de fondos (FIT con 13F):** el dato llega con 45 días de atraso, y no encontré evidencia en grandes después de 2020.
- **Revisiones de analistas:** I/B/E/S es pago.
- **Directivos:** ya están en los rasgos. **Texto de 10-K:** #112-#172.

## Conclusión honesta
- Ninguna fuente pública demuestra una ventaja grande sobre el SPY ponderado después de 2020.
- La pregunta de fondo puede estar mal puesta. Contra las 500 en partes iguales, la estacionalidad de hoy y el estilo de #274 se ven; contra el SPY los tapan las 10 gigantes.
- Decide Fabri: (a) buscar señales de eventos con mucha potencia (n.º 1), o (b) cambiar la vara a un índice parejo.
