# Registro de pruebas

## Entorno y procedimiento

Indiquen versión del modelo y n8n, fecha, comando, copia de datos y cómo repetir. No registren claves.

## Casos y resultados

| Caso o identificador | Entrada o condición | Comportamiento esperado antes de ejecutar | Resultado observado | Fuentes y evidencia | Conclusión y acción |
|---|---|---|---|---|---|
| CP_01 | Se cuenta con al menos un archivo .txt dentro del directorio inbox, cuyo contenido incluye una consulta válida | El sistema debe leer el archivo, utilizar su nombre como identificador y generar el objeto JSON correspondiente. La consulta debe enviarse a n8n y obtener una respuesta que cumpla con el contrato establecido. Finalmente, el resultado debe guardarse correctamente en states.json, junto con los campos y estados correspondientes | Se observa el correcto procesamiento del archivo .txt ademas de la creacion del del objeto json con la metadata esperada | ... | El sistema cumple con el comportamiento esperado para el escenario positivo, en el que se proporciona una consulta válida y se completa correctamente su procesamiento y persistencia |
| CP_02 | Se cuenta con al menos un archivo .txt dentro del directorio inbox, cuyo contenido está vacio | El sistema debe leer el archivo y enviar la consulta a n8n. Se espera que la respuesta identifique que el contenido de la consulta está vacío e indique el motivo correspondiente | Se observa que el sistema procesa y envía la consulta a n8n. La respuesta recibida contiene el motivo por el cual no es posible responder la consult | ... | El sistema cumple con el comportamiento esperado, registrando en el archivo de persistencia el motivo por el cual la consulta no puede ser respondida |
| CP_03 |Se cuenta con al menos un archivo .txt dentro del directorio inbox, cuyo contenido presenta solo caracteres especiales | El sistema debe leer el archivo y enviar la consulta a n8n. Se espera que la respuesta identifique que el contenido no constituye una consulta válida y contenga el motivo correspondiente | Se observa que el sistema procesa y envía la consulta a n8n. La respuesta recibida contiene el motivo por el cual no es posible responder la consulta | ... | El sistema cumple con el comportamiento esperado, registrando en el archivo de persistencia el motivo por el cual la consulta no puede ser respondida |
| CP_04 | Se cuenta con un objeto state.json que contiene el registro de al menos una consulta procesada cuyo estado es "resolved" | El sistema debe leer el archivo state.json e ignorar las consultas cuyo estado sea "resolved", evitando enviarla nuevamente a n8n | Se observa que el sistema identifica las consultas con estado resolved y las omite durante el procesamiento | ... | El sistema cumple con el comportamiento esperado, evitando reprocesar consultas previamente resueltas y procesando únicamente aquellas que se encuentran pendientes de resolución o tienen estado error |
| CP_05 | Se cuenta con un objeto state.json que contiene el registro de al menos una consulta procesada cuyo estado es "needs_review" | El sistema debe leer el archivo state.json e ignorar las consultas cuyo estado sea "needs_review", evitando enviarla nuevamente a n8n | Se observa que el sistema identifica las consultas con estado "needs_review" y las omite durante el procesamiento | ... | El sistema cumple con el comportamiento esperado, evitando reprocesar consultas que fueron calificadas como "needs_review" |
| CP_06 | Se cuenta con un objeto state.json que contiene el registro de al menos una consulta procesada cuyo estado es "error" | ... | ... | ... | ... |
| CP_07 | Luego de realisar el procesamiento de las consultas pendientes dentro del directorio data se generara un archivo state.json el cual contiene el resultado del procesamiento | Previo al primer procesamiento de consultas dentro del directorio data no debe encontrarse el archivo state.json ya que el mismo sera creado luego de correr el programa por primera vez | Luego de correr el primer procesamiento de consultas se crea el archivo state.json dentro del directorio data | ... | El programa responde de forma esperada, creando el archivo state.json dentro del directorio data luego de finalizar el procesamiento de al menos una cosulta |
| CP_08 |  |  |  |  |  |
| CP_09 |  |  |  |  |  |
| CP_10 |  |  |  |  |  |
| CP_11 |  |  |  |  |  |
| CP_12 |  |  |  |  |  |
| CP_13 |  |  |  |  |  |

## Comparación de una mejora

Describan el cambio, por qué lo propusieron y los resultados antes/después con el conjunto público completo. Conserven regresiones y casos fallidos.

## Limitaciones

Distingan problemas técnicos, respuestas no fundamentadas y decisiones de derivación incorrectas.
