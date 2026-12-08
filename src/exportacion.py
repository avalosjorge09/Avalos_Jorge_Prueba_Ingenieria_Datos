import csv
import logging

from pathlib import Path
from tempfile import NamedTemporaryFile


CARPETA_OUTPUT = Path("data/output")


def exportar_csv(nombre, registros, columnas):

    CARPETA_OUTPUT.mkdir(
        parents=True,
        exist_ok=True
    )

    archivo = CARPETA_OUTPUT / f"{nombre}.csv"

    temporal = None

    try:

        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=CARPETA_OUTPUT,
            delete=False
        ) as salida:

            temporal = Path(salida.name)

            escritor = csv.DictWriter(
                salida,
                fieldnames=columnas
            )

            escritor.writeheader()

            escritor.writerows(registros)

        temporal.replace(archivo)

        logging.info(
            "CSV generado: %s | Registros: %s",
            archivo,
            len(registros)
        )

    finally:

        if temporal is not None:
            temporal.unlink(missing_ok=True)


def exportar_datos(sujetos, relacionados):

    columnas_sujetos = [
        "fuente",
        "id_origen",
        "tipo_sujeto",
        "primer_nombre",
        "segundo_nombre",
        "tercer_nombre",
        "cuarto_nombre",
        "apellido",
        "nombre_completo",
        "nombre_original",
        "tipo_original",
        "referencia",
        "fecha_inclusion",
        "comentarios"
    ]

    columnas_relacionados = {

        "alias": [
            "fuente",
            "id_sujeto_origen",
            "id_origen",
            "nombre_alias",
            "tipo_alias",
            "calidad",
            "notas"
        ],

        "direcciones": [
            "fuente",
            "id_sujeto_origen",
            "pais",
            "ciudad",
            "estado_provincia",
            "direccion",
            "codigo_postal",
            "notas"
        ],

        "nacionalidades": [
            "fuente",
            "id_sujeto_origen",
            "pais",
            "tipo_relacion"
        ],

        "fechas_nacimiento": [
            "fuente",
            "id_sujeto_origen",
            "fecha_original",
            "fecha_exacta",
            "anio",
            "desde_anio",
            "hasta_anio",
            "tipo_fecha",
            "notas"
        ],

        "programas": [
            "fuente",
            "id_sujeto_origen",
            "programa"
        ]

    }

    exportar_csv(
        "sujetos",
        sujetos,
        columnas_sujetos
    )

    for nombre, columnas in columnas_relacionados.items():

        exportar_csv(
            nombre,
            relacionados[nombre],
            columnas
        )

    logging.info("Exportacion de CSV exitosa")