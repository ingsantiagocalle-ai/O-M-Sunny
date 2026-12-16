# Manual de usuario ACCESO (Metrum) v1.1 — resumen operativo

Resumen propio (no reproducción) del manual del panel de monitoreo, abril de 2026, 43 páginas. El manual está protegido por
derechos de autor y no se almacena aquí. ACCESO es el whitelabel de ThingsBoard descrito en SKILL.md (A.1–A.13).

## Estructura

- Dos paneles: **Reporte de Energías** (comercial/facturación) y **Panel de Monitoreo** (confiabilidad y soporte).
- Jerarquía: Resumen → Departamento → Ciudad → Sector → **Punto de servicio (= Gateway)** → Dispositivo.
- Punto de servicio = 1 inversor + 2 medidores (Medidor Red, Medidor Solar), todos asociados a un único Gateway
  **PULSAR IN1043-4V** (o similar), que también habilita la comunicación con las plataformas de cada fabricante (Livoltek,
  Deye). Definición oficial de los medidores en `arquitectura-electrica-sunny.md` §2.
- Vista de punto de servicio: identificadores, geolocalización, dispositivos antiguos (se conserva su telemetría por un
  tiempo y se pueden reasociar), tabla de RPC, estado del servicio ON/OFF del cliente y de la red de referencia, histórico de
  alarmas y gráficos (potencia activa exportada del inversor, SOC, potencia importada del medidor solar, importada y
  exportada del medidor de red).

## Frecuencias y reglas de datos

| Dato | Regla |
|---|---|
| Reporte de estado de medidores e inversores | Cada **15 min**, aunque el estado no cambie |
| Reporte de estado del Gateway | Solo **cuando cambia** |
| Instantáneas de medidores | Cada ~15 min (voltaje, corriente, potencias activa y reactiva, energías) |
| Cierre diario | Medición de las **00:00**; el rango consultado debe incluir un minuto extra al final para capturar el 00:00 del último día |
| Recuperación de lecturas | Posible hasta **90 días** atrás: perfil de carga o cierre diario, por medidor o grupo, vía solicitud RPC; el estado se sigue en la «Tabla de RPC» (hay que refrescar la página) |
| Validación de datos faltantes | `%telemetría` = datos obtenidos / datos esperados según histórico, evaluado sobre el **voltaje de fase A** |
| Sincronización de reloj | Primero el Gateway (por NTP, p. ej. `pool.ntp.org`, o fecha y hora manual); luego los dispositivos, con la hora del Gateway. Los relojes se desfasan tras cortes de energía |

## Variables del inversor en Metrum (Tabla 9)

Todas son del **puerto de respaldo**: voltaje, corriente, potencia activa, energía activa acumulada y frecuencia; más estado de
operación (activo o inactivo), estado (apagado, encendido o falla), SOC y temperatura de batería (del BMS) y energía
activa exportada al inicio del día. La vista de histórico grafica potencia, voltajes, corrientes y SOC.

## Alarmas de medidores (Tabla 11)

| Evento | Severidad (color) | Categoría de fallas activas |
|---|---|---|
| Pérdida de energía / recuperación | Crítica (rojo) / Ok (verde) | Estado de suministro |
| Reloj inválido | Mayor (naranja) | Falla reloj; **cierre manual** |
| Error del sistema metrológico | Crítica (rojo) | Falla medición; **cierre manual** |
| Apertura o cierre de tapa de bornera o de base | Mayor (naranja) | Manipulación del medidor |
| Fuerte campo magnético detectado o eliminado | Menor (amarillo) | Campo magnético |
| Desconexión o reconexión remota del suministro | Mayor (naranja) / Ok (verde) | Medidor suspendido |
| Falla en la conexión o reconexión remota | Mayor, impreso en rojo | Falla conexión/desconexión |
| Fase A/B/C: bajo voltaje · sobrevoltaje | Menor (amarillo) | Bajo voltaje · Sobrevoltaje |
| Fase A/B/C: pérdida de voltaje / normalizado | Crítica (rojo) / Ok (verde) | Pérdida de fase |
| Secuencia de fases invertida | Menor (amarillo) | Falla de instalación; **cierre manual** |
| Sin conexión a medidor | Menor (azul) | Medidor sin conexión (inactividad) |
| Potencia activa exportada a red alta | Menor (amarillo) | Exceso de potencia exportada |
| Energía activa exportada a red alta | Mayor (naranja) | Exceso de energía exportada; **cierre manual** |

Las dos alarmas de exportación se configuran por umbral (W y Wh) desde el panel de resumen: la de potencia compara cada
dato de 15 min; la de energía compara el delta entre cierres diarios consecutivos. Ambas se cierran a mano tras verificar.

## Alarmas del inversor (Tabla 12)

| Evento | Severidad (color) |
|---|---|
| Falla en la batería · falla de conexión a tierra · apagado manual | Crítica (rojo) |
| Cambio de modo operativo · pérdida del suministro o de la señal de referencia de red · frecuencia de red sobre el valor seguro · temperatura interna sobre el valor seguro · **sobrecarga en el lado de respaldo** · falla por desbalance de cargas | Mayor (naranja) |
| Sobre corriente, bajo voltaje o sobre voltaje en la entrada de red · error de memoria interna · falla del test de hardware | Menor (amarillo) |
| Sin conexión a Pulsar | Mayor (gris) |
| Sin conexión a inversor | Menor (azul) |

Coincide con el catálogo de eventos de SKILL.md A.4 y le añade severidad y color.

## Gestión de alarmas

En el histórico (cada nivel de la jerarquía): **Actividad** (comentarios sobre lo hecho), **Detalles** (asignar a un usuario,
ver duración y comentarios), **Reconocer** (visto por el operario) y **Normalizar** (cerrar). Las alarmas de cierre manual no
se cierran solas al llegar un dato.

## Corte y reconexión (solo medidores)

Solo el nivel de permisos más alto. Opciones: **Obtener estado del suministro** (relé y bornera), **Reconexión**, **Corte** e
**Indicadores de energía** (acumulado desde la última acción). Tras el corte, el relé pasa a «Abierto» y la bornera a
«Desenergizada»; tras la reconexión, a «Cerrado» y «Energizada». Confirma el par `latch_state`/`latch_output` de SKILL.md A.1;
**no** publica el comando RPC exacto (sigue sin confirmar, A.3).
