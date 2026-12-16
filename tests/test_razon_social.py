"""Pruebas de la lectura de razones sociales del PDF Sector 40."""

from pathlib import Path

import pytest

import banca_multiple.razon_social as razon_social
from banca_multiple.razon_social import RACIONES_ESPECIALES, _clave_y_resto, leer_razon_social

FIXTURE = Path(__file__).parent / "fixtures" / "sector40_fixture.pdf"

LINEA_EJEMPLO = (
    "40-002 Banco Nacional de México, S.A., Integrante del Grupo Financiero Banamex"
    "  BANAMEX En Operación 06/06/2005"
)


def test_claves_leidas_del_pdf():
    resultado = leer_razon_social(FIXTURE, {"040002"})

    assert resultado == {
        "040002": "Banco Nacional de México, S.A., Integrante del Grupo Financiero Banamex"
    }


def test_normaliza_la_clave_del_formato_del_pdf():
    par = _clave_y_resto(LINEA_EJEMPLO)

    assert par is not None
    clave, resto = par
    assert clave == "040002"
    assert resto.startswith("Banco Nacional de México, S.A., Integrante del Grupo Financiero Banamex")


def test_excepciones_de_raciones_especiales():
    assert set(RACIONES_ESPECIALES) == {
        "040102", "040103", "040105", "040109", "040126", "040171", "040638",
    }
    for clave, razon in RACIONES_ESPECIALES.items():
        resultado = leer_razon_social(FIXTURE, {clave})

        assert resultado == {clave: razon}


def test_devuelve_solo_las_claves_pedidas():
    resultado = leer_razon_social(FIXTURE, {"040002", "040012"})

    assert set(resultado) == {"040002", "040012"}
    assert "040002" in resultado
    assert "040012" in resultado


def test_claves_faltantes_lanzan_systemexit():
    with pytest.raises(SystemExit):
        leer_razon_social(FIXTURE, {"040999"})


def test_razon_social_vacia_lanza_systemexit(monkeypatch):
    def _texto(ruta):
        return "40-002\n40-003 Foo Bar  SHORT En Operación"

    monkeypatch.setattr(razon_social, "_extraer_texto", _texto)

    with pytest.raises(SystemExit):
        razon_social.leer_razon_social(FIXTURE, {"040002"})


def test_pdf_inexistente_lanza_systemexit(tmp_path):
    with pytest.raises(SystemExit):
        leer_razon_social(tmp_path / "no-existe.pdf", {"040002"})
