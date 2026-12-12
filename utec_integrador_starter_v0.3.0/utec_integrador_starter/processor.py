#!/usr/bin/env python3
"""Módulo donde se definen las funciones encargadas de cargar,
leer y procesar los archivos de consultas y sus respuestas."""

import json
from pathlib import Path
import http_client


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
    
    states = []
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

    for file in files:
        id_question = file.stem

        with open(file, "r", encoding="utf-8") as f:
            question = f.read().strip()

        questions.append({
            "id": id_question,
            "question": question
        })

    return questions


def recorrer_consultas():
    """Obtiene los estados sin resolver y las consultas no procesadas para enviarlos n8n"""

    states = cargar_estados()
    questions = obtener_consultas()
    pendientes = []
    if states is None:
        return None, []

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


def procesar_consultas(questions, states):
    """Envía consultas pendientes a n8n y guarda el resultado obtenido"""

    for question in questions:
        try:
            if not question["question"].strip():
                print(f"La consulta: {question['id']} no será enviada porque está vacía")
            else:
                answer = http_client.call_n8n(webhook_url, question)
                answer = answer["output"]
                states[answer["id"]] = answer
                print(f"Consulta {question['id']} procesada correctamente")
        except http_client.WebhookError as error:
            states[question["id"]] = {
                "id": question["id"],
                "status": "error",
                "reason": str(error)
            }

            print(f"Error al procesar {question['id']}: {error}")

        guardar_estados(states)

#Prueba webhook --> Funciona, recibe consulta falta continuar implementacion
states, consultas_pendientes = recorrer_consultas()
if (states is not None and len(consultas_pendientes) != 0):
    procesar_consultas(consultas_pendientes, states)