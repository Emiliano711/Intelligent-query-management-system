# Registro de pruebas

## Entorno y procedimiento

Indiquen versión del modelo y n8n, fecha, comando, copia de datos y cómo repetir. No registren claves.

## Casos y resultados

| Caso o identificador | Entrada o condición | Comportamiento esperado antes de ejecutar | Resultado observado | Fuentes y evidencia | Conclusión y acción |
|---|---|---|---|---|---|
| CP_01 | Se cuenta con al menos un archivo .txt dentro del directorio inbox, cuyo contenido incluye una consulta válida | El sistema debe leer el archivo, utilizar su nombre como identificador y generar el objeto JSON correspondiente. La consulta debe enviarse a n8n y obtener una respuesta que cumpla con el contrato establecido. Finalmente, el resultado debe guardarse correctamente en states.json, junto con los campos y estados correspondientes | Se observa el correcto procesamiento del archivo .txt ademas de la creacion del del objeto json con la metadata esperada | ... | El sistema cumple con el comportamiento esperado para el escenario positivo, en el que se proporciona una consulta válida y se completa correctamente su procesamiento y persistencia |
| CP_02 | Se cuenta con al menos un archivo .txt dentro del directorio inbox, cuyo contenido está vacio | El sistema debe leer el archivo y enviar la consulta a n8n. Se espera que la respuesta identifique que el contenido de la consulta está vacío e indique el motivo correspondiente | Se observa que el sistema procesa y envía la consulta a n8n. La respuesta recibida contiene el motivo por el cual no es posible responder la consult | ... | El sistema cumple con el comportamiento esperado, registrando en el archivo de persistencia el motivo por el cual la consulta no puede ser respondida |
| CP_03 |Se cuenta con al menos un archivo .txt dentro del directorio inbox, cuyo contenido no presenta solo caracteres especiales | El sistema debe leer el archivo y enviar la consulta a n8n. Se espera que la respuesta identifique que el contenido no constituye una consulta válida y contenga el motivo correspondiente | Se observa que el sistema procesa y envía la consulta a n8n. La respuesta recibida contiene el motivo por el cual no es posible responder la consulta | ... | El sistema cumple con el comportamiento esperado, registrando en el archivo de persistencia el motivo por el cual la consulta no puede ser respondida |
## Comparación de una mejora

Describan el cambio, por qué lo propusieron y los resultados antes/después con el conjunto público completo. Conserven regresiones y casos fallidos.

## Limitaciones

Distingan problemas técnicos, respuestas no fundamentadas y decisiones de derivación incorrectas.
