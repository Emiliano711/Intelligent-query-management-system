# Procesador de consultas – Centro Horizonte

Sistema de procesamiento automatizado de consultas institucionales desarrollado con Python, n8n y Gemini.

El procesador lee consultas almacenadas en archivos `.txt`, realiza validaciones de entrada, las envía a un workflow de n8n que utiliza Gemini y una base de conocimiento del Centro Horizonte, valida la estructura de las respuestas recibidas y persiste los resultados en un archivo JSON.

## Integrantes

- Ulises Casero
- José Paz
- Emiliano Langorta

## Arquitectura y herramientas

| Herramienta              | Rol                                                                                                                   |
| ------------------------ | --------------------------------------------------------------------------------------------------------------------- |
| **Python**               | Lee y valida las consultas, se comunica con n8n, verifica las respuestas y guarda los estados.                        |
| **n8n**                  | Recibe las consultas mediante un webhook, coordina el procesamiento y devuelve los resultados.                        |
| **Gemini**               | Analiza las consultas utilizando la base de conocimiento y determina si existe información suficiente para responder. |
| **Base de conocimiento** | Contiene la información institucional utilizada por Gemini para responder las consultas.                              |

## Requisitos

- Python 3.
- n8n instalado y en ejecución.
- Credenciales de Gemini configuradas en n8n.
- Workflow del proyecto importado y activo.
- Módulo `http_client.py` disponible en el repositorio.

## Configuración inicial

### 1. Configurar el archivo de configuración

El archivo `config.example.json` debe encontrarse en la misma carpeta que `processor.py`.

Su contenido debe incluir las siguientes claves:

```json
{
    "webhook_url": "http://127.0.0.1:5678/webhook/consultas",
    "state_file": "data/state.json",
    "inbox_dir": "inbox"
}
```

- `webhook_url`: dirección del webhook de n8n.
- `state_file`: ubicación donde se almacenan los estados de las consultas.
- `inbox_dir`: carpeta donde se depositan los archivos `.txt`.

El programa lee directamente este archivo mediante `cargar_configuracion()`. No es necesario crear otro archivo de configuración.

La URL del webhook debe corresponder al entorno donde se encuentre ejecutándose n8n.

### 2. Configurar n8n

1. Iniciar n8n.
2. Importar el workflow desde el archivo `workflow.json`.
3. Configurar las credenciales necesarias para utilizar Gemini.
4. Comprobar que el workflow tenga configurado correctamente el webhook.
5. Activar el workflow para utilizar el endpoint de producción.

La URL configurada en `config.example.json` debe coincidir con la URL de producción del webhook.

### 3. Preparar las carpetas de trabajo

El proyecto utiliza una carpeta `inbox` para recibir las consultas y una ubicación `data/state.json` para almacenar sus resultados.

Si las carpetas no existen, deben crearse antes de ejecutar el programa, según las rutas configuradas.

## Entrada: carpeta `inbox`

Cada consulta debe almacenarse en un archivo con extensión `.txt`.

- El nombre del archivo, sin extensión, se utiliza como identificador de la consulta.
- El contenido del archivo corresponde al texto de la pregunta.

Ejemplo:

```text
inbox/
└── consulta_001.txt
```

Este archivo genera una consulta con ID `consulta_001`.

## Funcionamiento del sistema

El procesamiento sigue las siguientes etapas:

1. **Carga de configuración:** obtiene las rutas y la URL del webhook desde `config.example.json`.
2. **Carga de estados:** recupera los estados anteriores desde el archivo JSON. Si no existe, comienza con un diccionario vacío. Si el archivo está corrupto, informa el problema y detiene el procesamiento sin sobrescribirlo.
3. **Lectura de consultas:** obtiene los archivos `.txt` de la carpeta `inbox`. Si no encuentra archivos, informa la situación y termina.
4. **Selección de consultas pendientes:** omite las consultas cuyo estado sea `resolved` o `needs_review`. Las nuevas consultas y aquellas con estado `error` pueden procesarse.
5. **Validación de entrada:** ejecuta `validar_consulta()` antes de enviar la consulta a n8n.
6. **Comunicación con n8n:** las consultas válidas se envían al webhook.
7. **Validación de respuesta:** verifica que la respuesta recibida cumpla el contrato establecido mediante `validar_respuesta()`.
8. **Persistencia:** guarda el resultado de cada consulta en el archivo de estados después de su procesamiento.

Si una consulta no supera la validación de entrada, se registra con estado `needs_review`, sin enviarse a n8n.

Si ocurre un error de comunicación o la respuesta recibida no cumple el contrato, se registra con estado `error` y se almacena el motivo correspondiente.

## Funciones principales

| Función                                 | Descripción                                                                                        |
| --------------------------------------- | -------------------------------------------------------------------------------------------------- |
| `cargar_configuracion()`                | Lee `config.example.json` y devuelve la configuración.                                             |
| `cargar_estados()`                      | Recupera los estados almacenados. Devuelve `{}` si el archivo no existe y `None` si está corrupto. |
| `obtener_consultas()`                   | Lee los archivos `.txt` de la carpeta de entrada.                                                  |
| `recorrer_consultas()`                  | Compara las consultas disponibles con los estados existentes y determina cuáles están pendientes.  |
| `validar_consulta(texto)`               | Comprueba que una consulta cumpla las reglas de validación de entrada.                             |
| `validar_respuesta(answer)`             | Comprueba que la respuesta de n8n cumpla el contrato establecido.                                  |
| `procesar_consultas(questions, states)` | Procesa las consultas pendientes y gestiona los resultados y errores.                              |
| `guardar_estados(states)`               | Persiste los estados en el archivo JSON.                                                           |

## Reglas de validación de las consultas

La función `validar_consulta()` rechaza una consulta cuando:

- Está vacía.
- Tiene menos de 8 o más de 500 caracteres.
- No contiene letras.
- Contiene caracteres no permitidos. Se admiten letras, números, espacios y los siguientes signos: `¿?¡!.,;:-`%.
- Tiene menos de tres palabras.
- Repite el mismo carácter cinco o más veces consecutivas.
- Contiene dos o menos caracteres distintos, sin considerar los espacios.

Cuando una consulta no cumple estas condiciones, se registra el motivo correspondiente en el campo `reason`.

## Contrato de respuesta de n8n

Antes de guardar una respuesta, `validar_respuesta()` comprueba que:

- Sea un objeto JSON representado como diccionario.
- Contenga los seis campos obligatorios: `id`, `category`, `status`, `answer`, `reason` y `sources`.
- El identificador `id` coincida con el de la consulta enviada.
- `category` sea una de las categorías permitidas:
  - `institucion`
  - `cursos`
  - `inscripciones`
  - `horarios`
  - `calendario`
  - `certificaciones`
  - `fuera_de_alcance`
- `status` sea `resolved` o `needs_review`.
- `answer` y `reason` contengan un texto o `null`.
- `sources` sea una lista sin elementos repetidos y contenga únicamente identificadores de secciones válidas de la base de conocimiento:
  - `institucion`
  - `cursos`
  - `inscripciones`
  - `calendario`
  - `certificaciones`

Si la respuesta no cumple alguna de estas condiciones, se genera un `ValueError` con el motivo correspondiente y la consulta se registra con estado `error`.

## Estados posibles

| Estado         | Descripción                                                                | Comportamiento en la próxima ejecución |
| -------------- | -------------------------------------------------------------------------- | -------------------------------------- |
| `resolved`     | La consulta fue respondida utilizando la información disponible.           | Se omite.                              |
| `needs_review` | La consulta requiere revisión humana o no superó la validación de entrada. | Se omite.                              |
| `error`        | Se produjo un error de comunicación o la respuesta no cumplió el contrato. | Se vuelve a procesar.                  |

## Archivo de estados

Los resultados se almacenan en un archivo JSON con una entrada por cada identificador de consulta.

Una respuesta recibida correctamente desde n8n se guarda con la siguiente estructura:

```json
{
    "consulta_001": {
        "id": "consulta_001",
        "category": "cursos",
        "status": "resolved",
        "answer": "Respuesta basada en la información disponible.",
        "reason": null,
        "sources": ["cursos"]
    }
}
```

Una consulta rechazada durante la validación de entrada se almacena de la siguiente manera:

```json
{
    "consulta_002": {
        "id": "consulta_002",
        "status": "needs_review",
        "answer": null,
        "reason": "La consulta debe contener al menos tres palabras."
    }
}
```

Una consulta que presenta un error técnico se registra con su identificador, estado `error` y el motivo correspondiente.

## Ejecución

Con Python 3 instalado, n8n en ejecución y el workflow activo, ejecutar desde la carpeta raíz del proyecto:

```bash
python processor.py
```

El procesador leerá las consultas disponibles en `inbox`, las enviará al webhook cuando corresponda y almacenará los resultados en el archivo JSON configurado.

## Reproducción de pruebas

Los casos de prueba y sus resultados se encuentran documentados en [docs/pruebas.md](docs/pruebas.md).

Para reproducirlos:

1. Preparar el entorno siguiendo las instrucciones de configuración.

2. Iniciar n8n y activar el workflow.

3. Preparar los archivos `.txt` correspondientes a cada caso en la carpeta `inbox`.

4. Preparar el estado inicial de `data/state.json` cuando el caso lo requiera.

5. Ejecutar el procesador:

   ```bash
   python processor.py
   ```

6. Comprobar los mensajes de la terminal y los resultados almacenados en `data/state.json`.

7. Comparar el resultado observado con el comportamiento esperado documentado para cada caso.

Los casos que comprueban fallos técnicos, estados previos o archivos corruptos requieren preparar las condiciones específicas indicadas en el registro de pruebas.

## Limitaciones conocidas

- El sistema depende de la disponibilidad de n8n y del servicio de Gemini. Si no están disponibles, las consultas pueden quedar registradas con estado `error`.
- Las respuestas están limitadas a la información disponible en la base de conocimiento.
- La validación estructural del JSON no garantiza por sí sola que el contenido de una respuesta sea correcto o esté respaldado por las fuentes.
- El sistema recibe consultas exclusivamente mediante archivos `.txt`; no dispone de una interfaz gráfica para los usuarios.
- Una consulta rechazada por la validación de entrada queda en estado `needs_review` y no se vuelve a evaluar automáticamente, aunque se corrija el archivo `.txt`. Para reprocesarla es necesario eliminar su entrada del archivo de estados.
- La función `validar_respuesta()` verifica la estructura y los tipos de datos, pero no garantiza la coherencia semántica entre todos los campos.
- La configuración se lee directamente desde `config.example.json`, por lo que sus valores deben ajustarse al entorno de ejecución.

## Documentación del proyecto

- [Diseño del sistema](docs/diseno.md)
- [Bitácora del proyecto](docs/bitacora.md)
- [Registro de pruebas](docs/pruebas.md)
- [Presentación del proyecto](docs/Flujo_Centro_Horizonte_ppt.pptx)
