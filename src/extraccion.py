import xml.etree.ElementTree as ET
from pathlib import Path


# Ruta de carpetas hasta llegar a los xml dentro de la carpeta raiz
RUTA_RAW = Path(__file__).resolve().parent.parent / "data" / "raw"


def leer_xml(nombre_archivo):

    ruta = RUTA_RAW / nombre_archivo

    if not ruta.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {ruta}"
        )

    arbol = ET.parse(ruta)
    raiz = arbol.getroot()

    # Eliminar namespaces
    for elemento in raiz.iter():
        elemento.tag = elemento.tag.split("}")[-1]

    return raiz


def extraer_onu():

    raiz = leer_xml("onu.xml")

    if raiz.tag != "CONSOLIDATED_LIST":
        raise ValueError("Estructura XML de ONU incorrecta")

    individuos = raiz.findall("INDIVIDUALS/INDIVIDUAL")
    entidades = raiz.findall("ENTITIES/ENTITY")

    if not individuos and not entidades:
        raise ValueError("ONU no contiene registros")

    return individuos, entidades


def extraer_ofac():

    raiz = leer_xml("ofac.xml")

    if raiz.tag != "sdnList":
        raise ValueError("Estructura XML de OFAC incorrecta")

    registros = raiz.findall("sdnEntry")

    if not registros:
        raise ValueError("OFAC no contiene registros")

    declarados = raiz.findtext(
        "publshInformation/Record_Count"
    )

    if declarados is not None:
        if int(declarados) != len(registros):
            raise ValueError(
                "El total de registros OFAC no coincide"
            )

    return registros