# Automatic Water Tank Level Control System (Closed-Loop PLC)

> Industrial closed-loop PLC pump control system with **hysteresis deadband regulation**, **sump dry-run protection**, **high-high overflow interlocking**, and **automatic duty/standby dual-pump failover**.

![PLC](https://img.shields.io/badge/PLC-IEC_61131--3_ST-1B365D?style=flat-square)
![Automation](https://img.shields.io/badge/Control-Closed--Loop_Interlocking-2E86C1?style=flat-square)
![Status](https://img.shields.io/badge/Status-Verified-1E8449?style=flat-square)

---

## Overview

Industrial and building water distribution systems require fail-safe pump automation to avoid motor burnout from dry-running, tank overflows, and short-cycling contactor wear. This project implements:
1. **IEC 61131-3 Structured Text PLC Logic** (`OpenPLC Editor` compatible) with Auto/Manual mode selection, E-Stop safety interlock, dual-threshold tank hysteresis (`25%` start / `85%` stop), high-high overflow trip (`95%`), sump dry-run protection, and automatic Duty (`Pump 1`) → Standby (`Pump 2`) thermal-overload failover.
2. **Physics-Based SCADA Telemetry Simulator** injecting real industrial disturbances (municipal supply outage and Pump-1 thermal overload trip) to verify every interlock over a 180-minute cycle (`0` overflow events, clean anti-chatter sump hysteresis).

## Safety Interlock & Failover Logic

```mermaid
flowchart TD
    A[Overhead Tank < 25%\nFill_Demand = TRUE] --> B{Safety Interlock\nE-Stop OK & Sump OK\n& Tank < 95%?}
    B -- NO --> C[Stop Both Pumps\nTrigger Fault Lamp]
    B -- YES --> D{Pump 1 Thermal\nOverload OK?}
    D -- YES --> E[Run Duty Pump 1\n%QX0.0 = ON]
    D -- NO --> F[Auto-Failover to\nStandby Pump 2 %QX0.1]
```

## SCADA Fault-Injection Telemetry

![Closed-Loop PLC Water Tank Telemetry](outputs/tank_control_telemetry.png)

## Project Structure

```text
plc-water-tank-level-control/
├── plc/
│   ├── water_tank_control.st        # IEC 61131-3 Structured Text PLC program
│   └── ladder_logic_and_io.md       # Full I/O Tag Table & Interlock Truth Table
├── simulation/
│   └── tank_simulator.py            # 180-min fluid dynamics & fault-injection testbed
├── outputs/
│   └── tank_control_telemetry.png   # Multi-panel SCADA telemetry plot
└── requirements.txt
```

## Quick Start

```bash
git clone https://github.com/shraddhavayachal/plc-water-tank-level-control.git
cd plc-water-tank-level-control
pip install -r requirements.txt

# Run the 180-minute SCADA hysteresis & fault-injection simulation
python simulation/tank_simulator.py
```

Import `plc/water_tank_control.st` into **OpenPLC Editor** to run on hardware/runtime targets using the I/O tags in `plc/ladder_logic_and_io.md`.

## Author

**Shraddha Satish Vayachal** — B.E. Automation & Robotics, VESIT Mumbai | [LinkedIn](https://www.linkedin.com/in/shraddha-vayachal) | [GitHub](https://github.com/shraddhavayachal)
