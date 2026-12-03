(* ============================================================================
   PROJECT: Automatic Water Tank Level Control System (Closed-Loop PLC)
   STANDARD: IEC 61131-3 Structured Text (OpenPLC Editor Compatible)
   FEATURES: Hysteresis Deadband, Sump Dry-Run Interlock, Overflow Protection,
             Duty/Standby Dual-Pump Failover on Thermal Overload
   AUTHOR:  Shraddha Satish Vayachal (B.E. Automation & Robotics, VESIT)
   ============================================================================ *)

PROGRAM Water_Tank_Level_Control
VAR
    (* Digital Inputs *)
    Sel_Auto        AT %IX0.0 : BOOL;  (* Mode Selector: TRUE = Auto, FALSE = Manual *)
    PB_ManStart     AT %IX0.1 : BOOL;  (* Manual Pump Start Pushbutton *)
    E_Stop          AT %IX0.2 : BOOL;  (* Emergency Stop - NC *)
    LS_Tank_Low     AT %IX0.3 : BOOL;  (* Overhead Tank Low-Level Switch (25%) *)
    LS_Tank_High    AT %IX0.4 : BOOL;  (* Overhead Tank High-Level Switch (85%) *)
    LS_Tank_HH      AT %IX0.5 : BOOL;  (* Overhead Tank High-High Overflow Switch (95%) *)
    LS_Sump_OK      AT %IX0.6 : BOOL;  (* Underground Sump Water Available Switch *)
    OL_Pump1_Trip   AT %IX0.7 : BOOL;  (* Pump 1 Thermal Overload Relay Trip *)
    OL_Pump2_Trip   AT %IX1.0 : BOOL;  (* Pump 2 Thermal Overload Relay Trip *)

    (* Digital Outputs *)
    M_Pump1         AT %QX0.0 : BOOL;  (* Primary Duty Pump Contactor *)
    M_Pump2         AT %QX0.1 : BOOL;  (* Standby / Failover Pump Contactor *)
    Lamp_DryRun     AT %QX0.2 : BOOL;  (* Dry-Run Interlock Fault Indicator *)
    Lamp_Overflow   AT %QX0.3 : BOOL;  (* High-High Overflow Alarm Beacon *)
    Lamp_PumpFault  AT %QX0.4 : BOOL;  (* Thermal Overload Fault Indicator *)

    (* Internal Control Flags *)
    Fill_Demand     : BOOL := FALSE;
    Safe_To_Pump    : BOOL := FALSE;
END_VAR

(* --- Rung 1: Safety & Interlock Alarms --- *)
Lamp_DryRun    := NOT LS_Sump_OK;
Lamp_Overflow  := LS_Tank_HH;
Lamp_PumpFault := OL_Pump1_Trip OR OL_Pump2_Trip;

(* Master Interlock: Require E-Stop Healthy, Sump Water Present, No Overflow *)
Safe_To_Pump := E_Stop AND LS_Sump_OK AND (NOT LS_Tank_HH);

(* --- Rung 2: Hysteresis Level Control (Auto Mode) --- *)
IF Sel_Auto THEN
    IF NOT LS_Tank_Low THEN
        Fill_Demand := TRUE;       (* Tank dropped below 25% -> Start filling *)
    ELSIF LS_Tank_High THEN
        Fill_Demand := FALSE;      (* Tank reached 85% -> Stop filling *)
    END_IF;
ELSE
    Fill_Demand := PB_ManStart;    (* Manual mode still protected by Safe_To_Pump *)
END_IF;

(* --- Rung 3: Duty / Standby Pump Selection with Overload Failover --- *)
IF Fill_Demand AND Safe_To_Pump THEN
    IF NOT OL_Pump1_Trip THEN
        M_Pump1 := TRUE;
        M_Pump2 := FALSE;
    ELSIF NOT OL_Pump2_Trip THEN
        M_Pump1 := FALSE;
        M_Pump2 := TRUE;           (* Automatic failover to Standby Pump 2 *)
    ELSE
        M_Pump1 := FALSE;
        M_Pump2 := FALSE;
    END_IF;
ELSE
    M_Pump1 := FALSE;
    M_Pump2 := FALSE;
END_IF;

END_PROGRAM
