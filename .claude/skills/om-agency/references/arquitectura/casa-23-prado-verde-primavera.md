# Casa 23 — Prado Verde Primavera (Turbaco, Bolívar): ficha de diseño

Resumen propio del diseño unifilar (DU) de mayo-2026, 3 láminas, ingeniería Estruccon. Sistema **Livoltek**, a diferencia de
la Casa 10 (Deye, `../deye-cloud/validacion-casa10-2026-10.md`). Solo diseño: no hay telemetría ni validación en campo
de esta casa. Arquitectura general y ATS en `arquitectura-electrica-sunny.md`.

## Equipos y valores nominales

| Elemento | Dato (según el DU) |
|---|---|
| Generador FV | 5 × JA Solar JAM72D40-595/MB = **2,975 kWp DC** (595 Wp, Voc 52,58 V, Vmp 44,64 V, Isc 13,99 A, Imp 13,33 A, eficiencia 23,0 %) |
| String | 1 string en serie «S1.1.1»: Voc 262,9 V, Isc 13,99 A, entra a MPPT 1; Vmp del string ≈ 223 V (**[I]** 5 × 44,64) |
| Inversor | Livoltek **HP3-10KL2**, 10 kW AC, trifásico 3W+N+PE 127/220 V, 60 Hz, corriente máx. de salida 26,3 A, FP ~1 (0,8 cap. a 0,8 ind.) |
| Entrada PV del inversor | máx. 20 kWp, 1000 V, MPPT 150–950 V, 3 MPPT con 2+2+1 strings, 32/32/16 A (cortocircuito 40/40/20 A) |
| Relación DC/AC | 2,975 kWp / 10 kW ≈ 0,30 **[I]**: inversor muy grande para el arreglo (el yield se calcula con 2,975 kWp, no con 10 kW) |
| Batería | Livoltek **BHF-S10**, 2 módulos de 5,12 kWh (102,4 V, 50 Ah) = **10,2 kWh** (9,2 kWh útiles), 204,8 V nominal (172,8–230,4 V), 5,1 kW nominal / 9,8 kW máx., 25 A / 48 A máx., 6000 ciclos |
| Comunicación BMS | Cable RS-485 azul-blanco al puerto BMS; cable de potencia propio de la batería (L = 1 m) |
| Medidores | 2 × Inelca DTSY23S (red y solar) + módem Pulsar IN1043 (RS-485) + smart meter del inversor con TC |
| Norma citada | Diseño según la 2.ª actualización de la NTC 2050 «basada en el RETIE» |

Para comparar con la Casa 10 (Deye SUN-15K-SG01HP3, batería HV ≈ 420–450 V estimada, ~13–14 kWh por 100 % SOC): el
Livoltek trabaja con batería de ~205 V nominal y 10,2 kWh, por lo que **las claves de batería y sus signos no son
transferibles sin verificar** (SKILL.md A.1).

## Circuitos y conductores

- **PV:** 2 × 4 mm² Cu FV, 5 m en tubo SCH 40 de 3/4". Seccionador DC y DPS tipo II 800 Vcc dibujados en el inversor.
- **Inversor ↔ tablero FV:** 3 F + N + T Al-AWG 6 THHN/THWN 75 °C, **In = 26,3 A**, tubo SCH 40 de 1 1/2", 2 m (GRID y LOAD
  por separado).
- **Tablero FV ↔ tablero de contactor:** 1,5 m por cada ruta (lado red y lado solar), mismos conductores.
- **Tablero de contactor ↔ tablero general del cliente:** 6 F + 2 N + 2 T Al-AWG 6 (dos ternas en paralelo), 10 m.
- **Tierra:** cable desnudo Al-AWG 4 que aterriza estructura, inversor, batería y tableros.
- **Control del ATS:** cable encauchetado 2 × 14 AWG, 1,5 m.

## Protecciones (tablero fotovoltaico y contactor)

DPS tipo I+II 220 Vac tras 3 × 32 A 10 kA · 3 × 40 A 10 kA al puerto GRID · 3 × 40 A 10 kA al puerto LOAD · breaker 2 × 5 A para
alimentación de control de los TC/medidor · relé de mínima tensión R1 (220 V, set 180 V) · contactor K1 220 V 3 × 70 A ·
tablero general del cliente con ~21 breakers de 1 × 20 A / 2 × 20 A, 10 kA (circuitos rotulados: luces, tomas, nevera, cocina,
plancha y lavadora; el resto, «reserva»).

## Rotulado (letras A a S del DU)

Circuito fuente DC y «Voc máx. 262,9 V DC», cuidado circuito solar, desconexión DC, peligro de terminales energizados en
ambos lados, **«Peligro: fuente de alimentación dual (red y sistema FV)»** en el punto de conexión, pilotos y rótulos de
tubería de comunicaciones. Útil como lista de verificación de visita (SKILL.md, mantenimiento preventivo).

## Pendiente

Se mencionan 8 paneles en las láminas de construcción del PPT (otra casa) y el unifilar del PPT es genérico (5–15 kW, In =
39,4 A). **No mezclar esas cifras con las de la Casa 23.**
