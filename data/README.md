# Datos

## Procedencia

Dataset creado por el docente del curso con fines de análisis, según su indicación. El criterio con el que se asignó la etiqueta de tono no está documentado.

Los datos se usan aquí únicamente con fines educativos y de portafolio.

## Archivos

| Archivo | Contenido | Origen |
|---|---|---|
| `noticias_con_tono.xlsx` | 999 noticias con etiqueta (`Tono General`) | Original |
| `noticias_sin_tono.xlsx` | 999 noticias sin etiqueta | Original |
| `noticias_etiquetadas_limpio.csv` | 991 noticias etiquetadas, ya limpias | Generado por `src/limpiar_datos.py` |
| `train.csv` | 792 noticias (80%) | Generado por `src/dividir_datos.py` |
| `test.csv` | 199 noticias (20%) | Generado por `src/dividir_datos.py` |

## Columnas

`NoticiaID`, `Medio`, `Tipo de Medio`, `País`, `Título`, `Cuerpo` y, en el set etiquetado, `Tono General` (`Positivo`, `Neutro`, `Negativo`).

## Limpieza aplicada al set etiquetado

- 1 fila eliminada por columnas desplazadas (`Tono General` valía `"1"`).
- 2 filas eliminadas por `Cuerpo` vacío.
- Etiquetas normalizadas a mayúscula inicial (`neutro` → `Neutro`).
- 5 filas eliminadas por título duplicado.

Resultado: 999 → 991 noticias (394 Positivo, 319 Neutro, 278 Negativo).

## Nota

`noticias_sin_tono.xlsx` no se ha usado todavía en los experimentos, porque no tiene etiquetas con las que evaluar.