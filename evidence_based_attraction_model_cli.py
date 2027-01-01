# ... existing code ...
    sep("5. CONDITIONAL 5-10 YEAR ODDS (BOUNDED BY EMPIRICAL CEILINGS)")
    out(f"  Scenario A - Traditional Single-Earner on Current Male Income (${res['user_income']:,.0f}):")
    a_surv_s = f"{res['scen_a_surv']:.1f}%"
    a_sat_s = f"{res['scen_a_sat']:.1f}%"
    out(f"    Est. 10-Yr Survival: {ui.bold(a_surv_s)}  |  Est. High Satisfaction (>=7.5/10): {ui.bold(a_sat_s)}")

    out("\n  Scenario B - Partner Out-Earns >50% WITHOUT Resetting Norms & Chores:")
# ... existing code ...