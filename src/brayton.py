from CoolProp.CoolProp import PropsSI

def simulate_brayton_cycle(
    m_dot_air: float = 40.0,       # Flujo másico de aire (kg/s)
    pressure_ratio: float = 12.0,  # Relación de presiones del compresor (rp)
    tit_c: float = 1150.0,         # Temperatura entrada turbina - TIT (°C)
    eta_comp: float = 0.85,        # Eficiencia isentrópica compresor
    eta_turb: float = 0.88,        # Eficiencia isentrópica turbina
    t_amb_c: float = 25.0,         # Temperatura ambiente de referencia T0 (°C)
    p_amb_pa: float = 101325.0     # Presión ambiente P0 (Pa)
) -> dict:
    """Modela ciclo Brayton abierto con análisis energético y exergético (Segunda Ley)."""
    t0 = t_amb_c + 273.15
    p1 = p_amb_pa
    p2 = p1 * pressure_ratio
    t3 = tit_c + 273.15
    fluid = "Air"

    # Estado 0 (Estado muerto / referencia ambiental)
    h0 = PropsSI("H", "T", t0, "P", p_amb_pa, fluid)
    s0 = PropsSI("S", "T", t0, "P", p_amb_pa, fluid)

    # Estado 1: Entrada compresor
    h1, s1 = h0, s0

    # Estado 2: Salida compresor
    h2s = PropsSI("H", "P", p2, "S", s1, fluid)
    h2 = h1 + (h2s - h1) / eta_comp
    s2 = PropsSI("S", "H", h2, "P", p2, fluid)
    t2 = PropsSI("T", "H", h2, "P", p2, fluid)

    # Estado 3: Salida cámara de combustión / Entrada turbina (3% caída de presión)
    p3 = p2 * 0.97
    h3 = PropsSI("H", "T", t3, "P", p3, fluid)
    s3 = PropsSI("S", "T", t3, "P", p3, fluid)

    # Estado 4: Escape de turbina de gas (hacia HRSG)
    p4 = p_amb_pa * 1.03
    h4s = PropsSI("H", "P", p4, "S", s3, fluid)
    h4 = h3 - eta_turb * (h3 - h4s)
    s4 = PropsSI("S", "H", h4, "P", p4, fluid)
    t4 = PropsSI("T", "H", h4, "P", p4, fluid)

    # Potencias (MW)
    w_comp_mw = (m_dot_air * (h2 - h1)) / 1e6
    w_turb_mw = (m_dot_air * (h3 - h4)) / 1e6
    w_net_gt_mw = w_turb_mw - w_comp_mw
    q_in_mw = (m_dot_air * (h3 - h2)) / 1e6

    # Exergías específicas de flujo: ex = (h - h0) - T0*(s - s0) (J/kg)
    ex1 = 0.0
    ex2 = (h2 - h0) - t0 * (s2 - s0)
    ex3 = (h3 - h0) - t0 * (s3 - s0)
    ex4 = (h4 - h0) - t0 * (s4 - s0)

    # Exergía química del combustible (Metano ~ 1.04 * LHV)
    ex_fuel_mw = q_in_mw * 1.04

    # Destrucción de exergía por equipo (MW)
    ex_dest_comp_mw = (m_dot_air * (ex1 - ex2)) / 1e6 + w_comp_mw
    ex_dest_comb_mw = ex_fuel_mw + (m_dot_air * (ex2 - ex3)) / 1e6
    ex_dest_turb_mw = (m_dot_air * (ex3 - ex4)) / 1e6 - w_turb_mw
    ex_exhaust_mw = (m_dot_air * ex4) / 1e6

    return {
        "w_net_gt_mw": w_net_gt_mw,
        "q_in_mw": q_in_mw,
        "t4_exhaust_c": t4 - 273.15,
        "m_dot_gas": m_dot_air,
        "ex_fuel_mw": ex_fuel_mw,
        "ex_exhaust_mw": ex_exhaust_mw,
        "ex_dest_comp_mw": ex_dest_comp_mw,
        "ex_dest_comb_mw": ex_dest_comb_mw,
        "ex_dest_turb_mw": ex_dest_turb_mw,
        "eta_th_gt": (w_net_gt_mw / q_in_mw) * 100
    }

if __name__ == "__main__":
    res = simulate_brayton_cycle()
    print(f"Potencia Neta Turbina Gas: {res['w_net_gt_mw']:.2f} MW (Eficiencia: {res['eta_th_gt']:.1f}%)")
    print(f"Temperatura Gases Escape hacia HRSG: {res['t4_exhaust_c']:.1f} °C")
    print(f"Exergía Destruida en Combustor: {res['ex_dest_comb_mw']:.2f} MW")
