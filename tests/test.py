import unittest
import xml.etree.ElementTree as ET

from datetime import date

from src.transformacion import (
    limpiar_texto,
    unir_nombres,
    normalizar_nombre,
    homologar_tipo,
    convertir_fecha,
    transformar_sujeto_onu,
    transformar_sujeto_ofac,
    validar_sujeto,
    transformar_sujetos
)


class TestTransformacion(unittest.TestCase):

    # ==========================================
    # LIMPIEZA Y NORMALIZACION
    # ==========================================

    def test_limpiar_texto(self):

        resultado = limpiar_texto("  Juan    Carlos  ")

        self.assertEqual(resultado, "Juan Carlos")


    def test_limpiar_texto_vacio(self):

        resultado = limpiar_texto("    ")

        self.assertIsNone(resultado)


    def test_limpiar_texto_nulo(self):

        resultado = limpiar_texto(None)

        self.assertIsNone(resultado)


    def test_unir_nombres(self):

        resultado = unir_nombres(
            "Juan",
            None,
            "Carlos",
            ""
        )

        self.assertEqual(resultado, "Juan Carlos")


    def test_normalizar_nombre(self):

        resultado = normalizar_nombre("  Juan Carlos  ")

        self.assertEqual(resultado, "JUAN CARLOS")


    # ==========================================
    # HOMOLOGACION DE TIPOS
    # ==========================================

    def test_homologar_tipo(self):

        self.assertEqual(
            homologar_tipo("Individual"),
            "INDIVIDUO"
        )

        self.assertEqual(
            homologar_tipo("Entity"),
            "ENTIDAD"
        )

        self.assertEqual(
            homologar_tipo("Vessel"),
            "EMBARCACION"
        )

        self.assertEqual(
            homologar_tipo("Aircraft"),
            "AERONAVE"
        )


    # ==========================================
    # CONVERSION DE FECHAS
    # ==========================================

    def test_fecha_valida(self):

        resultado = convertir_fecha("2020-05-15")

        self.assertEqual(resultado, date(2020, 5, 15))


    def test_fecha_textual(self):

        resultado = convertir_fecha("15 May 2020")

        self.assertEqual(resultado, date(2020, 5, 15))


    def test_fecha_invalida(self):

        resultado = convertir_fecha("2020-13-40")

        self.assertIsNone(resultado)


    def test_fecha_nula(self):

        resultado = convertir_fecha(None)

        self.assertIsNone(resultado)


    # ==========================================
    # TRANSFORMACION ONU
    # ==========================================

    def test_transformar_individuo_onu(self):

        registro = ET.fromstring("""
            <INDIVIDUAL>
                <DATAID>1001</DATAID>
                <FIRST_NAME>Juan</FIRST_NAME>
                <SECOND_NAME>Carlos</SECOND_NAME>
                <THIRD_NAME>Perez</THIRD_NAME>
                <LISTED_ON>2020-05-15</LISTED_ON>
            </INDIVIDUAL>
        """)

        resultado = transformar_sujeto_onu(
            registro,
            "INDIVIDUAL"
        )

        self.assertEqual(resultado["fuente"], "ONU")

        self.assertEqual(resultado["id_origen"], "1001")

        self.assertEqual(
            resultado["tipo_sujeto"],
            "INDIVIDUO"
        )

        self.assertEqual(
            resultado["nombre_completo"],
            "JUAN CARLOS PEREZ"
        )

        self.assertEqual(
            resultado["fecha_inclusion"],
            date(2020, 5, 15)
        )


    # ==========================================
    # TRANSFORMACION OFAC
    # ==========================================

    def test_transformar_individuo_ofac(self):

        registro = ET.fromstring("""
            <sdnEntry>
                <uid>2001</uid>
                <firstName>John</firstName>
                <lastName>Smith</lastName>
                <sdnType>Individual</sdnType>
            </sdnEntry>
        """)

        resultado = transformar_sujeto_ofac(registro)

        self.assertEqual(resultado["fuente"], "OFAC")

        self.assertEqual(resultado["id_origen"], "2001")

        self.assertEqual(
            resultado["tipo_sujeto"],
            "INDIVIDUO"
        )

        self.assertEqual(
            resultado["nombre_completo"],
            "JOHN SMITH"
        )

        self.assertEqual(
            resultado["apellido"],
            "Smith"
        )


    def test_transformar_entidad_ofac(self):

        registro = ET.fromstring("""
            <sdnEntry>
                <uid>2002</uid>
                <lastName>Empresa de Prueba</lastName>
                <sdnType>Entity</sdnType>
            </sdnEntry>
        """)

        resultado = transformar_sujeto_ofac(registro)

        self.assertEqual(
            resultado["tipo_sujeto"],
            "ENTIDAD"
        )

        self.assertEqual(
            resultado["nombre_completo"],
            "EMPRESA DE PRUEBA"
        )

        self.assertIsNone(resultado["apellido"])


    # ==========================================
    # VALIDACION DE REGISTROS
    # ==========================================

    def test_validar_sujeto_correcto(self):

        sujeto = {
            "id_origen": "1001",
            "nombre_completo": "JUAN PEREZ",
            "tipo_sujeto": "INDIVIDUO"
        }

        resultado = validar_sujeto(sujeto)

        self.assertIsNone(resultado)


    def test_validar_sujeto_sin_identificador(self):

        sujeto = {
            "id_origen": None,
            "nombre_completo": "JUAN PEREZ",
            "tipo_sujeto": "INDIVIDUO"
        }

        resultado = validar_sujeto(sujeto)

        self.assertEqual(
            resultado,
            "Identificador ausente"
        )


    def test_validar_sujeto_sin_nombre(self):

        sujeto = {
            "id_origen": "1001",
            "nombre_completo": None,
            "tipo_sujeto": "INDIVIDUO"
        }

        resultado = validar_sujeto(sujeto)

        self.assertEqual(
            resultado,
            "Nombre ausente"
        )


    def test_validar_tipo_invalido(self):

        sujeto = {
            "id_origen": "1001",
            "nombre_completo": "JUAN PEREZ",
            "tipo_sujeto": "DESCONOCIDO"
        }

        resultado = validar_sujeto(sujeto)

        self.assertEqual(
            resultado,
            "Tipo de sujeto no reconocido"
        )


    # ==========================================
    # DEDUPLICACION
    # ==========================================

    def test_detectar_duplicados(self):

        registro = ET.fromstring("""
            <INDIVIDUAL>
                <DATAID>1001</DATAID>
                <FIRST_NAME>Juan</FIRST_NAME>
                <SECOND_NAME>Perez</SECOND_NAME>
            </INDIVIDUAL>
        """)

        individuos = [registro, registro]

        validos, rechazados = transformar_sujetos(
            individuos,
            [],
            []
        )

        self.assertEqual(len(validos), 1)

        self.assertEqual(len(rechazados), 1)

        self.assertEqual(
            rechazados[0]["motivo"],
            "Registro principal duplicado"
        )


    # ==========================================
    # CONCILIACION DE REGISTROS
    # ==========================================

    def test_conciliacion(self):

        registro_valido = ET.fromstring("""
            <INDIVIDUAL>
                <DATAID>1001</DATAID>
                <FIRST_NAME>Juan Perez</FIRST_NAME>
            </INDIVIDUAL>
        """)

        registro_invalido = ET.fromstring("""
            <INDIVIDUAL>
                <FIRST_NAME>Pedro Lopez</FIRST_NAME>
            </INDIVIDUAL>
        """)

        individuos = [
            registro_valido,
            registro_invalido,
            registro_valido
        ]

        total_entrada = len(individuos)

        validos, rechazados = transformar_sujetos(
            individuos,
            [],
            []
        )

        self.assertEqual(len(validos), 1)

        self.assertEqual(len(rechazados), 2)

        self.assertEqual(
            total_entrada,
            len(validos) + len(rechazados)
        )


if __name__ == "__main__":

    unittest.main()