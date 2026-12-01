# Diseño de la solución

## 1. Objetivo del proyecto

El objetivo es desarrollar un sistema inteligente que permita procesar y responder automáticamente las consultas que recibe el Centro Horizonte.

El sistema analizará cada pregunta y utilizará la información disponible en la base de conocimiento para generar una respuesta. Cuando no encuentre información suficiente o sea necesaria la intervención de una persona, derivará la consulta para su revisión.

## 2. ¿Cómo funcionará el sistema?

El proyecto estará compuesto por tres herramientas que trabajarán en conjunto:

- **Python:** se encargará de leer las consultas de la carpeta `inbox`, enviarlas para su procesamiento y guardar los resultados.
- **n8n:** coordinará el funcionamiento y la comunicación entre Python y Gemini.
- **Gemini:** analizará las preguntas utilizando la base de conocimiento del Centro Horizonte y generará una respuesta cuando exista información suficiente.

El proceso comenzará cuando Python lea una consulta. Luego la enviará a n8n, que utilizará Gemini para analizarla. Finalmente, el resultado volverá a Python, que lo validará y almacenará.

## 3. Tratamiento de las consultas

Cada consulta podrá tener uno de los siguientes resultados:

- **Resolved:** cuando la información disponible permita responder completamente la pregunta.
- **Needs_review:** cuando falte información, exista alguna duda, la consulta esté fuera del alcance o sea necesaria una revisión humana.
- **Error:** cuando ocurra un problema técnico durante el procesamiento.

Las respuestas deberán basarse exclusivamente en la documentación disponible y mencionar las fuentes utilizadas.

## 4. Almacenamiento y control

Python mantendrá un registro de las consultas procesadas en un archivo JSON.