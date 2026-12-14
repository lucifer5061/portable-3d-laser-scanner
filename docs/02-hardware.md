# 02 — Hardware

## 2.1 Overview

The scanner is a stationary, tripod-mounted platform with four hardware subsystems:

1. **Rotation** — 36-36ZY-1280 planetary geared DC motor, BTS7960 driver, encoder, Hall sensors.
2. **Range sensing** — Slamtec RPLIDAR A1 (deployed) / Hokuyo UTM-30LX (design).
3. **Vision** — two Microsoft LifeCam HD-3000 cameras.
4. **Control** — Arduino Uno R3 and a host PC running ROS 2.

<p align="center">
  <img src="../results/figures/system/hardware-assembly.jpg" alt="Scanner assembly on a tripod" width="330">
</p>

## 2.2 Drive motor — 36-36ZY-1280

Selected for high torque at low speed, compact size, and stable rotation.

| Characteristic | Rating |
|---|---|
| Model | 36-36ZY-1280 |
| Type | Micro planetary DC geared motor |
| Rated voltage | 12 V |
| Gear reduction | 369 : 1 |
| No-load speed | 21 RPM (±10%) |
| No-load current | 0.6 A |
| Rated speed | 17 RPM (±10%) |
| Rated current | 3.4 A |
| Rated torque | 64 kg·cm |
| Rated power | 36 W |
| Stall torque | 150 kg·cm |
| Stall current | 11 A |
| Gearbox length | 39 mm |
| Motor weight | 515 g |
| Output shaft | 8 mm |
| Output direction | CCW |
| Starting voltage | 2 V |

### Why this motor

The thesis compares it with a FAULHABER precision motor used as a reference in prior work:

| Feature | FAULHABER reference | 36-36ZY-1280 |
|---|---|---|
| Gearbox | Low ratio / external | Integrated planetary, 369:1 |
| Output speed | Higher | 17–21 RPM |
| Torque | Low–moderate | 64 kg·cm rated, 150 kg·cm stall |
| Load handling | Light precision loads | Rotates the LiDAR, cameras, and mount |
| Encoder | High-resolution industrial | Integrated 12 PPR incremental |
| Cost | Very high | Low |

The FAULHABER motor is a comparison point only; it was not used.

### Encoder

The motor carries a **12 pulse-per-revolution (PPR) incremental encoder**. After the 369:1 gearbox:

```
counts per output revolution ≈ 12 × 369 = 4,428
```

This gives roughly **0.081° per count**, which is the angular resolution used to place scan lines. In practice, backlash and sweep speed set the achievable accuracy.

### Motor validation

Load tests applied no load, intermediate loads, and the full rotating mass. Speed dropped only slightly across the range, and the measured PWM–RPM curves stayed close together. That indicates:

- **predictability** — speed responds approximately linearly to PWM;
- **robustness** — the motor retains most of its no-load speed under the full payload.

<p align="center">
  <img src="../results/figures/hardware/motor-performance-curve.jpg" alt="Motor performance curves: PWM vs RPM under different loads" width="620">
</p>

## 2.3 Motor driver — BTS7960

| Characteristic | Rating |
|---|---|
| Motor supply | 6–27 V |
| Logic voltage | 5 V |
| Peak output current | 43 A |
| Control | PWM + direction |
| Protection | Over-current, over-temperature, under-voltage |
| Type | Dual half-bridge (H-bridge) |

The motor's 11 A stall current exceeds what an L298N can safely deliver. The BTS7960 provides headroom for startup and load transients, plus PWM speed control and bidirectional rotation for the sweep.

## 2.4 Microcontroller — Arduino Uno R3

| Feature | Value |
|---|---|
| MCU | ATmega328P |
| Digital I/O | 14 (6 PWM) |
| Analog inputs | 6 |
| Interfaces | UART, SPI, I²C |
| Clock | 16 MHz |

The Uno generates PWM for the driver, reads the encoder and Hall sensors, and streams angle/RPM data to the host over USB serial at **9600 baud**. The ROS 2 `motor_controller` node converts that stream into `/motor_angle`.

## 2.5 Range sensor

### Design specification — Hokuyo UTM-30LX

| Specification | Value |
|---|---|
| Supply | 12 V DC, 0.74 A |
| Detection range | 0.1–30 m |
| Field of view | 270° |
| Accuracy | ±30 mm (0.1–10 m) |
| Scan time | 25 ms |
| Weight | ~370 g |

### Deployed sensor — Slamtec RPLIDAR A1

| Specification | Value |
|---|---|
| Detection range | 0.15–12 m |
| Field of view | 360° |
| Scan rate | 10 Hz |
| Sampling | up to 8,000 measurements/s |
| Angular resolution | ~1° |
| Interface | USB-to-serial, 115200 bps, Express mode |

### Comparison

| Feature | Hokuyo UTM-30LX | RPLIDAR A1 |
|---|---|---|
| Class | Industrial 2D LiDAR | Entry-level 2D LiDAR |
| Range | 0.1–30 m | 0.15–12 m |
| FoV | 270° | 360° |
| Accuracy | ±30 mm | Distance-dependent, lower |
| Scan time | 25 ms | Speed-dependent |
| Stability | High | Lower at varying speeds |
| Cost | High | Low |
| Suitability | Precise 3D reconstruction | Indoor mapping, prototyping |

**Why both appear:** the design and component-selection chapter justifies the Hokuyo for accuracy and range. The physical prototype documented in the hardware-deployment chapter uses the RPLIDAR A1 for cost and availability. The ROS 2 pipeline depends only on `sensor_msgs/LaserScan`, so either sensor works.

## 2.6 Cameras — Microsoft LifeCam HD-3000

| Feature | Value |
|---|---|
| Resolution | 1280 × 720 (HD) |
| Frame rate | 30 FPS native |
| Field of view | 68.5° |
| Focus | Fixed, TrueColor auto-adjustment |
| Interface | USB 2.0 |

The hardware build runs **two cameras** at **640 × 480, MJPEG, 10 FPS** to keep USB bandwidth stable. They publish `/camera1/image` and `/camera2/image` and serve as visual documentation/reference. The design also discusses a single-camera RGB fusion path; pixel-level colorization is not implemented in the deployed pipeline (see [09 — Future work](09-future-work.md)).

## 2.7 Hall-effect sensors

Four digital Hall-effect modules provide magnetic reference points for the rotating assembly. They are used for:

- end-of-travel / sweep limits,
- rotation reference,
- sanity checks on encoder angle.

The firmware reports their state as `H1` and `H2` flags in the serial stream.

## 2.8 Mechanical assembly

- **Base:** adjustable survey tripod for leveling and height.
- **Mounting plate:** flat wooden plate fixed to the tripod head.
- **Enclosure:** wooden box housing the motor, driver, and Arduino.
- **Rotating stage:** upper plate coupled to the motor shaft, carrying the LiDAR and camera bracket.
- **Sensor bracket:** keeps the LiDAR scanning plane vertical and the cameras on opposing sides.

The assembly was upgraded during the project to improve rigidity, align the sensor payload with the rotation axis, and tidy the wiring. The final build supports a rotating payload of several kilograms while holding 17–21 RPM.

## 2.9 Power

| Rail | Load |
|---|---|
| 12 V | Motor driver (motor supply), LiDAR |
| 5 V | Arduino, Hall sensors, logic side of BTS7960 |
| USB | LiDAR data, Arduino serial, cameras |

Use a common ground between the Arduino, driver, and 12 V supply. The motor should have a separate high-current path; do not route stall current through the Arduino ground.

## 2.10 Design vs. deployed build

| Item | Design chapter | Deployed prototype |
|---|---|---|
| LiDAR | Hokuyo UTM-30LX | RPLIDAR A1 |
| Cameras | 1× LifeCam HD-3000 | 2× LifeCam HD-3000 |
| Motor | 36-36ZY-1280 DC gear motor | Same class, encoder feedback |
| Rotation | Dual-axis concept (yaw + pitch) | Single-axis yaw sweep |
| Compute | ROS 2 host PC | ROS 2 host PC |

This repository documents the deployed behaviour and keeps the design intent visible where it differs.

## 2.11 Reference documents

- BOM: [BOM.md](BOM.md) · [hardware/bom.csv](../hardware/bom.csv)
- Wiring: [wiring.md](wiring.md)
- Firmware: [`hardware/arduino/scanner_firmware/scanner_firmware.ino`](../hardware/arduino/scanner_firmware/scanner_firmware.ino)
