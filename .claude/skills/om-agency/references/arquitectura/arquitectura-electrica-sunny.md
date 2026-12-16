# Arquitectura eléctrica de los sistemas Sunny (SSFV + BESS residencial)

Síntesis propia de cuatro documentos que el usuario compartió el 2026-12-16. Los originales están en
`documentos-fuente/` (guardados a pedido del usuario; ver `documentos-fuente/LEEME.md` sobre su uso). Fuentes:

| Sigla | Documento | Qué aporta |
|---|---|---|
| **PPT** | «Proyecto residencial – Sistemas solares híbridos – Arquitectura eléctrica» (capacitación, 10 láminas, jul-2026) | Tipos de arquitectura, medida y suspensión, ATS, fotos reales del tablero |
| **DU-23** | Diseño unifilar Casa 23, Prado Verde Primavera (Turbaco, Bolívar), mayo-2026, 3 láminas | Unifilar completo con calibres, protecciones, circuito de control del ATS (ver `casa-23-prado-verde-primavera.md`) |
| **ESQ** | «Esquema – Conexión» (lista de componentes + trifilar de principio) | Topología de barras y contactor, sin valores |
| **ACCESO** | Manual de usuario plataforma ACCESO, Metrum, v1.1 (abr-2026) | Definición oficial del punto de servicio y de los medidores (ver `metrum-acceso-manual.md`) |

Lo validado con datos de la Casa 10 (Deye) está en `../deye-cloud/`. Estado de cada afirmación:
**[D]** documentado en estos documentos, **[I]** inferencia mía, **[?]** sin confirmar.

## 1. La arquitectura de Sunny: «inversor en serie» (in-line)

El PPT (láminas 2–4) llama así a la arquitectura usada: **toda la energía de la casa pasa siempre por el
inversor** [D]. La red entra al puerto GRID del inversor y las cargas cuelgan de su puerto de respaldo
(LOAD/EPS). Marcas citadas: Deye y Livoltek; baterías Deye–Pylontech y Livoltek.

| Característica | Inversor en serie (Sunny) | Inversor en paralelo |
|---|---|---|
| Flujo de energía | Siempre a través del inversor | Directo desde la red cuando está disponible |
| Calidad de energía | Alta, regulada por el inversor | Depende de la red |
| Dependencia del inversor | Total | Parcial |
| Continuidad ante fallos | Requiere ATS o función integrada | ATS o SmartGuard (Huawei) garantiza continuidad |
| ATS | Opcional (según fabricante y normativa) | Indispensable |
| Flexibilidad / complejidad | Menor / media | Mayor / alta |
| Aplicación recomendada | Autonomía total, calidad de energía | Respaldo, continuidad, gestión inteligente |

Ventajas citadas: monitoreo del consumo, gestión de prioridades de fuente, energía regulada, integración sencilla con
monitoreo. **Desventaja: si el inversor falla se interrumpe el suministro**, y de ahí el ATS.

## 2. Punto de servicio de Metrum y definición oficial de los medidores [D]

Un punto de servicio = **1 gateway (PULSAR IN1043-4V, Inelca) + 1 inversor + 2 medidores** (ACCESO, Fig. 3):

- **Medidor Red:** mide la energía que la instalación consume de la red (importada y exportada). Va entre la red y el
  puerto GRID del inversor.
- **Medidor Solar:** mide la energía que el inversor entrega al usuario por su puerto de respaldo (EPS). Va **entre el
  puerto LOAD del inversor y el tablero del cliente**.

Esto confirma la inferencia hecha con las fórmulas de SKILL.md A.6 (`consumo_solar = AI_solar − AI_red`): el medidor
solar ve el flujo hacia las cargas, no la generación. Su `powerAI` es potencia entregada al cliente; la frase
«generación AC» del diccionario A.1 es imprecisa. Las variables del inversor en Metrum también son del **puerto de
respaldo** (tensión, corriente, potencia, energía y frecuencia «en los terminales de respaldo», ACCESO Tabla 9), lo que
coincide con lo hallado en la Casa 10 (`powerAEg` = potencia de carga, `frequency` = frecuencia de salida).

Consecuencia **[I]**: como el medidor solar cuenta todo lo que llega a las cargas por el inversor (PV, batería y red que
atraviesa el inversor), su acumulado de importación (`CenergyAI`) menos el del medidor de red da la energía de origen
solar/batería, que es justo lo que hace A.6.

**Discrepancia a verificar por marca [?]:** ACCESO describe la energía acumulada del inversor como «exportada o
entregada a la carga» en el puerto de respaldo, mientras SKILL.md A.6 usa el `CenergyAE` del inversor como
**generación**. En la Casa 10 (Deye) `energyAE` = `TotalActiveProduction` (generación PV), validado. En Livoltek no se ha
verificado qué mide esa clave: comprobarlo antes de reutilizar A.6.

## 3. Topología de potencia (ESQ + DU-23) [D]

```
Red BT trifásica 3F+N (acometida con medidor del OR)
 │
 Barra 1 (lado red) ──────────────────────────── K1 (contactor ATS, 3×70 A) ──┐
 │                                                                             │
 Medidor Red (Inelca DTSY23S, con TC)                                          │
 │                                                                             │
 Barra común ── DPS tipo I+II (3×32 A) · relé de tensión R1 · Q inversor 3×40 A │
 │                                                                             │
 Puerto GRID ──► INVERSOR híbrido ◄── PV (MPPT) · Batería (BAT + BMS) · METER   │
                   │ puerto LOAD                                               │
                   Q solar 3×40 A ── Medidor Solar (Inelca DTSY23S)            │
                   │                                                           │
                   Barra 2 (lado cliente) ◄────────────────────────────────────┘
                   └── tablero general del cliente (circuitos 1×20 A / 2×20 A) y módem
```

- **Tablero fotovoltaico** (IP54/65, 60×40×20 cm, barraje 100 A): agrupa DPS, breaker del puerto GRID (QRED), breaker
  del puerto LOAD (QSOLAR, «2.ª acometida»), los dos medidores Inelca, el módem Pulsar (RS-485 a ambos medidores,
  alimentado por adaptador 110 VAC→5 VDC), el relé vigilante de tensión, el smart meter del inversor y el barraje de
  tierras. Las fotos del PPT (lámina 6) muestran estos elementos montados.
- **Tablero de contactor** (220 V 3φ): aloja K1 y separa el lado red (barra superior) del lado cliente (barra inferior).
- **Smart meter del inversor** (puerto METER, RS-485, con TC de 10 A): es distinto de los medidores Inelca. Sentido de los
  TC: S1→S2, flecha hacia la red; P1 del lado de la red.

## 4. El ATS (contactor K1) [D lo dibujado, ? la lógica]

El circuito de control (PPT lámina 7, DU-23 lámina 3) se alimenta entre L1 y L2: bobina **K1**, temporizador **K2 de 5 min**,
relé **R1** de mínima tensión (220 V, set 180 V), contactos R1 NC / R1 NA / K2 NC / K1 NA / K1 NC y dos pilotos:
**K1 NA → piloto rojo (red)** y **K1 NC → piloto verde (sistema solar)**. K1 es el enlace entre Barra 1 y Barra 2: cerrado,
la red alimenta al cliente **sin pasar por el inversor**.

**Qué se lee con seguridad en los dibujos [D]:**
- La bobina de K1 se energiza si R1 NC **o** K2 NC están cerrados. K2 se energiza por R1 NA y, al cumplir 5 min, abre K2 NC:
  K1 se mantiene 5 min después de que R1 se activa y luego suelta.
- En el esquema de conexión (ESQ), el mando se toma de L1 y L2 de la **acometida**, antes de la Barra 1, y pasa por el
  contacto 15-16 del relé vigilante. La referencia de tensión de R1 sale de la **Barra común**, o sea del lado red.
- Consecuencia: K1 solo puede cerrar si hay red, y R1 no ve la falla del inversor. Con esta lectura el circuito no es un
  bypass por falla del inversor ni por pérdida de red.
- **No hay enclavamiento** entre K1 y la salida del inversor. La Barra 2 recibe también la salida del inversor por QSOLAR,
  un breaker manual sin contactos auxiliares, y ningún contacto de K1 actúa sobre esa salida ni al revés. Si K1 cierra con el
  inversor alimentando el puerto LOAD, red e inversor quedan en paralelo en la Barra 2 sin garantía de sincronismo.

**Para enclavar [I, práctica general, no está en los documentos]:** un elemento de maniobra en la salida del inversor
(contactor o breaker motorizado con auxiliares); enclavamiento eléctrico cruzado con NC auxiliares (K1 ↔ ese elemento), con el
temporizador como espera entre abrir y cerrar; enclavamiento mecánico entre ambos si el fabricante ofrece el kit; o un
conmutador de transferencia de dos posiciones que sustituya a K1 y QSOLAR. Para que cubra la falla del inversor, R1 tendría
que sensar la Barra 2 y el mando no depender solo de la red. Antes de cambiar nada, confirmar con el diseñador y con Livoltek
si el puerto de respaldo admite conectarse a la red. Para mantenimiento: abrir QRED, QSOLAR y el breaker de mando de K1,
candadear y comprobar ausencia de tensión en ambos lados.

**Propósito [?]:** el PPT dice que el ATS cubre la continuidad cuando falla el inversor, pero el circuito dibujado no lo
logra tal como está. Confirmar con el diseñador cuándo debe cerrar K1 y por qué R1 mide en el lado red.

Implicación **[I]** para O&M: con K1 cerrado el consumo del cliente **no pasa por el Medidor Red ni por el Medidor Solar**
(el enlace sale de la Barra 1, aguas arriba de ambos), así que Metrum subestima consumo e importación mientras K1 esté
cerrado. Un K1 activado debería leerse como hueco de medida, no como caída de consumo.

SKILL.md ya cita un «circuito de permiso de cierre del ATS (Node-RED/MQTT + ESP32)» como ejemplo: puede ser una variante
anterior o distinta de este esquema por contactor y temporizador. No hay documento que diga qué casas llevan cada una.

## 5. Dónde cuelga la casa [D en Casa 23; I en Casa 10]

En la Casa 23 el **tablero general existente del cliente** (todos los circuitos de la casa: luces, tomas, nevera, cocina,
plancha y lavadora, más reservas) cuelga de la Barra 2, o sea de la ruta en serie. No es un tablero de cargas críticas
separado. Para la Casa 10 (Deye) no hay unifilar, pero la arquitectura en serie y los datos de consumo apuntan a lo mismo.

## 6. Qué cambia respecto a lo publicado en el diagrama del 2026-12-16

- Medidor «solar»: de «inferido» a documentado (ACCESO Fig. 3).
- Tablero: ya hay unifilar real (Casa 23, Livoltek); falta uno de una casa Deye.
- ATS: confirmado como contactor + temporizador en el diseño de la Casa 23, con un posible hueco de medida. Su lectura
  como «bypass por falla del inversor» no está respaldada por el esquema (ver §4).
- Tensión de la Casa 23: 220 V 3F+N, 60 Hz (127/220 V), coherente con ~122 V fase-neutro citado en A.13.

## 7. Preguntas abiertas

1. ¿Cuándo debe cerrar K1 y por qué R1 mide en el lado red y el mando sale de la acometida? ¿Se prevé enclavarlo con la
   salida del inversor? (diseñador y Livoltek)
2. ¿Qué casas llevan ATS por contactor, cuáles otro esquema y cuáles ninguno?
3. ¿Qué mide el `CenergyAE` del inversor Livoltek (generación PV o energía entregada al puerto de respaldo)?
4. ¿Cómo llega a Metrum la telemetría del inversor (RS-485 al Pulsar o nube del fabricante)? El Pulsar «habilita las
   comunicaciones con las plataformas de los fabricantes» (ACCESO), pero el camino exacto no se detalla.
5. ¿El unifilar de la Casa 10 (Deye) es igual al de la Casa 23?
