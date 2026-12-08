import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime

# Leer el archivo XML
arbol = ET.parse("data/raw/ONU.xml")

# Obtener el elemento raíz
raiz = arbol.getroot()

# Mostrar el nombre del elemento raíz
print("Elemento raíz:", raiz.tag)

# Mostrar los elementos del primer nivel
print("\nElementos principales:")

for elemento in raiz:
    print(elemento.tag)


individuos = raiz.findall('INDIVIDUALS/INDIVIDUAL')
entidades = raiz.findall('ENTITIES/ENTITY')

print("\nResumen de registros:")
print("Total de individuos:", len(individuos))
print("Total de entidades:", len(entidades))
print("Total de registros:", len(individuos) + len(entidades))

# Identificar campos de los individuos
campos_individuos = set()

for individuo in individuos:
    for campo in individuo:
        campos_individuos.add(campo.tag)

print("\nCampos de los individuos:")

for campo in sorted(campos_individuos):
    print(campo)


# Identificar campos de las entidades
campos_entidades = set()

for entidad in entidades:
    for campo in entidad:
        campos_entidades.add(campo.tag)

print("\nCampos de las entidades:")

for campo in sorted(campos_entidades):
    print(campo)


# Identificar elementos anidados de los individuos
anidados_individuos = set()

for individuo in individuos:
    for campo in individuo:
        for subcampo in campo:
            anidados_individuos.add(
                (campo.tag, subcampo.tag)
            )

print("\nElementos anidados de los individuos:")

for padre, hijo in sorted(anidados_individuos):
    print(padre, "->", hijo)


# Identificar elementos anidados de las entidades
anidados_entidades = set()

for entidad in entidades:
    for campo in entidad:
        for subcampo in campo:
            anidados_entidades.add(
                (campo.tag, subcampo.tag)
            )

print("\nElementos anidados de las entidades:")

for padre, hijo in sorted(anidados_entidades):
    print(padre, "->", hijo)


# Contadores de elementos anidados
alias_individuos = 0
alias_entidades = 0
direcciones_individuos = 0
direcciones_entidades = 0
nacionalidades = 0

# Recorrer individuos
for individuo in individuos:

    alias_individuos += len(
        individuo.findall("INDIVIDUAL_ALIAS")
    )

    direcciones_individuos += len(
        individuo.findall("INDIVIDUAL_ADDRESS")
    )

    nacionalidades += len(
        individuo.findall("NATIONALITY/VALUE")
    )

# Recorrer entidades
for entidad in entidades:

    alias_entidades += len(
        entidad.findall("ENTITY_ALIAS")
    )

    direcciones_entidades += len(
        entidad.findall("ENTITY_ADDRESS")
    )

# Mostrar resultados
print("\nResumen de elementos anidados:")

print("Alias de individuos:", alias_individuos)
print("Alias de entidades:", alias_entidades)
print("Total de alias:", alias_individuos + alias_entidades)

print("Direcciones de individuos:", direcciones_individuos)
print("Direcciones de entidades:", direcciones_entidades)
print("Total de direcciones:",
      direcciones_individuos + direcciones_entidades)

print("Total de nacionalidades:", nacionalidades)

def perfilar_campo(registros, campo):

    ausentes = 0
    vacios = 0
    valores = []

    for registro in registros:

        elementos = registro.findall(campo)

        if not elementos:
            ausentes += 1

        for elemento in elementos:

            valor = (elemento.text or "").strip()

            if valor:
                valores.append(valor)
            else:
                vacios += 1

    duplicados = Counter(valores)

    repetidos = {
        valor: cantidad
        for valor, cantidad in duplicados.items()
        if cantidad > 1
    }

    print(f"\nCampo: {campo}")
    print("Registros sin el campo:", ausentes)
    print("Elementos vacíos:", vacios)
    print("Valores informados:", len(valores))
    print("Valores distintos:", len(duplicados))
    print("Valores distintos repetidos:", len(repetidos))


print("\n--- CALIDAD DE INDIVIDUOS ---")

for campo in [
    "DATAID",
    "FIRST_NAME",
    "SECOND_NAME",
    "THIRD_NAME",
    "FOURTH_NAME",
    "GENDER",
    "LISTED_ON",
    "NATIONALITY/VALUE",
    "INDIVIDUAL_ALIAS/ALIAS_NAME",
    "INDIVIDUAL_ADDRESS/COUNTRY"
]:
    perfilar_campo(individuos, campo)


print("\n--- CALIDAD DE ENTIDADES ---")

for campo in [
    "DATAID",
    "FIRST_NAME",
    "LISTED_ON",
    "ENTITY_ALIAS/ALIAS_NAME",
    "ENTITY_ADDRESS/COUNTRY"
]:
    perfilar_campo(entidades, campo)


# Verificar identificadores entre ambos grupos
print("\n--- IDENTIFICADORES ONU ---")

perfilar_campo(individuos + entidades, "DATAID")

def contar_sin_alias(registros, ruta):

    cantidad = 0

    for registro in registros:

        alias = registro.findall(ruta)

        validos = [
            elemento for elemento in alias
            if (elemento.text or "").strip()
        ]

        if not validos:
            cantidad += 1

    return cantidad


print("\n--- REGISTROS SIN ALIAS ---")

print("Individuos sin alias:",
      contar_sin_alias(
          individuos, "INDIVIDUAL_ALIAS/ALIAS_NAME"
      ))

print("Entidades sin alias:",
      contar_sin_alias(
          entidades, "ENTITY_ALIAS/ALIAS_NAME"
      ))


def perfilar_fechas(registros, ruta):

    validas = 0
    invalidas = 0
    vacias = 0

    for registro in registros:

        for elemento in registro.findall(ruta):

            fecha = (elemento.text or "").strip()

            if not fecha:
                vacias += 1
                continue

            try:
                datetime.strptime(fecha, "%Y-%m-%d")
                validas += 1

            except ValueError:
                invalidas += 1

    print(f"\nCampo: {ruta}")
    print("Fechas compatibles:", validas)
    print("Otros formatos o fechas inválidas:", invalidas)
    print("Fechas vacías:", vacias)


print("\n--- PERFILADO DE FECHAS ---")

perfilar_fechas(individuos + entidades, "LISTED_ON")

perfilar_fechas(
    individuos,
    "INDIVIDUAL_DATE_OF_BIRTH/DATE"
)

perfilar_fechas(
    individuos + entidades,
    "LAST_DAY_UPDATED/VALUE"
)