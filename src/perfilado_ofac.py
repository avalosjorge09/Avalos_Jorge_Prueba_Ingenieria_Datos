import xml.etree.ElementTree as ET
from collections import Counter

arbol = ET.parse("data/raw/ofac.xml")
raiz = arbol.getroot()

# Eliminar namespaces de las etiquetas para facilitar la lectura
for elemento in raiz.iter():
    elemento.tag = elemento.tag.split("}")[-1]

print("Elemento raíz:", raiz.tag)

print("\nElementos principales:")

for etiqueta, cantidad in Counter(
    elemento.tag for elemento in raiz
).items():
    print(etiqueta, ":", cantidad)


# Identificar relaciones entre elementos
estructura = set()

for elemento in raiz.iter():

    for hijo in elemento:
        estructura.add((elemento.tag, hijo.tag))

print("\nEstructura del XML OFAC:")

for padre, hijo in sorted(estructura):
    print(padre, "->", hijo)


# Identificar atributos
atributos = set()

for elemento in raiz.iter():

    for atributo in elemento.attrib:
        atributos.add((elemento.tag, atributo))

print("\nAtributos del XML OFAC:")

for etiqueta, atributo in sorted(atributos):
    print(etiqueta, "->", atributo)

registros = raiz.findall("sdnEntry")

# Conteo por tipo de sujeto
tipos = Counter()

for registro in registros:
    tipo = registro.findtext("sdnType") or "SIN TIPO"
    tipos[tipo] += 1

print("\n--- TIPOS DE SUJETOS ---")

for tipo, cantidad in tipos.items():
    print(tipo, ":", cantidad)


# Conteo de elementos anidados
print("\n--- ELEMENTOS ANIDADOS ---")

rutas = {
    "Alias": "akaList/aka",
    "Direcciones": "addressList/address",
    "Nacionalidades": "nationalityList/nationality",
    "Ciudadanías": "citizenshipList/citizenship",
    "Fechas de nacimiento": "dateOfBirthList/dateOfBirthItem",
    "Documentos": "idList/id",
    "Programas": "programList/program"
}

for nombre, ruta in rutas.items():

    total = 0

    for registro in registros:
        total += len(registro.findall(ruta))

    print(nombre, ":", total)


# Perfilado de campos
def perfilar_campo(registros, ruta):

    ausentes = 0
    vacios = 0
    valores = []

    for registro in registros:

        elementos = registro.findall(ruta)

        if not elementos:
            ausentes += 1

        for elemento in elementos:

            valor = (elemento.text or "").strip()

            if valor:
                valores.append(valor)
            else:
                vacios += 1

    conteo = Counter(valores)

    repetidos = sum(
        1 for cantidad in conteo.values()
        if cantidad > 1
    )

    print(f"\nCampo: {ruta}")
    print("Registros sin el campo:", ausentes)
    print("Elementos vacíos:", vacios)
    print("Valores informados:", len(valores))
    print("Valores distintos:", len(conteo))
    print("Valores distintos repetidos:", repetidos)


print("\n--- CALIDAD DE DATOS OFAC ---")

for campo in [
    "uid",
    "firstName",
    "lastName",
    "sdnType",
    "akaList/aka/type",
    "akaList/aka/lastName",
    "addressList/address/country",
    "nationalityList/nationality/country",
    "dateOfBirthList/dateOfBirthItem/dateOfBirth"
]:
    perfilar_campo(registros, campo)


# Tipos de alias
tipos_alias = Counter()
sin_alias = 0

for registro in registros:

    cantidad_alias = 0

    for alias in registro.findall("akaList/aka"):

        tipo = alias.findtext("type") or "SIN TIPO"
        tipos_alias[tipo] += 1

        nombre = (alias.findtext("firstName") or "").strip()
        apellido = (alias.findtext("lastName") or "").strip()

        if nombre or apellido:
            cantidad_alias += 1

    if cantidad_alias == 0:
        sin_alias += 1

print("\n--- TIPOS DE ALIAS ---")

for tipo, cantidad in tipos_alias.items():
    print(tipo, ":", cantidad)

print("Sujetos sin alias informado:", sin_alias)


# Conciliación con el total declarado por OFAC
print("\n--- CONCILIACION DE ENTRADA ---")

declarados = raiz.findtext(
    "publshInformation/Record_Count"
)

print("Registros declarados:", declarados)
print("Registros encontrados:", len(registros))
print("Fecha de publicación:",
      raiz.findtext("publshInformation/Publish_Date"))

# Identificar formatos de fechas de nacimiento
formatos = Counter()

for registro in registros:

    for elemento in registro.findall(
        "dateOfBirthList/dateOfBirthItem/dateOfBirth"
    ):

        fecha = (elemento.text or "").strip()

        if not fecha:
            formatos["Vacía"] += 1

        elif fecha.isdigit() and len(fecha) == 4:
            formatos["Solo año"] += 1

        else:
            formatos["Fecha u otro formato"] += 1

print("\n--- FORMATOS DE FECHAS ---")

for formato, cantidad in formatos.items():
    print(formato, ":", cantidad)