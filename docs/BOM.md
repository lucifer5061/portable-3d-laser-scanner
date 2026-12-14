# Bill of Materials

The table below reflects the deployed prototype. Quantities and specifications are taken from the thesis. Prices were not recorded and are omitted rather than estimated.

| # | Component | Qty | Key specification | Interface | Role |
|---|---|---|---|---|---|
| 1 | 36-36ZY-1280 planetary DC gear motor | 1 | 12 V, 369:1, 21 RPM no-load, 64 kg·cm rated, 150 kg·cm stall, 12 PPR encoder | 2× power leads + encoder | Stage rotation |
| 2 | BTS7960 motor driver module | 1 | 6–27 V, 43 A peak, 5 V logic, PWM + direction | Header pins | Motor power stage |
| 3 | Arduino Uno R3 | 1 | ATmega328P, 14 digital I/O, 6 PWM, UART | USB | Low-level control |
| 4 | Slamtec RPLIDAR A1 | 1 | 360°, 0.15–12 m, 10 Hz, 8,000 samples/s | USB-to-serial | Range sensing |
| 5 | Microsoft LifeCam HD-3000 | 2 | 1280×720, 30 FPS native, 68.5° FoV | USB 2.0 | RGB capture |
| 6 | Hall-effect sensor module | 4 | Digital magnetic switch, 5 V | 3-pin | Rotation reference / limits |
| 7 | Survey tripod | 1 | Adjustable height and leveling | — | Stable base |
| 8 | Wooden mounting plate and enclosure | 1 set | Custom | — | Structure and electronics housing |
| 9 | Rotating upper plate and sensor bracket | 1 set | Custom | — | Payload mounting |
| 10 | 12 V DC power supply | 1 | Capacity matched to motor + LiDAR | — | Motor and LiDAR rail |
| 11 | 5 V logic supply | 1 | Arduino + sensors | — | Logic rail |
| 12 | USB hub / extension cables | as needed | Powered hub recommended | USB | Host connectivity |

## Design-specified alternative

| Component | Specification | Note |
|---|---|---|
| Hokuyo UTM-30LX | 12 V, 0.74 A, 0.1–30 m, 270°, ±30 mm, 25 ms | Specified in the design chapter; not the deployed prototype |

## Connectors and wiring

| Connection | Notes |
|---|---|
| Motor → BTS7960 | Motor +/− to the driver's output terminals; keep leads short and rated for stall current |
| BTS7960 → Arduino | RPWM, LPWM, EN (5 V logic); common ground |
| Encoder → Arduino | A/B channels plus 5 V and GND |
| Hall sensors → Arduino | Signal, 5 V, GND; magnets on the rotating assembly |
| LiDAR → PC | USB-to-serial adapter |
| Cameras → PC | USB 2.0, separate ports if possible |

A CSV version is available at [`hardware/bom.csv`](../hardware/bom.csv). See [wiring.md](wiring.md) for the reference pin map.
