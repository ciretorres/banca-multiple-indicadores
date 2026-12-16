# Spec: Catálogo con Razón Social — V1

Extensión de la spec 004. El Catálogo pasa de 7 a 6 columnas: se
quitan **Tipo** y **Fecha de Autorización** y se añade **Razón Social**
entre **Banco** y **Categoría**. La Razón Social se lee directamente del
PDF de gob.mx *Sector 40* (copiado en `entradas/sector40.pdf`).

## Objective

1. **Catálogo de 6 columnas.** Columnas finales: `No.`, `Clave CASFIM`,
   `Banco`, `Razón Social`, `Categoría`, `Estatus`. Se elimina `Tipo`
   (col 6) y `Fecha de Autorización` (col 7); la Razón Social ocupa la
   col 4 y la Categoría pasa a la col 5; el Estatus a la col 6.

2. **Fuente de la Razón Social.** El PDF de gob.mx *Sector 40*
   (https://www.gob.mx/cms/uploads/attachment/file/1097072/sector40.pdf)
   contiene una tabla con columnas `Clave | Razón Social | Nombre Corto |
   Estatus | Fecha de Actualización` y claves con formato `40-002`.
   Acción de datos:

   - Copiar el PDF a `entradas/sector40.pdf`.

   La lectura del PDF forma parte del generador (ver Code Style).

3. **Cambios de código** (rutas y líneas aproximadas; detalle en Project
   Structure y Code Style): `banca_multiple/estilos.py`,
   `banca_multiple/hojas/catalogo.py`,
   `banca_multiple/razon_social.py`, `banca_multiple/config.py`,
   `banca_multiple/hojas/__init__.py` y `banca_multiple/main.py`.
   `validacion_libro.py` no cambia (ya valida los encabezados contra
   `ENC_CATALOGO`). Tests y README se actualizan.

## Tech Stack

- Python ≥ 3.11, `openpyxl` ≥ 3.1 y < 4, `pypdf`, `pytest` y `pyflakes`.
  Sin dependencias nuevas.

## Commands

- Generar el libro principal: `.venv/bin/python generar_banca_multiple.py`
- Generar con otra ruta: `.venv/bin/python generar_banca_multiple.py --out RUTA`
- Wrapper equivalente: `python -m banca_multiple`
- Ayuda: `.venv/bin/python generar_banca_multiple.py --help`
- Pruebas: `.venv/bin/pytest`
- Lint: `.venv/bin/pyflakes banca_multiple/ tests generar_banca_multiple.py generar_vista_copilot.py`
- Comparar: `.venv/bin/python scripts/comparar.py --xlsx-a A --xlsx-b B`
  (opcionalmente `--stdout-a`/`--stdout-b`, con ambas corridas en la misma ruta).

## Project Structure

```
generar_banca_multiple.py        # sin cambios
generar_vista_copilot.py         # sin cambios
banca_multiple/
  config.py                      # editar: constante SECTOR40_PDF
  estilos.py                     # editar: ENC_CATALOGO (6 columnas)
  razon_social.py                # nuevo: leer_razon_social (PDF Sector 40)
  hojas/__init__.py              # editar: pasar razon_social a escribir_catalogo
  hojas/catalogo.py              # editar: recibir razon_social; 6 columnas
  main.py                        # editar: cargar razon_social y pasarlo
  validacion_libro.py            # sin cambios (usa ENC_CATALOGO)
entradas/
  sector40.pdf                   # copia del PDF de gob.mx (no versionado)
  README.md                      # actualizar: mencionar sector40.pdf
tests/
  test_hojas.py, test_validacion_libro.py    # editar
  test_razon_social.py                      # nuevo (lectura del PDF)
README.md                        # editar: descripción del Catálogo y árbol
docs/specs/005-catalogo-razon-social/
  spec.md                        # este ciclo (plan.md y task.md tras aprobación)
```

Archivos a tocar:

| Archivo | Cambio |
|---|---|
| `banca_multiple/estilos.py` | `ENC_CATALOGO` pasa de 7 a 6 entradas (líneas ~31–34). |
| `banca_multiple/hojas/catalogo.py` | `escribir_catalogo` recibe `razon_social`; se eliminan `Tipo` y `Fecha de Autorización`; anchos/notas/título ajustados (líneas ~33–80). |
| `banca_multiple/config.py` | Constante de ruta `SECTOR40_PDF` (cerca de `PDF_ICAP`, línea ~21). |
| `banca_multiple/razon_social.py` | Nuevo: `leer_razon_social(ruta, claves)`. |
| `banca_multiple/hojas/__init__.py` | `escribir_xlsx` recibe `razon_social` y lo pasa a `escribir_catalogo` (líneas ~18–32). |
| `banca_multiple/main.py` | Cargar `razon_social` y pasarlo a `escribir_xlsx`; el PDF pasa a la lista de faltantes (~líneas 121–131; llamada ~172–174). |
| `tests/test_hojas.py` | Assert de `ENC_CATALOGO` y rango de columnas del Catálogo. |
| `tests/test_validacion_libro.py` | Encabezados del Catálogo (rango 1..6). |
| `tests/test_razon_social.py` | Tests de la lectura del PDF Sector 40. |
| `README.md` | Descripción del Catálogo (6 columnas) y árbol (mencionar `entradas/sector40.pdf`). |
| `entradas/README.md` | Mencionar `sector40.pdf` en la estructura esperada. |

## Code Style

- Español; configuración central en `config.py`, módulos pequeños por
  responsabilidad, docstrings solo cuando aportan y `ND = "n.d."`.
- `ENC_CATALOGO` queda exactamente:

  ```python
  ENC_CATALOGO = ["No.", "Clave CASFIM", "Banco", "Razón Social", "Categoría", "Estatus"]
  ```

- Firma de `escribir_catalogo`:

  ```python
  def escribir_catalogo(wb, universo, nombres, bajas, datos_icap=None,
                         razon_social=None) -> None:
  ```

- Mapeo de columnas en `hojas/catalogo.py` (para `reg` en `universo`):

  | Col | Encabezado | Valor |
  |---|---|---|
  | 1 | No. | `reg["consecutivo"]` (número) |
  | 2 | Clave CASFIM | `reg["clave"]` |
  | 3 | Banco | `nombres.get(reg["clave"], reg["nombre"])` |
  | 4 | Razón Social | `razon_social.get(reg["clave"], ND)` |
  | 5 | Categoría | categoría de `datos_icap["bancos"][clave]["categoria"]`, `ND` si falta |
  | 6 | Estatus | `reg.get("estatus", "n.d.")` |

  Con `razon_social=None` la col 4 muestra `ND` para todos.

- Se eliminan las escrituras de `tipo` (col 6) y `fecha_autorizacion`
  (col 7) en `hojas/catalogo.py` (bloque ~líneas 59–66) y los imports
  `Alignment` y `FMT_FECHA` que quedan sin uso.
- Se ajustan los anchos de columna a seis (A–F) con
  `anchos = {"A": 6, "B": 13, "C": 28, "D": 45, "E": 12, "F": 14}`,
  `auto_filter`
  (`ref = f"A{FILA_ENC}:{get_column_letter(ncols)}{ultima}"` se recalcula
  solo con `ncols = len(ENC_CATALOGO)`), el bloque de notas (vía
  `_notas(ws, ncols, ...)`) y la nota del título para mencionar que la
  Razón Social proviene del PDF de gob.mx (Sector 40). Se conserva
  `freeze_panes = f"C{FILA_DATOS}"`.
- `banca_multiple/razon_social.py`:

  ```python
  def leer_razon_social(ruta, claves: set[str]) -> dict[str, str]:
  ```

  - Extrae el texto del PDF con `pypdf` (`PdfReader(ruta)`, unión de
    `page.extract_text()` de todas las páginas).
  - Para cada línea que empieza con `40-`, normaliza la clave a
    formato del universo (`040002`): `clave = "040" + dígitos`.
  - La razón social es el texto entre el clave y el primer separador de
    dos o más espacios (`re.split(r"\s{2,}", rest, maxsplit=1)[0]`).
  - Para las filas donde no hay separador (claves `040102`,
    `040103`, `040105`, `040109`, `040126`, `040171`, `040638`) se
    usa un diccionario de excepciones `RACIONES_ESPECIALES` con el
    valor exacto (ver Anexo).
  - Devuelve `{clave: razón_social}` solo para las claves en `claves`;
    si falta alguna, lanza `SystemExit` (convención del repo, p. ej.
    `pdf_icap.py`).
- Firma de `escribir_xlsx`: recibe `razon_social: dict[str, str] | None = None`
  al final.
- Constante de ruta, junto a `PDF_ICAP` (línea ~21 de `config.py`):

  ```python
  SECTOR40_PDF = "sector40.pdf"
  ```

  Se resuelve como `dir_entradas / SECTOR40_PDF` (mismo patrón que
  `PDF_ICAP`).

## Anexo: excepciones de parsing del PDF Sector 40

Claves y razón social para las filas donde el texto no separa razón y
Nombre Corto (el resto de filas ya se parsean con el separador de dos
espacios):

| Clave | Razón social |
|---|---|
| `040102` | Accendo Banco, S.A., Institución de Banca Múltiple |
| `040103` | American Express Bank (México), S.A., Institución de Banca Múltiple |
| `040105` | Banco Santander de Negocios México, S.A., Institución de Banca Múltiple, Grupo Financiero Santander México, S.A. de C.V. |
| `040109` | BNP (México), S.A., Institución de Banca Múltiple |
| `040126` | Banco Credit Suisse (México), S.A., Institución de Banca Múltiple, Grupo Financiero Credit Suisse (México) |
| `040171` | Banco Plata S.A., Institución de Banca Múltiple |
| `040638` | Nubank, S.A., Institución de Banca Múltiple |

## Testing Strategy

- `pytest` sobre `tests/` y `pyflakes` sobre los archivos tocados.
- `test_hojas.py`: `ENC_CATALOGO` con las 6 entradas en el orden dado;
  encabezados de la fila 4 en cols 1..6; `ws.max_column == 6`; col 4 =
  razón social (o `ND` si falta), col 5 = categoría (`I`/`n.d.`) y col 6
  = estado; sin col 7.
- `test_validacion_libro.py`: encabezados del Catálogo = `ENC_CATALOGO`
  en el rango 1..6.
- `test_razon_social.py` (nuevo): uso de un PDF fixture (p. ej.
  `tests/fixtures/sector40_fixture.pdf`) con las filas representativas
  (incluidas las de las excepciones); normalización de claves; claves
  faltantes → error; razón social vacía → error.
- Verificación de libro: `pytest`, `pyflakes` y `comparar.py` con solo
  los diffs esperados (catálogo: columnas D–F, notas y anchos; resto
  idéntico salvo `README.md`).

## Boundaries

- **Always:** derivar anchos, `auto_filter`, notas y rango de columnas
  de `len(ENC_CATALOGO)`; usar `ND = "n.d."` para la Razón Social y la
  Categoría cuando falten; ejecutar `pytest` y `pyflakes` antes de
  dar por cerrado; documentar cualquier diferencia del libro con
  `comparar.py`.
- **Ask first:** valores exactos de anchos de columna (A–F); otros
  usos de la Razón Social (p. ej., en otras hojas).
- **Never:** inventar razones sociales (la fuente es el PDF de gob.mx
  Sector 40); tocar las specs 001–003; editar el CSV del tablero;
  hacer `git commit` ni `git push`.

## Success Criteria

- `ENC_CATALOGO` tiene exactamente las 6 entradas en el orden:
  `No.`, `Clave CASFIM`, `Banco`, `Razón Social`, `Categoría`, `Estatus`.
- `entradas/sector40.pdf` existe (copiado del PDF de gob.mx).
- El Catálogo tiene exactamente 6 columnas con esos encabezados; no hay
  `Tipo` ni `Fecha de Autorización`; la col 4 muestra la razón social
  de cada banco (leída del PDF) y `n.d.` si falta.
- `validacion_libro` sigue validando sin cambios y pasa con el libro
  generado; `pytest` y `pyflakes` limpios.
- `README.md` describe el Catálogo con 6 columnas y su fuente (PDF de
  gob.mx Sector 40), y su árbol menciona `entradas/sector40.pdf`.
- `entradas/README.md` menciona `sector40.pdf`.

## Out of Scope (Deferred)

- Versionar `entradas/sector40.pdf`.
- Usar la Razón Social en otras hojas (Datos Fuente, Indicadores, vista
  Copilot).
- Cambios de semáforos, umbrales ni reglas de validación.

## Open Questions

Ninguna.
