import requests
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timezone


URL_ONU = "https://scsanctions.un.org/resources/xml/en/consolidated.xml"
URL_OFAC = "https://www.treasury.gov/ofac/downloads/sdn.xml"

RUTA_RAW = Path(__file__).resolve().parent.parent / "data" / "raw"


def descargar_xml(url):

    respuesta = requests.get(url, timeout=60)
    respuesta.raise_for_status()

    contenido = respuesta.content

    raiz = ET.fromstring(contenido)

    # Eliminar namespaces del árbol en memoria
    for elemento in raiz.iter():
        elemento.tag = elemento.tag.split("}")[-1]

    return raiz, contenido


def guardar_respaldo(contenido, fuente):

    RUTA_RAW.mkdir(parents=True, exist_ok=True)

    fecha = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    nombre = f"{fuente.lower()}_{fecha}.xml"

    ruta = RUTA_RAW / nombre

    ruta.write_bytes(contenido)

    print("Respaldo guardado:", nombre)

    return ruta


def extraer_onu():

    raiz, contenido = descargar_xml(URL_ONU)

    if raiz.tag != "CONSOLIDATED_LIST":
        raise ValueError("Estructura XML de ONU incorrecta")

    individuos = raiz.findall("INDIVIDUALS/INDIVIDUAL")
    entidades = raiz.findall("ENTITIES/ENTITY")

    if not individuos or not entidades:
        raise ValueError("ONU no contiene los grupos esperados")

    guardar_respaldo(contenido, "ONU")

    archivo = guardar_respaldo(contenido, "ONU")

    return individuos, entidades, archivo


def extraer_ofac():

    raiz, contenido = descargar_xml(URL_OFAC)

    if raiz.tag != "sdnList":
        raise ValueError("Estructura XML de OFAC incorrecta")

    registros = raiz.findall("sdnEntry")

    if not registros:
        raise ValueError("OFAC no contiene registros")

    declarados = raiz.findtext(
        "publshInformation/Record_Count"
    )

    if declarados is None:
        raise ValueError("OFAC no contiene el conteo declarado")

    if int(declarados) != len(registros):
        raise ValueError("El total de registros OFAC no coincide")

    guardar_respaldo(contenido, "OFAC")

    archivo = guardar_respaldo(contenido, "ONU")

    return registros, archivo