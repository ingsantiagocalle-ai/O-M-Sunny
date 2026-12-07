# Reporte de interrupciones de red y efectividad del respaldo

Regenera `reportes/interrupciones-sunny-*.html` desde telemetría cruda de Metrum.
Credenciales solo por entorno: `METRUM_API_URL`, `METRUM_USERNAME`, `METRUM_PASSWORD`.

Ejecutar en una carpeta de trabajo (los JSON intermedios no se versionan):

1. `step1.py` – lista dispositivos y arma `sites.json` (gateway → medidor de red, inversores).
2. `step2.py` – eventos `po`/`pr` y cobertura diaria de los medidores de red.
3. `step3.py` – telemetría de inversores (red, EPS, SOC, estado) de las casas 1000–1052.
4. `analyze.py` → `final.py` → `agg.py` – empareja cortes y clasifica el respaldo.
5. `build.py` – inserta los datos en `template.html` y escribe el HTML.

El rango de fechas está fijado en los scripts (1-jun a 7-dic 2026); ajústelo en `S`/`E`.
