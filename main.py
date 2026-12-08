from src.extraccion import extraer_onu, extraer_ofac

def main():
    try:

        print("Inicio proceso ETL\n")

        individuos, entidades = extraer_onu()

        print("extracion ONU exitosa")
        print("Individuos: ", len(individuos))
        print("Entidades: ", len(entidades))

        registros = extraer_ofac()

        print("\nExtracion OFAC exitosa")
        print("Registros OFAC: ", len(registros))

        total = (len(individuos) + len(entidades) + len(registros))

        print("\n Total extraccion: ", total)

    except Exception as error:

        print("Error en el proceso: ", error)
        raise

if __name__ == "__main__":
    main()