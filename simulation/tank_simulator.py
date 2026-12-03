"""Closed-loop PLC water tank level control simulator with fault injection testing."""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np


def simulate_plc_tank(duration_min: int = 180, dt_min: float = 0.5) -> dict:
    """Simulate overhead tank & sump dynamics under PLC hysteresis + interlock control."""
    steps = int(duration_min / dt_min)
    times = np.arange(steps) * dt_min

    # Physical tank parameters (% capacity)
    tank_level = 55.0
    sump_level = 38.0
    pump_fill_rate = 3.2   # % per minute when pump ON
    outflow_rate = 1.25    # % per minute building water consumption
    sump_refill_rate = 1.8 # % per minute municipal inflow

    fill_demand = False
    ls_sump_ok = True
    tank_hist, sump_hist = [], []
    p1_hist, p2_hist, dryrun_hist = [], [], []
    p1_starts, p2_starts, dryrun_events = 0, 0, 0
    prev_p1, prev_p2, prev_dry = False, False, False

    for t in times:
        # Injected industrial test disturbances:
        # 1) Municipal inflow cut between t=35..85 min -> tests Dry-Run Interlock
        municipal_supply = 0.0 if (35.0 <= t <= 85.0) else sump_refill_rate
        # 2) Pump 1 thermal overload trip from t=120..160 min -> tests Standby Pump 2 failover
        ol_p1_trip = 120.0 <= t <= 160.0
        ol_p2_trip = False
        e_stop_ok = True

        # Discrete sensor states matching PLC I/O (with sump recovery hysteresis)
        ls_tank_low = tank_level >= 25.0    # FALSE when below 25%
        ls_tank_high = tank_level >= 85.0   # TRUE when >= 85%
        ls_tank_hh = tank_level >= 95.0     # Overflow switch
        if sump_level < 15.0:
            ls_sump_ok = False              # Dry-run trip below 15%
        elif sump_level >= 32.0:
            ls_sump_ok = True               # Clear dry-run lock once sump recovers >= 32%

        # Execute exact PLC Structured Text logic
        safe_to_pump = e_stop_ok and ls_sump_ok and (not ls_tank_hh)
        if not ls_tank_low:
            fill_demand = True
        elif ls_tank_high:
            fill_demand = False

        if fill_demand and safe_to_pump:
            if not ol_p1_trip:
                m_pump1, m_pump2 = True, False
            elif not ol_p2_trip:
                m_pump1, m_pump2 = False, True
            else:
                m_pump1, m_pump2 = False, False
        else:
            m_pump1, m_pump2 = False, False

        dry_run_alarm = not ls_sump_ok

        # Track transition metrics
        if m_pump1 and not prev_p1:
            p1_starts += 1
        if m_pump2 and not prev_p2:
            p2_starts += 1
        if dry_run_alarm and not prev_dry:
            dryrun_events += 1
        prev_p1, prev_p2, prev_dry = m_pump1, m_pump2, dry_run_alarm

        # Log telemetry
        tank_hist.append(tank_level)
        sump_hist.append(sump_level)
        p1_hist.append(int(m_pump1))
        p2_hist.append(int(m_pump2))
        dryrun_hist.append(int(dry_run_alarm))

        # Update tank & sump fluid dynamics
        inflow = pump_fill_rate if (m_pump1 or m_pump2) else 0.0
        tank_level = float(np.clip(tank_level + (inflow - outflow_rate) * dt_min, 0.0, 100.0))
        sump_drain = 3.6 if (m_pump1 or m_pump2) else 0.0
        sump_level = float(
            np.clip(sump_level + (municipal_supply - sump_drain) * dt_min, 0.0, 100.0)
        )

    # Save SCADA telemetry plot
    root = Path(__file__).resolve().parents[1]
    out_dir = root / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(3, 1, figsize=(10.5, 6.4), sharex=True)

    # Panel 1: Overhead Tank & Sump Levels
    axes[0].plot(times, tank_hist, color="#1B365D", linewidth=2.0, label="Overhead Tank Level (%)")
    axes[0].plot(times, sump_hist, color="#2E86C1", linestyle="--", linewidth=1.5, label="Sump Level (%)")
    axes[0].axhline(85, color="#1E8449", linestyle=":", linewidth=1.2, label="High Cut-Off (85%)")
    axes[0].axhline(25, color="#D68910", linestyle=":", linewidth=1.2, label="Low Start (25%)")
    axes[0].axhline(15, color="#C0392B", linestyle="-.", linewidth=1.0, label="Sump Dry-Run Cut-Off (15%)")
    axes[0].set_ylabel("Level (%)", fontweight="bold")
    axes[0].set_ylim(0, 102)
    axes[0].legend(loc="upper right", ncol=3, fontsize=8)
    axes[0].grid(alpha=0.25)

    # Panel 2: Duty Pump 1 & Standby Pump 2 States
    axes[1].step(times, p1_hist, where="post", color="#1E8449", linewidth=1.8, label="M_Pump1 (Duty)")
    axes[1].step(times, p2_hist, where="post", color="#8E44AD", linewidth=1.8, label="M_Pump2 (Standby Failover)")
    axes[1].axvspan(120, 160, color="#F5B7B1", alpha=0.28, label="Injected P1 Overload Trip")
    axes[1].set_ylabel("Pump State", fontweight="bold")
    axes[1].set_yticks([0, 1])
    axes[1].set_yticklabels(["OFF", "ON"])
    axes[1].set_ylim(-0.15, 1.3)
    axes[1].legend(loc="upper right", ncol=3, fontsize=8.2)
    axes[1].grid(alpha=0.25)

    # Panel 3: Dry-Run Interlock Alarm
    axes[2].step(times, dryrun_hist, where="post", color="#C0392B", linewidth=1.8, label="Lamp_DryRun (%QX0.2)")
    axes[2].fill_between(times, dryrun_hist, step="post", color="#C0392B", alpha=0.2)
    axes[2].set_ylabel("Interlock Alarm", fontweight="bold")
    axes[2].set_xlabel("Simulation Time (minutes)", fontsize=10)
    axes[2].set_yticks([0, 1])
    axes[2].set_yticklabels(["OK", "TRIP"])
    axes[2].set_ylim(-0.15, 1.25)
    axes[2].legend(loc="upper right", fontsize=8.5)
    axes[2].grid(alpha=0.25)

    fig.suptitle(
        "Closed-Loop PLC Water Tank Control — Hysteresis, Dry-Run Interlock & Pump Failover Telemetry",
        fontsize=11,
        fontweight="bold",
    )
    plt.tight_layout()
    plt.savefig(out_dir / "tank_control_telemetry.png", dpi=150)
    plt.close()

    summary = {
        "max_tank_level_pct": round(max(tank_hist), 1),
        "min_tank_level_pct": round(min(tank_hist), 1),
        "overflow_events": int(sum(1 for x in tank_hist if x >= 95.0)),
        "p1_start_cycles": p1_starts,
        "p2_failover_cycles": p2_starts,
        "dry_run_trips": dryrun_events,
    }
    print(
        f"Simulation Complete | Max Tank: {summary['max_tank_level_pct']}% | "
        f"Overflows: {summary['overflow_events']} | P1 Starts: {p1_starts} | "
        f"P2 Failover Activations: {p2_starts} | Dry-Run Interlock Trips: {dryrun_events}"
    )
    return summary


if __name__ == "__main__":
    simulate_plc_tank()
