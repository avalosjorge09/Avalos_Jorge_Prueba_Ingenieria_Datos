import logging
import csv
from pathlib import Path
from datetime import datetime


def configurar_logging():

    carpeta = Path("logs")
    carpeta.mkdir(parents=True, exist_ok=True)

    fecha = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    archivo = carpeta / f"etl_{fecha}.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(
                archivo,
                encoding="utf-8"
            ),
            logging.StreamHandler()
        ],
        force=True
    )

    return archivo

def guardar_rechazados(registros, nombre):

    if not registros:
        return None

    carpeta = Path("data/rejects")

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

def iniciar_bitacora(conexion, fuente):

    with conexion.cursor() as cursor:

        cursor.execute("""
            INSERT INTO bitacora_ejecucion (
                fuente,
                fecha_inicio,
                estado
            )
            VALUES (
                %s,
                NOW(),
                'EN_PROCESO'
            )
            RETURNING id
        """, (fuente,))

        id_ejecucion = cursor.fetchone()[0]

    conexion.commit()

    return id_ejecucion

def finalizar_bitacora(
    conexion,
    id_ejecucion,
    estado,
    archivo,
    entrada,
    cargados,
    rechazados,
    duplicados=0,
    mensaje=None
):

    with conexion.cursor() as cursor:

        cursor.execute("""
            UPDATE bitacora_ejecucion
            SET
                fecha_fin = NOW(),
                estado = %s,
                archivo = %s,
                registros_entrada = %s,
                registros_cargados = %s,
                registros_rechazados = %s,
                registros_duplicados = %s,
                mensaje = %s
            WHERE id = %s
        """, (
            estado,
            archivo,
            entrada,
            cargados,
            rechazados,
            duplicados,
            mensaje,
            id_ejecucion
        ))

    conexion.commit()