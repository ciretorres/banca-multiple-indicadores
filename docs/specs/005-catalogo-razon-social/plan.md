# Plan de implementación: Catálogo con Razón Social — V1

Spec: `docs/specs/005-catalogo-razon-social/spec.md` (aprobada).

## Resumen

El Catálogo pasa de 7 a 6 columnas: se quitan `Tipo` (col 6) y
`Fecha de Autorización` (col 7) y se añade `Razón Social` entre `Banco`
y `Categoría`. La Razón Social se lee del PDF de gob.mx *Sector 40*
(`entradas/sector40.pdf`, copia del PDF de
https://www.gob.mx/cms/uploads/attachment/file/1097072/sector40.pdf).
Se añade `banca_multiple/razon_social.py`, se carga en `main.py` y se pasa
hasta `escribir_catalogo`. Tests y documentación se actualizan. No se hace
`git commit` ni `git push`.

## Decisiones técnicas

1. **Catálogo de 6 columnas.** `ENC_CATALOGO` queda exactamente
   `["No.", "Clave CASFIM", "Banco", "Razón Social", "Categoría", "Estatus"]`.
   En `hojas/catalogo.py` se eliminan las escrituras de `tipo` (col 6) y
   `fecha_autorizacion` (col 7) y los imports `Alignment` y `FMT_FECHA`
   que quedan sin uso.
2. **Mapa de columnas en `hojas/catalogo.py`** (para `reg` en `universo`):

   | Col | Encabezado | Valor |
   |---|---|---|
   | 1 | No. | `reg["consecutivo"]` (número) |
   | 2 | Clave CASFIM | `reg["clave"]` |
   | 3 | Banco | `nombres.get(reg["clave"], reg["nombre"])` |
   | 4 | Razón Social | `razon_social.get(reg["clave"], ND)` |
   | 5 | Categoría | categoría de `datos_icap["bancos"][clave]["categoria"]`, `ND` si falta |
   | 6 | Estatus | `reg.get("estatus", "n.d.")` |

   Con `razon_social=None`, col 4 = `ND` para todos. Alineaciones: col 2
   centrada, col 3 a la izquierda en negrita, col 4 izquierda (texto
   largo), col 5 y col 6 centradas.
3. **Anchos, filtro y notas.** `anchos = {"A": 6, "B": 13, "C": 28, "D": 45, "E": 12, "F": 14}`;
   `auto_filter` (`A{FILA_ENC}:{get_column_letter(ncols)}{ultima}`) y el
   bloque de notas (`_notas(ws, ncols, ...)`) se recalculan solo con
   `ncols = len(ENC_CATALOGO)` (A:F). La nota del título pasa a mencionar
   que la Razón Social proviene del PDF de gob.mx (Sector 40).
   Se conserva `freeze_panes = f"C{FILA_DATOS}"`.
4. **`banca_multiple/razon_social.py`.** `leer_razon_social(ruta, claves: set[str]) -> dict[str, str]`:
   - Extrae el texto con `pypdf` (`PdfReader`, unión de `page.extract_text()`).
   - Para cada línea que empieza con `40-`, la clave se normaliza a
     `"040" + dígitos`.
   - La razón social es el texto entre la clave y el primer separador de
     dos o más espacios (`re.split(r"\s{2,}", rest, maxsplit=1)[0]`).
   - Para las claves sin separador (`040102`, `040103`, `040105`,
     `040109`, `040126`, `040171`, `040638`) se usa `RACIONES_ESPECIALES`
     con el valor exacto del anexo de la spec.
   - Devuelve `{clave: razón_social}` solo para las claves en `claves`;
     lanza `SystemExit` si falta alguna o la razón es vacía.
5. **Ruta del PDF.** `SECTOR40_PDF = "sector40.pdf"` en `config.py`
   (junto a `PDF_ICAP`); se resuelve como `dir_entradas / SECTOR40_PDF`
   y `main.py` lo incluye en la lista de faltantes.
6. **Cableado.** `escribir_xlsx(..., datos_icap=None, razon_social=None)`
   pasa `razon_social` a `escribir_catalogo`. `main.py` carga
   `razon_social = leer_razon_social(ruta_sector40, {reg["clave"] for reg in universo})`
   y lo pasa a `escribir_xlsx`; imprime
   `PDF de razones sociales: {nombre} · {N} claves`.
7. **Fixture.** `tests/fixtures/sector40_fixture.pdf` (copia del PDF de
   gob.mx) para `tests/test_razon_social.py`.

## Archivos a tocar

| Archivo | Cambio |
|---|---|
| `banca_multiple/config.py` | constante `SECTOR40_PDF = "sector40.pdf"` |
| `banca_multiple/estilos.py` | `ENC_CATALOGO` de 7 a 6 entradas |
| `banca_multiple/razon_social.py` | nuevo: `leer_razon_social` |
| `banca_multiple/hojas/catalogo.py` | `escribir_catalogo` recibe `razon_social`; 6 columnas; elimina `Tipo` y `Fecha de Autorización` |
| `banca_multiple/hojas/__init__.py` | `escribir_xlsx` recibe `razon_social` y lo pasa a `escribir_catalogo` |
| `banca_multiple/main.py` | cargar `razon_social` del PDF Sector 40 y pasarlo a `escribir_xlsx` |
| `tests/test_hojas.py`, `tests/test_validacion_libro.py` | asserts del catálogo de 6 columnas |
| `tests/test_razon_social.py`, `tests/fixtures/sector40_fixture.pdf` | tests del lector de razón social |
| `entradas/sector40.pdf` | copia del PDF de gob.mx (no versionado) |
| `entradas/README.md`, `README.md` | mencionar `sector40.pdf` y la Razón Social |

Sin cambios: `generar_banca_multiple.py`, `generar_vista_copilot.py`,
`banca_multiple/validacion_libro.py`, `scripts/comparar.py`, specs 001–004.

## Orden y dependencias

```
T001 línea base
T002 copiar entradas/sector40.pdf
T003/T004 razon_social (T004 requiere el fixture de T002)
T005 catálogo (estilos + catalogo + test_hojas)
T006 config + hojas/__init__ + main (requiere T003 y T005)
T007 test_validacion_libro
T008 README
T009 verificación global (requiere todo)
```

Tareas detalladas en `task.md`. Máximo 3 archivos por tarea.

## Fases y checkpoints

### Fase 0 — Línea base (T001)

Capturar referencia con el código actual (sin `entradas/sector40.pdf`).
**Checkpoint:** referencia en `/tmp/banca005/`.

### Fase 1 — Entrada `sector40.pdf` (T002)

Copia del PDF de gob.mx a `entradas/sector40.pdf` y mención en
`entradas/README.md`.
**Checkpoint:** `test -f entradas/sector40.pdf`; `pytest` y `pyflakes`
limpios sin cambios de código.

### Fase 2 — Razones sociales (T003–T004)

Módulo `razon_social.py` y tests con fixture.
**Checkpoint:** `pytest tests/test_razon_social.py -q` pasa.

### Fase 3 — Catálogo de 6 columnas (T005)

`estilos.py`, `hojas/catalogo.py`, `tests/test_hojas.py`.
**Checkpoint:** `pytest tests/test_hojas.py -q` pasa; `ENC_CATALOGO` de 6;
catálogo con `max_column == 6`.

### Fase 4 — Integración (T006–T007)

`config.py`, `hojas/__init__.py`, `main.py`, `tests/test_validacion_libro.py`.
**Checkpoint:** generación con `entradas/` completa termina con
`Validación general: OK`; `pytest` completo.

### Fase 5 — Documentación (T008)

`README.md`.
**Checkpoint:** `grep` de `sector40.pdf`, `razon_social.py` y
`Razón Social` en `README.md`.

### Fase 6 — Verificación global (T009)

`pytest`, `pyflakes`, corridas y `comparar.py` con diffs esperados.
**Checkpoint:** todos los diffs están dentro de la lista esperada.

## Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Parsing del PDF Sector 40 (texto extraído con espacios distintos) | Alto | reglas fijadas por la spec; fixture; `RACIONES_ESPECIALES`; tests |
| Columnas 7→6 desalinear encabezados, anchos, `auto_filter`, notas y `max_column` | Alto | todo derivado de `len(ENC_CATALOGO)`; tests de encabezados exactos y `max_column == 6` |
| Alguna clave del universo ausente del PDF → `SystemExit` y generación falla | Alto | el PDF Sector 40 debe cubrir el universo; verificar con corrida; test de claves faltantes |
| README/entradas/README desactualizados | Medio | T002 y T008 con grep de verificación |
| Diffs de `comparar.py` fuera de lo esperado | Medio | lista de diffs esperados en la sección Verificación; revisar cada diff |

## Verificación

```bash
.venv/bin/pytest
.venv/bin/pyflakes banca_multiple/ tests generar_banca_multiple.py generar_vista_copilot.py

.venv/bin/python generar_banca_multiple.py --out /tmp/banca005/bancos.xlsx > /tmp/banca005/salida2.txt
.venv/bin/python generar_vista_copilot.py --out /tmp/banca005/vista.xlsx > /tmp/banca005/vista_salida2.txt

.venv/bin/python scripts/comparar.py \
  --xlsx-a /tmp/banca005/referencia.xlsx --xlsx-b /tmp/banca005/bancos.xlsx \
  --stdout-a /tmp/banca005/salida1.txt --stdout-b /tmp/banca005/salida2.txt
```

En esta spec el exit 1 de `comparar.py` es esperado: se revisa cada diff y
debe quedar solo dentro de la lista de diffs esperados:

- **Catálogo**: `max_column` 7 → 6; encabezados de la fila 4 en D–F
  (`Razón Social` en col 4, `Categoría` en col 5, `Estatus` en col 6);
  celdas D–F recorridas una columna (col 4 pasa de categoría a razón social,
  col 5 de estatus a categoría, col 6 de tipo a estatus); columna G
  (fecha) desaparece; notas que abarcan A:H → A:F; anchos D–G → D:F;
  `auto_filter` `A4:G…` → `A4:F…`.
- **stdout**: nueva línea `PDF de razones sociales: sector40.pdf · N claves`.
- **Resto del libro**: idéntico salvo la hoja `Catálogo`.
- **Vista Copilot**: sin cambios.

## Tareas

Tareas detalladas en `task.md`.
