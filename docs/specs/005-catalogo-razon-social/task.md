# Tareas: Catálogo con Razón Social — V1

Spec: `docs/specs/005-catalogo-razon-social/spec.md` (aprobada).
Plan: `docs/specs/005-catalogo-razon-social/plan.md`.

Ejecutar en orden. No hacer `git commit` ni `git push`.

## Fase 0 — Línea base

- [x] T001 — Capturar la línea base con el código actual
  - Acceptance: con el código actual (sin `entradas/sector40.pdf`) existen
    `/tmp/banca005/referencia.xlsx`, `/tmp/banca005/bancos.xlsx` y
    `/tmp/banca005/salida1.txt`; la referencia no se regenera después.
  - Verify:
    ```bash
    mkdir -p /tmp/banca005
    .venv/bin/python generar_banca_multiple.py --out /tmp/banca005/bancos.xlsx > /tmp/banca005/salida1.txt
    cp /tmp/banca005/bancos.xlsx /tmp/banca005/referencia.xlsx
    ls -l /tmp/banca005/
    ```
  - Files: ninguno (solo salidas en `/tmp/banca005/`).

**Checkpoint Fase 0**

- [x] Línea base capturada en `/tmp/banca005/`.

## Fase 1 — Entrada `sector40.pdf`

- [x] T002 — Copiar `entradas/sector40.pdf` y actualizar `entradas/README.md`
  - Acceptance: `entradas/sector40.pdf` existe (copia del PDF de gob.mx,
    https://www.gob.mx/cms/uploads/attachment/file/1097072/sector40.pdf);
    `entradas/README.md` menciona `sector40.pdf` en la estructura esperada
    (descripción del PDF de gob.mx Sector 40).
  - Verify:
    ```bash
    test -f entradas/sector40.pdf
    grep -n 'sector40.pdf' entradas/README.md
    ```
  - Files: `entradas/sector40.pdf` (copiar), `entradas/README.md`.

**Checkpoint Fase 1**

- [x] `entradas/sector40.pdf` existe; `pytest` y `pyflakes` limpios.

## Fase 2 — Razones sociales (T003–T004)

- [x] T003 — Crear `banca_multiple/razon_social.py`
  - Acceptance: existe `banca_multiple/razon_social.py` con
    `leer_razon_social(ruta, claves: set[str]) -> dict[str, str]`; usa pypdf
    (`PdfReader`, unión de `extract_text()`); acepta líneas que empiezan con
    `40-`; normaliza la clave a `"040" + dígitos`; la razón social es el
    texto entre la clave y el primer separador de dos o más espacios
    (`re.split(r"\s{2,}", rest, maxsplit=1)[0]`); `RACIONES_ESPECIALES`
    contiene las 7 claves sin separador; devuelve solo las claves pedidas.
  - Verify:
    ```bash
    .venv/bin/pyflakes banca_multiple/razon_social.py
    .venv/bin/python -c "from banca_multiple.razon_social import RACIONES_ESPECIALES; assert len(RACIONES_ESPECIALES) == 7"
    ```
  - Files: `banca_multiple/razon_social.py`.

- [x] T004 — Tests del lector de razón social (fixture)
  - Acceptance: existe `tests/fixtures/sector40_fixture.pdf` (copia del
    PDF de gob.mx) y `tests/test_razon_social.py` cubre: claves leídas del
    PDF, normalización de claves (`40-002` → `040002`), excepciones de
    `RACIONES_ESPECIALES`, retorno solo de las claves pedidas, claves
    faltantes → `SystemExit`, razón social vacía → `SystemExit`.
  - Verify:
    ```bash
    .venv/bin/pytest tests/test_razon_social.py -q
    ```
  - Files: `tests/test_razon_social.py`, `tests/fixtures/sector40_fixture.pdf`.

**Checkpoint Fase 2**

- [x] `pytest tests/test_razon_social.py -q` pasa.

## Fase 3 — Catálogo de 6 columnas

- [x] T005 — `estilos.py`, `hojas/catalogo.py` y tests del catálogo
  - Acceptance: `ENC_CATALOGO` es exactamente
    `["No.", "Clave CASFIM", "Banco", "Razón Social", "Categoría", "Estatus"]`;
    `escribir_catalogo(wb, universo, nombres, bajas, datos_icap=None,
    razon_social=None)`; col 1 No. = `consecutivo`; col 2 = `clave`; col 3 =
    `nombres.get(reg["clave"], reg["nombre"])`; col 4 = razón social o `ND`;
    col 5 = categoría (`ND` si falta); col 6 = estatus (`n.d.` si falta);
    no hay col 7 ni escritura de tipo; `anchos = {"A": 6, "B": 13, "C": 28, "D": 45, "E": 12, "F": 14}`; `auto_filter` y notas cubren solo A:F; la nota del título menciona que la Razón Social proviene del PDF de gob.mx (Sector 40); se eliminan los imports `Alignment` y `FMT_FECHA` de `hojas/catalogo.py`; tests de `tests/test_hojas.py` actualizados (ENC_CATALOGO de 6, encabezados de la fila 4 en cols 1..6, `ws.max_column == 6`, col 4 = razón social o `ND`, col 5 = categoría (`I`/`n.d.`), col 6 = estado, sin col 7).
  - Verify:
    ```bash
    .venv/bin/pytest tests/test_hojas.py -q
    .venv/bin/pyflakes banca_multiple/estilos.py banca_multiple/hojas/catalogo.py tests/test_hojas.py
    ```
  - Files: `banca_multiple/estilos.py`, `banca_multiple/hojas/catalogo.py`, `tests/test_hojas.py`.

**Checkpoint Fase 3**

- [x] `pytest tests/test_hojas.py -q` pasa; catálogo con 6 columnas.

## Fase 4 — Integración

- [x] T006 — `config.py`, `hojas/__init__.py` y `main.py`: pasar `razon_social`
  - Acceptance: `config.py` define `SECTOR40_PDF = "sector40.pdf"`;
    `escribir_xlsx(..., datos_icap=None, razon_social=None)` pasa
    `razon_social` a `escribir_catalogo`; `main.py` resuelve
    `ruta_sector40 = dir_entradas / SECTOR40_PDF`, la incluye en la lista de
    faltantes, carga
    `razon_social = leer_razon_social(ruta_sector40, {reg["clave"] for reg in universo})`
    y lo pasa a `escribir_xlsx`; imprime
    `PDF de razones sociales: {nombre} · {N} claves`.
  - Verify:
    ```bash
    .venv/bin/pyflakes banca_multiple/config.py banca_multiple/hojas/__init__.py banca_multiple/main.py
    .venv/bin/pytest -q
    ```
  - Files: `banca_multiple/config.py`, `banca_multiple/hojas/__init__.py`, `banca_multiple/main.py`.

- [x] T007 — Tests de `tests/test_validacion_libro.py`
  - Acceptance: los encabezados del Catálogo en la fila 4 son `ENC_CATALOGO` en el rango 1..6 (sin col 7).
  - Verify:
    ```bash
    .venv/bin/pytest tests/test_validacion_libro.py -q
    ```
  - Files: `tests/test_validacion_libro.py`.

**Checkpoint Fase 4**

- [x] Generación con `entradas/` completa termina con `Validación general: OK`;
      `pytest` completo pasa.

## Fase 5 — Documentación

- [x] T008 — `README.md`
  - Acceptance: README describe el Catálogo con 6 columnas (No., Clave CASFIM,
    Banco, Razón Social, Categoría, Estatus) y su fuente (PDF de gob.mx
    Sector 40); su árbol menciona `entradas/sector40.pdf` y
    `banca_multiple/razon_social.py`.
  - Verify:
    ```bash
    grep -n 'sector40.pdf' README.md
    grep -n 'razon_social.py' README.md
    grep -n 'Razón Social' README.md
    ```
  - Files: `README.md`.

**Checkpoint Fase 5**

- [x] `grep` encuentra `sector40.pdf`, `razon_social.py` y `Razón Social`.

## Fase 6 — Verificación global

- [x] T009 — Verificación global
  - Acceptance: `pytest` pasa y `pyflakes` limpio; corridas principal y de
    vista sin errores; `comparar.py` (xlsx + stdout) muestra solo los diffs
    esperados: Catálogo (`max_column` 7→6; encabezados y celdas D–F
    recorridas una columna; columna G (fecha) desaparece; notas que
    abarcan A:H → A:F; anchos D–G → D:F; `auto_filter` A4:G→A4:F); col 4
    del Catálogo con las razones sociales; stdout con
    `PDF de razones sociales: ...`; el resto idéntico salvo `README.md`.
    Sin commit ni push.
  - Verify:
    ```bash
    .venv/bin/pytest
    .venv/bin/pyflakes banca_multiple/ tests generar_banca_multiple.py generar_vista_copilot.py
    .venv/bin/python generar_banca_multiple.py --out /tmp/banca005/bancos.xlsx > /tmp/banca005/salida2.txt
    .venv/bin/python generar_vista_copilot.py --out /tmp/banca005/vista.xlsx > /tmp/banca005/vista_salida2.txt
    .venv/bin/python scripts/comparar.py \
      --xlsx-a /tmp/banca005/referencia.xlsx --xlsx-b /tmp/banca005/bancos.xlsx \
      --stdout-a /tmp/banca005/salida1.txt --stdout-b /tmp/banca005/salida2.txt
    ```
  - Files: ninguno (solo lectura de salidas; revisar cada diff).

**Checkpoint Fase 6**

- [x] Solo los diffs listados en el plan § "Verificación" aparecen.
