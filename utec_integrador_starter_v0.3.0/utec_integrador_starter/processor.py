#!/usr/bin/env python3
"""Módulo donde se definen las funciones encargadas de cargar,
leer y procesar los archivos de consultas y sus respuestas."""

import json
from pathlib import Path
import http_client

import re


def validar_consulta(texto):
    """Valida que una consulta tenga un formato de texto aceptable."""

    texto = texto.strip()

    # Validar que no esté vacía
    if not texto:
        return False, "La consulta está vacía."

    # Validar longitud mínima
    if len(texto) < 8:
        return False, "La consulta es demasiado corta."

    # Validar longitud máxima
    if len(texto) > 500:
        return False, "La consulta supera el límite de 500 caracteres."

    # Verificar que contenga letras
    if not re.search(r"[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ]", texto):
        return False, "La consulta debe contener letras."

    # Verificar que solo contenga caracteres permitidos
    if not all(c.isalnum() or c.isspace() or c in "¿?¡!.,;:-" for c in texto):
        return False, "La consulta contiene caracteres no permitidos."

    # Obtener las palabras del texto
    palabras = re.findall(r"\b[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ]+\b", texto)

    # Validar cantidad mínima de palabras
    if len(palabras) < 3:
        return False, "La consulta debe contener al menos tres palabras."

    # Detectar repetición excesiva de caracteres
    if re.search(r"(.)\1{4,}", texto, re.IGNORECASE):
        return False, "La consulta contiene caracteres repetidos excesivamente."

    # Detectar texto compuesto únicamente por caracteres repetidos
    if len(set(texto.replace(" ", ""))) <= 2:
        return False, "La consulta no contiene suficiente variedad de caracteres."

    return True, None


def cargar_configuracion():
    """Función creada para cargar las rutas de archivos utilizados por el programa."""

    # Obtener la ubicación de la carpeta donde está processor.py
    base_dir = Path(__file__).resolve().parent

    # Construir la ruta al archivo de configuración
    ruta_config = base_dir / "config.example.json"
    with open(ruta_config, "r", encoding="utf-8") as archivo:
        config = json.load(archivo)

    return config


configuracion = cargar_configuracion()

webhook_url = configuracion["webhook_url"]
state_file = Path(configuracion["state_file"])
inbox_dir = Path(configuracion["inbox_dir"])


def cargar_estados():
    """Carga el archivo de estados si existe"""

    if not Path(state_file).exists():
        return {}
    
    states = {}
    try:
        with open(state_file, "r", encoding="utf-8") as files:
            states = json.load(files)
    except json.JSONDecodeError as a:
        print("El archivo está corrupto, se debe revisar para poder continuar.")
        return None

    return states


def obtener_consultas():
    """Obtiene el ID y el la consulta dentro de cada archivo"""

    questions = []

    files = list(inbox_dir.glob("*.txt"))

    if not files :
        return questions, "El directorio inbox no contiene archivos .txt para procesar."

    for file in files:
        id_question = file.stem

        with open(file, "r", encoding="utf-8") as f:
            question = f.read().strip()

        questions.append({
            "id": id_question,
            "question": question
        })

    return questions, None


def recorrer_consultas():
    """Obtiene los estados sin resolver y las consultas no procesadas para enviarlos n8n"""

    states = cargar_estados()
    questions, mensaje = obtener_consultas()
    pendientes = []
    
    if states is None:
        return None, []

    if mensaje:
        print(mensaje)
        return states, []

    for question in questions:

        id_question = question["id"]

        if id_question in states:
            if states[id_question]["status"] in ["resolved","needs_review"]:
                continue

        pendientes.append(question)

    return states, pendientes


def guardar_estados(states):
    """Esta funcion se encargara de guardar el diccionario de estados en formato JSON"""

    with open(state_file, "w", encoding="utf-8") as archivo:
        json.dump(states, archivo, ensure_ascii=False, indent=4)


def validar_respuesta(answer):
    """Valida que la respuesta de n8n cumpla con el contrato."""
    

    #Valido que sea formato diccionario
    if not isinstance(answer, dict):
        raise ValueError("La respuesta recibida no es un objeto JSON")

    #Campos validos en la respuesta
    campos = ["id", "category", "status", "answer", "reason", "sources"]

    #Comprobar campos
    if not all(campo in answer for campo in campos):
        raise ValueError("La respuesta no contiene la totalidad de los campos obligatorios")

    #Comprobar tipo de dato en category
    if not isinstance(answer["category"], str):
        raise ValueError("El campo category debe ser de tipo string")

    categorias_validas = ["institucion", "cursos",  "inscripciones", "horarios",
                          "calendario", "certificaciones", "fuera_de_alcance"]

    #Comprobar que el valor de category sea valido
    if  answer["category"] not in categorias_validas:
        raise ValueError("El campo category contiene un valor no permitido")

    estados_validos = ["resolved", "needs_review"]

    #Comprobar estado valido
    if answer["status"] not in estados_validos:
        raise ValueError("El campo status contiene un valor no permitido")

    #Comprobar tipo de dato en answer
    if answer["answer"] is not None and not isinstance(answer["answer"], str):
        raise ValueError("El campo answer debe ser de tipo string o None")

    #Comprobar tipo de dato en reason
    if answer["reason"] is not None and not isinstance(answer["reason"], str):
        raise ValueError("El campo reason debe ser de tipo string o None")

     #Comprobar tipo de dato en source
    if not isinstance(answer["sources"], list):
        raise ValueError("El campo sources debe ser una lista")

    #Comprobar que los valores de source sean validos
    if not all(source in categorias_validas for source in answer["sources"]):
        raise ValueError("El campo sources contiene categorías no válidas")

    #Comprobar que no se dupliquen categoryas en source
    if len(answer["sources"]) != len(set(answer["sources"])):
        raise ValueError("El campo sources contiene categorías duplicadas")

    return True


def procesar_consultas(questions, states):
    """Envía consultas válidas a n8n y guarda sus resultados."""

    for question in questions:
        try:

            texto = question["question"]

            # Validar consulta antes de enviarla
            es_valida, motivo = validar_consulta(texto)

            if not es_valida:
                states[question["id"]] = {
                    "id": question["id"],
                    "status": "needs_review",
                    "answer": None,
                    "reason": motivo
                }

                print(f"Consulta {question['id']} rechazada: {motivo}")

            else:
                answer = http_client.call_n8n(webhook_url, question)

                validar_respuesta(answer)

                states[answer["id"]] = answer

                print(f"Consulta {question['id']} procesada correctamente")

        except http_client.WebhookError as error:

            states[question["id"]] = {
                "id": question["id"],
                "status": "error",
                "reason": str(error)
            }

            print(f"Error al procesar {question['id']}: {error}")

        except ValueError as error:

            states[question["id"]] = {
                "id": question["id"],
                "status": "error",
                "reason": str(error)
            }

            print(f"Error al validar respuesta de {question['id']}: {error}")

        guardar_estados(states)


def validar_texto(texto):
    if not texto or not texto.strip():
        return False

    """Solo permite letras, números, espacios y ¿?¡!"""
    if not all(c.isalnum() or c.isspace() or c in "¿?¡!.,%" for c in texto):
        return False

    palabras = texto.split()

    """Rechaza 4 o más caracteres individuales consecutivos"""
    consecutivas = 0

    for palabra in palabras:
        if len(palabra) == 1 and palabra.isalpha():
            consecutivas += 1
            if consecutivas >= 4:
                return False
        else:
            consecutivas = 0

    return True

#Prueba webhook --> Funciona, recibe consulta falta continuar implementacion
states, consultas_pendientes = recorrer_consultas()
if (states is not None and len(consultas_pendientes) != 0):
    procesar_consultas(consultas_pendientes, states)