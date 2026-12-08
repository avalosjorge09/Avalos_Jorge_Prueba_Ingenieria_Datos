import logging
import csv
from pathlib import Path
from datetime import datetime


def configurar_logging():

    Path("logs").mkdir(
        parents=True,
        exist_ok=True
    )

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(
                "logs/etl.log",
                encoding="utf-8"
            ),
            logging.StreamHandler()
        ]
    )

def guardar_rechazados(registros, nombre):

    if not registros:
        return None

    carpeta = Path("data/rejected")

    carpeta.mkdir(
        parents=True,
        exist_ok=True
    )

    fecha = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    archivo = carpeta / f"{nombre}_{fecha}.csv"

    campos = list(dict.fromkeys(
        campo
        for registro in registros
        for campo in registro
    ))

    with open(
        archivo,
        "w",
        encoding="utf-8",
        newline=""
    ) as salida:

        escritor = csv.DictWriter(
            salida,
            fieldnames=campos
        )

        escritor.writeheader()
        escritor.writerows(registros)

    logging.info(
        "Archivo de rechazos generado: %s",
        archivo
    )

    return archivo