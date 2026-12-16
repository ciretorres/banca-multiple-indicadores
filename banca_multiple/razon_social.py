"""Lectura de razones sociales del PDF Sector 40 de gob.mx."""

from __future__ import annotations

import re
from pathlib import Path

from pypdf import PdfReader

# Razones sociales de las claves cuyo texto no se separa en
# "razón social <2 espacios> Nombre Corto" (ver anexo de la spec).
RACIONES_ESPECIALES = {
    "040102": "Accendo Banco, S.A., Institución de Banca Múltiple",
    "040103": "American Express Bank (México), S.A., Institución de Banca Múltiple",
    "040105": (
        "Banco Santander de Negocios México, S.A., Institución de Banca Múltiple, "
        "Grupo Financiero Santander México, S.A. de C.V."
    ),
    "040109": "BNP (México), S.A., Institución de Banca Múltiple",
    "040126": (
        "Banco Credit Suisse (México), S.A., Institución de Banca Múltiple, "
        "Grupo Financiero Credit Suisse (México)"
    ),
    "040171": "Banco Plata S.A., Institución de Banca Múltiple",
    "040638": "Nubank, S.A., Institución de Banca Múltiple",
}

_RE_CLAVE = re.compile(r"^(40-\d+)(?:\s+(.*))?$")
_RE_SEPARADOR = re.compile(r"\s{2,}")


def _extraer_texto(ruta: Path) -> str:
    lector = PdfReader(str(ruta))
    return "\n".join((pagina.extract_text() or "") for pagina in lector.pages)


def _clave_y_resto(linea: str) -> tuple[str, str] | None:
    """Clave normalizada (``040002``) y resto de la línea."""
    m = _RE_CLAVE.match(linea.strip())
    if not m:
        return None
    clave = "040" + m.group(1)[3:]
    return clave, (m.group(2) or "").strip()


def _razon_social(clave: str, resto: str) -> str:
    if clave in RACIONES_ESPECIALES:
        return RACIONES_ESPECIALES[clave]
    partes = _RE_SEPARADOR.split(resto, maxsplit=1)
    if len(partes) < 2:
        return ""
    return partes[0]


def _razones(texto: str) -> dict[str, str]:
    """Razones sociales indexadas por clave normalizada."""
    razones: dict[str, str] = {}
    for linea in texto.splitlines():
        par = _clave_y_resto(linea)
        if par is None:
            continue
        clave, resto = par
        razones[clave] = _razon_social(clave, resto)
    return razones


def leer_razon_social(ruta, claves: set[str]) -> dict[str, str]:
    """Devuelve ``{clave: razón_social}`` solo para las claves pedidas."""
    ruta = Path(ruta)
    if not ruta.is_file():
        raise SystemExit(f"No existe el PDF de razones sociales: {ruta}")
    texto = _extraer_texto(ruta)
    razones = _razones(texto)
    faltantes = sorted(claves - razones.keys())
    if faltantes:
        raise SystemExit(
            f"Faltan claves en el PDF Sector 40: {', '.join(faltantes)}"
        )
    resultado: dict[str, str] = {}
    for clave in claves:
        razon = razones[clave]
        if not razon:
            raise SystemExit(
                f"La razón social de {clave} está vacía en el PDF Sector 40."
            )
        resultado[clave] = razon
    return resultado
