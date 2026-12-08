#!/usr/bin/env python3
"""Módulo donde se definen las funciones encargadas de cargar,
leer y procesar los archivos de consultas y sus respuestas."""

import json
from pathlib import Path
import http_client


def cargar_configuracion():
    """Funcion creada para cargar las rutas de archivos utilizados por el programa"""

    with open("config.example.json", "r", encoding="utf-8") as archivo:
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

    with open(state_file, "r", encoding="utf-8") as files:
        states = json.load(files)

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

    for question in questions:

        id_question = question["id"]

        if id_question in states:
            if states[id_question]["status"] in ["resolved","needs_review"]:
                continue

        pendientes.append(question)

    return pendientes


def procesar_consultas(questions):
    """Envía consultas pendientes a n8n"""
    for question in questions:
        awnser = http_client.call_n8n(webhook_url, question)


#Prueba webhook --> Funciona, recibe consulta falta continuar implementacion
consultas_pendientes = recorrer_consultas()
procesar_consultas(consultas_pendientes)