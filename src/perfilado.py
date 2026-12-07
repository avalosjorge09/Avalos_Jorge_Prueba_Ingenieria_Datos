import xml.etree.ElementTree as ET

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