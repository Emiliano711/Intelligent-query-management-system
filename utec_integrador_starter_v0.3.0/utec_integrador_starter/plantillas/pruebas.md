# Registro de pruebas

## Entorno y procedimiento

Las pruebas se realizaron utilizando el siguiente entorno:

| Componente | Versión/Configuración |
|---|---|
| Sistema operativo | Windows 11 |
| Python | 3.12.6 |
| n8n | 2.46.5 |
| Gemini | Gemini 3 flash preview |
| Doker | 29.2.0 |
| Fecha de ejecución | 14/12/2026 |

## Casos y resultados

| Caso o identificador | Entrada o condición | Comportamiento esperado antes de ejecutar | Resultado observado | Fuentes y evidencia | Conclusión y acción |
|---|---|---|---|---|---|
| CP_01 | Se cuenta con al menos un archivo .txt dentro del directorio inbox, cuyo contenido incluye una consulta válida | El sistema debe leer el archivo, utilizar su nombre como identificador y generar el objeto JSON correspondiente. La consulta debe enviarse a n8n y obtener una respuesta que cumpla con el contrato establecido. Finalmente, el resultado debe guardarse correctamente en states.json, junto con los campos y estados correspondientes | Se observa el correcto procesamiento del archivo .txt ademas de la creacion del del objeto json con la metadata esperada | ![Resultado de CP_01 contenido inbox](evidencia/CP_01_contenido_inbox.png)![Resultado de CP_01 contenido en state](evidencia/CP_01_contenido_state.png) | El sistema cumple con el comportamiento esperado para el escenario positivo, en el que se proporciona una consulta válida y se completa correctamente su procesamiento y persistencia |
| CP_02 | Se cuenta con al menos un archivo .txt dentro del directorio inbox, cuyo contenido está vacio | El sistema debe leer el archivo y enviar la consulta a n8n. Se espera que la respuesta identifique que el contenido de la consulta está vacío e indique el motivo correspondiente | Se observa que el sistema procesa y envía la consulta a n8n. La respuesta recibida contiene el motivo por el cual no es posible responder la consult | ![Resultado de CP_02 contenido consulta](evidencia/CP_02_contenido_consulta.png)![Resultado de CP_02 registro en state](evidencia/CP_02_salida_state.png) | El sistema cumple con el comportamiento esperado, registrando en el archivo de persistencia el motivo por el cual la consulta no puede ser respondida |
| CP_03 | Archivo consulta_012.txt con contenido 1234567879 | Python detecta que la consulta no cumple las condiciones de validación, no la envía a n8n y registra el estado error con un motivo comprensible | La consulta es leída por Python, pero es rechazada durante la validación. No se envía al webhook y queda registrada en state.json con estado error y el motivo correspondiente | ![Resultado de CP_03 contenido consulta](evidencia/CP_03_contenido_consulta.png)![Resultado de CP_03 registro en state](evidencia/CP_03_contenido_state.png) | La consulta inválida es rechazada antes de comunicarse con n8n y el motivo del error queda persistido |
| CP_04 |Se cuenta con al menos un archivo .txt dentro del directorio inbox, cuyo contenido presenta solo caracteres especiales | El sistema debe leer el archivo y enviar la consulta a n8n. Se espera que la respuesta identifique que el contenido no constituye una consulta válida y contenga el motivo correspondiente | Se observa que el sistema procesa y envía la consulta a n8n. La respuesta recibida contiene el motivo por el cual no es posible responder la consulta | ![Resultado de CP_04 contenido consulta](evidencia/CP_04_contenido_consulta.png)![Resultado de CP_04 registro en state](evidencia/CP_04_salida_state.png) | El sistema cumple con el comportamiento esperado, registrando en el archivo de persistencia el motivo por el cual la consulta no puede ser respondida |
| CP_05 | Se cuenta con un objeto state.json que contiene el registro de al menos una consulta procesada cuyo estado es "resolved" | El sistema debe leer el archivo state.json e ignorar las consultas cuyo estado sea "resolved", evitando enviarla nuevamente a n8n | Se observa que el sistema identifica las consultas con estado resolved y las omite durante el procesamiento | ![Resultado de CP_05 caso resolved](evidencia/CP_05_resolved.png) | El sistema cumple con el comportamiento esperado, evitando reprocesar consultas previamente resueltas y procesando únicamente aquellas que se encuentran pendientes de resolución o tienen estado error |
| CP_06 | Se cuenta con un objeto state.json que contiene el registro de al menos una consulta procesada cuyo estado es "needs_review" | El sistema debe leer el archivo state.json e ignorar las consultas cuyo estado sea "needs_review", evitando enviarla nuevamente a n8n | Se observa que el sistema identifica las consultas con estado "needs_review" y las omite durante el procesamiento | ![Resultado de CP_06 caso needs_review](evidencia/CP_06_primer_state.png) | El sistema cumple con el comportamiento esperado, evitando reprocesar consultas que fueron calificadas como "needs_review" |
| CP_07 | n8n detenido durante el procesamiento de una consulta válida | Python detecta el fallo de comunicación, registra error con el motivo y conserva los estados anteriores | Al intentar establecer conexión con n8n sin lograrlo, la consulta queda registrada en state.json con estado error y el motivo del fallo | ![Resultado de CP_07 caso error](evidencia/CP_07_error.png) ![Resultado de CP_07 caso valido](evidencia/CP_07_valido.png) | Se comprueba que el sistema registra el error de comunicación sin perder los estados anteriores y permite procesar correctamente una consulta cuando se restablece la conexión |
| CP_08 | Luego de realisar el procesamiento de las consultas pendientes dentro del directorio data se generara un archivo state.json el cual contiene el resultado del procesamiento | Previo al primer procesamiento de consultas dentro del directorio data no debe encontrarse el archivo state.json ya que el mismo sera creado luego de correr el programa por primera vez | Luego de correr el primer procesamiento de consultas se crea el archivo state.json dentro del directorio data | ![Resultado de CP_08](evidencia/CP_08.png) | El programa responde de forma esperada, creando el archivo state.json dentro del directorio data luego de finalizar el procesamiento de al menos una cosulta |
| CP_09 | Se cuenta con un archivo .txt dentro del directorio inbox, cuyo contenido incluye 8 caracteres o menos| El sistema debe procesar el archivo y registrar que la consulta no cumple con el criterio minimo de longitud establecido | El sistema procesa el archivo .txt almacena en state.json el resultado correspondiente a la consulta, indicando en el campo reason que el texto es demasiado corto | ![Resultado de CP_09](evidencia/CP_09.png) | El sistema cumple con el comportamiento esperado, registrando el estado needs_review y el motivo por el cual la consulta no cumple con el criterio mínimo de longitud |
| CP_10 | Se cuenta el archivo data/state.json con contenido JSON inválido | El programa detecta el error al cargar los estados, informa el problema, interrumpe la ejecución y conserva el archivo sin sobrescribirlo | El programa detecta que state.json posee un formato JSON inválido, informa el error en la terminal e interrumpe el procesamiento sin modificar el archivo | ![CP_10 contenido state.json](evidencia/CP_10_contenido_state.json.png) ![CP_10 salida terminal](evidencia/CP_10_salida_terminal.png) | Se logro comprobar que el programa detecta archivos de estado corruptos y evita sobrescribirlos, preservando la información existente |
| CP_11 | n8n devuelve una respuesta JSON sin el campo obligatorio id | Python recibe la respuesta, detecta que falta un campo obligatorio, registra la consulta con estado error y un motivo descriptivo | El programa detecta que el objeto JSON recibido desde n8n no cumple con el contrato establecido, se persiste en state.json la consulta y el motivo del error, ademas en terminal se muestra el mensaje "Error al validar respuesta de consulta_015: La respuesta no contiene la totalidad de los campos obligatorios" | ![CP_11 json de respuesta invalido](evidencia/CP_11_json_invalido.png) ![CP_11 salida terminal](evidencia/CP_11_salida_terminal.png) | Se comprueba que Python detecta respuestas JSON que no cumplen con el contrato establecido, registra el error en state.json y conserva el motivo |
| CP_12 |  |  |  |  |  |
| CP_13 |  |  |  |  |  |

## Comparación de una mejora

**Mejora seleccionada**

Ampliación de las validaciones del contrato de respuestas entre Python y n8n.

**Situación inicial**

El procesador verificaba la estructura general de la respuesta, la presencia de campos obligatorios y la correspondencia del identificador, pero no comprobaba todos los tipos de datos ni las restricciones de sus valores.

**Cambio implementado**

Se incorporaron validaciones adicionales para comprobar que los campos recibidos respeten los tipos de datos y valores establecidos en el contrato.

**Resultado esperado**

Detectar respuestas incorrectas que anteriormente podían ser aceptadas por el procesador y evitar que se almacenen como respuestas válidas.

## Limitaciones

1. Dependencia de servicios externos: el procesamiento de consultas depende de la disponibilidad del servicio n8n y del proveedor del modelo de inteligencia artificial Gemini. Si alguno no está disponible, la consulta se registra con estado error.

2. Alcance de la base de conocimiento: las respuestas están limitadas a la información disponible en los documentos de conocimiento. El sistema no puede garantizar respuestas correctas sobre temas que no estén contemplados en esa información.

3. Variabilidad de las respuestas generadas: al utilizar un modelo de inteligencia artificial generativa, una misma consulta podría producir respuestas con diferencias en su redacción o nivel de detalle.

4. Procesamiento basado en archivos: el sistema utiliza archivos .txt como mecanismo de entrada. No cuenta con una interfaz gráfica para que los usuarios ingresen consultas directamente.
