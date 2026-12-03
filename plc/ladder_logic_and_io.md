# PLC I/O Allocation, Interlock Truth Table & Ladder Schematic

## 1. PLC I/O Tag Table

| Tag Name | Address | Type | Function |
| :--- | :--- | :--- | :--- |
| `Sel_Auto` | `%IX0.0` | DI | Auto (`1`) / Manual (`0`) selector switch |
| `PB_ManStart` | `%IX0.1` | DI | Manual pump run pushbutton |
| `E_Stop` | `%IX0.2` | DI (NC) | Master Emergency Stop switch |
| `LS_Tank_Low` | `%IX0.3` | DI | Overhead tank low-level float switch (`25%`) |
| `LS_Tank_High` | `%IX0.4` | DI | Overhead tank high-level float switch (`85%`) |
| `LS_Tank_HH` | `%IX0.5` | DI | Overhead tank High-High overflow switch (`95%`) |
| `LS_Sump_OK` | `%IX0.6` | DI | Sump minimum-level dry-run protection switch |
| `OL_Pump1_Trip` | `%IX0.7` | DI | Pump 1 thermal overload trip contact |
| `OL_Pump2_Trip` | `%IX1.0` | DI | Pump 2 thermal overload trip contact |
| `M_Pump1` | `%QX0.0` | DO | Duty Pump 1 motor contactor |
| `M_Pump2` | `%QX0.1` | DO | Standby Pump 2 motor contactor |
| `Lamp_DryRun` | `%QX0.2` | DO | Sump Dry-Run fault lamp |
| `Lamp_Overflow` | `%QX0.3` | DO | Overhead High-High overflow alarm |
| `Lamp_PumpFault` | `%QX0.4` | DO | Thermal overload trip indicator |

## 2. Safety Interlock Truth Table

| `E_Stop` | `LS_Sump_OK` | `LS_Tank_HH` | `OL_Pump1_Trip` | `OL_Pump2_Trip` | `Fill_Demand` | `M_Pump1` | `M_Pump2` | System Status |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `0` | Any | Any | Any | Any | Any | `0` | `0` | **E-Stop Halted** |
| `1` | `0` | Any | Any | Any | Any | `0` | `0` | **Dry-Run Interlock Trip** |
| `1` | `1` | `1` | Any | Any | Any | `0` | `0` | **Overflow Protection Trip** |
| `1` | `1` | `0` | `0` | `0` | `1` | `1` | `0` | **Normal Pumping (Duty P1)** |
| `1` | `1` | `0` | `1` | `0` | `1` | `0` | `1` | **P1 Overload -> Standby P2 Failover** |
| `1` | `1` | `0` | `0` | `0` | `0` | `0` | `0` | **Standby (Within Deadband)** |
