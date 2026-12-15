# Bitácora del proyecto

### 01/12/26

Durante la jornada analizamos cómo vamos a desarrollar el proyecto y definimos una primera idea general de la solución. Visualizamos cómo funcionará el sistema, qué herramientas utilizaremos y cuáles serán los pasos necesarios para llevarlo adelante.

Además, comenzamos a organizar la documentación inicial del proyecto, creando los archivos `bitacora.md` y `diseno.md`. Por último, creamos el repositorio en GitHub para centralizar el código y los archivos del equipo, y facilitar el seguimiento de los avances.

### 05/12/26

Se pensó qué pasos debería contener el workflow en n8n, investigando qué nodos podrían utilizarse en cada parte del proceso.

Se planteó implementar un workflow que se encargara de tomar la base de conocimiento (KB) y, a partir de ella, crear un RAG del que posteriormente el workflow principal obtendría la información necesaria para generar las respuestas.

También se realizaron las primeras definiciones sobre las funciones de Python encargadas de obtener las consultas y cómo deberían enviarse al webhook de n8n.

### 06/12/26

Se realizaron las primeras pruebas para comprobar el funcionamiento del workflow y verificar que la comunicación entre los nodos se estuviera realizando correctamente.

Se continuó con la definición de las funciones del módulo `processor.py`, con el objetivo de implementar el procesamiento de las consultas y la preparación del objeto JSON que sería enviado a n8n.

### 07/12/26

Se participó de una instancia de mentoría con el profesor a cargo del curso. Se presentó la implementación de los dos workflows: uno encargado de la creación del RAG y otro destinado al procesamiento y respuesta de las consultas.

Durante el intercambio con el profesor, se concluyó que no sería necesario mantener dos workflows separados, ya que el proceso podía realizarse utilizando un único workflow con los nodos adecuados.

Luego de la mentoría, se realizaron los cambios necesarios en el workflow principal y se descartó el workflow destinado exclusivamente a la creación del RAG.

### 08/12/26

Se continuó trabajando en el workflow principal, realizando ajustes y afinando detalles de su configuración y funcionamiento.

### 09/12/26

Se terminó la construcción del workflow, así como la implementación de las funciones de Python encargadas de procesar las consultas y enviarlas al flujo de trabajo mediante solicitudes HTTP, utilizando un objeto JSON.

Se realizaron pruebas para comprobar que el workflow respondiera correctamente a las solicitudes HTTP enviadas desde Python.

Luego de comprobar el funcionamiento de la integración entre n8n y Python, se implementó la función `guardar_estados`, cuya finalidad es persistir las respuestas recibidas desde n8n, respetando el formato especificado, en el archivo `state.json`, ubicado en el directorio `data`.

### 12/12/26

Se implementaron validaciones adicionales en el procesamiento de las consultas. Se agregó un control para evitar que se envíen solicitudes vacías al webhook de n8n y se incorporó una validación para detectar archivos corruptos. En estos casos, el sistema informa del problema y evita realizar modificaciones sobre el archivo afectado.

Además, se implementó una validación básica del contenido de las consultas, verificando que el texto contenga caracteres permitidos (alfanuméricos y signos de puntuación admitidos), con el objetivo de evitar el ingreso de caracteres no válidos.

### 13/12/26

Se empezó a trabajar sobre la presentación final del proyecto. También se añadieron nuevos caracteres permitidos en la función de validar texto.

### 14/12/26

Se trabajó en los detalles finales de la solución, tanto Python como n8n.
Así como en la preparación de la presentación para exponer en clase y la grabación de una demo.