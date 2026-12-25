from CoolProp.CoolProp import PropsSI

def simulate_rankine_chp(
    m_dot_gas: float,              # Flujo gases escape turbina gas (kg/s)
    t4_exhaust_c: float,           # Temperatura gases entrando al HRSG (°C)
    p_boiler_bar: float = 40.0,    # Presión caldera recuperadora HRSG (bar)
    t_steam_c: float = 450.0,      # Temperatura vapor sobrecalentado (°C)
    p_process_bar: float = 4.0,    # Presión vapor de proceso industrial (bar)
    process_fraction: float = 0.60,# Fracción de vapor enviada a proceso (0 a 1)
    p_cond_bar: float = 0.10,      # Presión condensador (bar)
    eta_st: float = 0.85,          # Eficiencia isentrópica turbina vapor
    eta_pump: float = 0.80,        # Eficiencia bomba agua alimentación
    t_amb_c: float = 25.0,
    p_amb_pa: float = 101325.0
) -> dict:
    """Modela HRSG + Turbina de Vapor con extracción de proceso y análisis exergético."""
    t0 = t_amb_c + 273.15
    fluid = "Water"
    cp_gas = 1100.0  # J/(kg·K) promedio gases de escape

    # Estado muerto del agua
    h0 = PropsSI("H", "T", t0, "P", p_amb_pa, fluid)
    s0 = PropsSI("S", "T", t0, "P", p_amb_pa, fluid)

    # Estados del ciclo de vapor
    p_high = p_boiler_bar * 1e5
    p_proc = p_process_bar * 1e5
    p_low = p_cond_bar * 1e5
    t_high = t_steam_c + 273.15

    # Estado 5: Vapor sobrecalentado salida HRSG / Entrada Turbina Vapor
    h5 = PropsSI("H", "T", t_high, "P", p_high, fluid)
    s5 = PropsSI("S", "T", t_high, "P", p_high, fluid)
    ex5 = (h5 - h0) - t0 * (s5 - s0)

    # Estado 6: Extracción de vapor a presión de proceso
    h6s = PropsSI("H", "P", p_proc, "S", s5, fluid)
    h6 = h5 - eta_st * (h5 - h6s)
    s6 = PropsSI("S", "H", h6, "P", p_proc, fluid)
    ex6 = (h6 - h0) - t0 * (s6 - s0)

    # Estado 7: Escape a condensador (fracción remanente)
    h7s = PropsSI("H", "P", p_low, "S", s5, fluid)
    h7 = h5 - eta_st * (h5 - h7s)
    s7 = PropsSI("S", "H", h7, "P", p_low, fluid)
    ex7 = (h7 - h0) - t0 * (s7 - s0)

    # Estado 8: Líquido saturado salida condensador / retorno condensado
    h8 = PropsSI("H", "P", p_low, "Q", 0.0, fluid)
    s8 = PropsSI("S", "P", p_low, "Q", 0.0, fluid)
    ex8 = (h8 - h0) - t0 * (s8 - s0)

    # Estado 9: Bomba de agua de alimentación hacia HRSG
    h9s = PropsSI("H", "P", p_high, "S", s8, fluid)
    h9 = h8 + (h9s - h8) / eta_pump
    s9 = PropsSI("S", "H", h9, "P", p_high, fluid)
    ex9 = (h9 - h0) - t0 * (s9 - s0)

    # Balance de energía en HRSG (Temperatura chimenea mínima = 130 °C)
    t_stack_c = 130.0
    q_hrsg_w = m_dot_gas * cp_gas * (t4_exhaust_c - t_stack_c)
    m_dot_steam = q_hrsg_w / (h5 - h9)

    m_proc = m_dot_steam * process_fraction
    m_cond = m_dot_steam * (1.0 - process_fraction)

    # Potencias (MW)
    w_st_mw = (m_proc * (h5 - h6) + m_cond * (h5 - h7)) / 1e6
    w_pump_mw = (m_dot_steam * (h9 - h8)) / 1e6
    w_net_st_mw = w_st_mw - w_pump_mw

    # Calor útil entregado al proceso industrial (MW_th) - condensando hasta líquido sat. a P_proc
    h_proc_ret = PropsSI("H", "P", p_proc, "Q", 0.0, fluid)
    s_proc_ret = PropsSI("S", "P", p_proc, "Q", 0.0, fluid)
    ex_proc_ret = (h_proc_ret - h0) - t0 * (s_proc_ret - s0)

    q_process_mw = (m_proc * (h6 - h_proc_ret)) / 1e6
    ex_process_mw = (m_proc * (ex6 - ex_proc_ret)) / 1e6

    # Exergías destruidas (MW)
    ex_steam_gain_mw = (m_dot_steam * (ex5 - ex9)) / 1e6
    ex_st_out_mw = (m_proc * ex6 + m_cond * ex7) / 1e6
    ex_dest_st_mw = ((m_dot_steam * ex5) / 1e6) - ex_st_out_mw - w_st_mw

    return {
        "w_net_st_mw": w_net_st_mw,
        "q_process_mw": q_process_mw,
        "m_dot_steam_tph": m_dot_steam * 3.6,  # toneladas/hora
        "m_proc_tph": m_proc * 3.6,
        "ex_process_mw": ex_process_mw,
        "ex_steam_gain_mw": ex_steam_gain_mw,
        "ex_dest_st_mw": ex_dest_st_mw,
        "t_stack_c": t_stack_c
    }

if __name__ == "__main__":
    from brayton import simulate_brayton_cycle
    gt = simulate_brayton_cycle()
    st = simulate_rankine_chp(gt["m_dot_gas"], gt["t4_exhaust_c"])
    print(f"Potencia Neta Turbina Vapor: {st['w_net_st_mw']:.2f} MW")
    print(f"Potencia Total Ciclo Combinado: {gt['w_net_gt_mw'] + st['w_net_st_mw']:.2f} MW")
    print(f"Vapor de Proceso Entregado: {st['q_process_mw']:.2f} MW_th ({st['m_proc_tph']:.1f} ton/h)")
