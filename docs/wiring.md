# Reference Wiring

> **This is a reference wiring map, not a verified schematic.** The thesis does not publish a pin-level netlist. Pin numbers below match the firmware in this repository and are a sensible starting point for the encoder-based DC motor build. Verify against your own hardware before applying power.

## 1. Power

```
12 V PSU ──┬── BTS7960 B+ / B−
           ├── RPLIDAR A1 (via its USB adapter / 5 V rail as applicable)
           └── DC–DC 5 V ── Arduino 5V, Hall sensors, BTS7960 logic

All grounds (12 V PSU, BTS7960, Arduino, sensors) must be common.
```

- Keep the motor's high-current loop (PSU → BTS7960 → motor) separate from logic wiring.
- Do **not** power the motor from the Arduino's 5 V pin.
- Add a fuse and a bulk capacitor across the motor supply if the build is permanent.

## 2. BTS7960 → Arduino

| BTS7960 | Arduino | Function |
|---|---|---|
| RPWM | D5 | PWM, forward |
| LPWM | D6 | PWM, reverse |
| R_EN | D7 | Right enable |
| L_EN | D8 | Left enable |
| GND | GND | Common ground |
| VCC | 5V | Logic supply |
| B+ / B− | 12 V PSU | Motor supply |
| M+ / M− | Motor | Motor output |

The firmware drives one PWM channel at a time and holds the other at zero. Both enables are set high in `setup()`.

## 3. Encoder → Arduino

| Encoder | Arduino | Notes |
|---|---|---|
| VCC | 5V | Check encoder supply rating |
| GND | GND | |
| A | D2 | Interrupt 0 |
| B | D3 | Interrupt 1 |

The firmware counts quadrature edges and converts counts to output-shaft angle using the gear ratio. With 12 PPR and 369:1, one output revolution is approximately **4,428 counts**.

## 4. Hall sensors → Arduino

| Sensor | Arduino | Placement |
|---|---|---|
| H1 | D9 | Start-of-sweep reference |
| H2 | D10 | End-of-sweep reference |
| H3 | D11 | Optional index |
| H4 | D12 | Optional index |
| VCC | 5V | |
| GND | GND | |

Magnets are fixed to the rotating assembly so each sensor triggers once per revolution (or at the sweep limits, depending on placement).

## 5. LiDAR and cameras

| Device | Host connection | Notes |
|---|---|---|
| RPLIDAR A1 | USB-to-serial → `/dev/ttyUSB0` | 115200 bps, Express scan mode |
| Arduino | USB → `/dev/ttyUSB1` | 9600 bps |
| LifeCam left | USB → `/dev/video2` | 640×480, MJPEG, 10 FPS |
| LifeCam right | USB → `/dev/video4` | 640×480, MJPEG, 10 FPS |

Device numbers are not stable across reboots. Use `ls -l /dev/serial/by-id/` and `v4l2-ctl --list-devices` to identify them, or add udev rules.

## 6. Serial protocol

Host → Arduino:

```
25\n
```

Arduino → host:

```
Angle: 45.20 | H1: NO | H2: NO
```

The firmware also prints encoder count and RPM for debugging; the ROS 2 node parses the `Angle:` field only.

## 7. Safety checklist

- [ ] Motor supply fused and rated for stall current.
- [ ] Common ground verified with a multimeter.
- [ ] Motor spins freely by hand before power-up.
- [ ] Sweep limits tested at low PWM.
- [ ] Emergency stop / power switch within reach.
- [ ] LiDAR and cameras on a powered USB hub if the host is marginal.
