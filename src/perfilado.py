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