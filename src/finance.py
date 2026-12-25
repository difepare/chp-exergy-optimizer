from brayton import simulate_brayton_cycle
from rankine import simulate_rankine_chp

def evaluate_chp_economics(
    gt_res: dict,
    st_res: dict,
    operating_hours: int = 8000,      # Horas operación industrial/año
    elec_price_mwh: float = 95.0,     # Tarifa eléctrica industrial ($/MWh)
    gas_price_mmbtu: float = 4.50,    # Precio gas natural ($/MMBtu)
    boiler_base_eff: float = 0.85,    # Eficiencia caldera convencional reemplazada
    capex_per_kw: float = 1350.0,     # Costo instalado CHP ciclo combinado ($/kW)
    om_cost_mwh: float = 8.50         # Costo O&M ciclo combinado ($/MWh eléctrico)
) -> dict:
    """Calcula ahorros operativos B2B, reducción de CO2, CAPEX y Payback."""
    w_total_mw = gt_res["w_net_gt_mw"] + st_res["w_net_st_mw"]
    q_steam_mw = st_res["q_process_mw"]
    q_fuel_chp_mw = gt_res["q_in_mw"]

    # Conversión: 1 MWh = 3.41214 MMBtu
    mwh_to_mmbtu = 3.41214

    # 1. CASO BASE (Compra electricidad + Caldera convencional para vapor)
    base_elec_cost = w_total_mw * operating_hours * elec_price_mwh
    base_fuel_mw = q_steam_mw / boiler_base_eff
    base_gas_cost = base_fuel_mw * operating_hours * mwh_to_mmbtu * gas_price_mmbtu
    total_base_cost = base_elec_cost + base_gas_cost

    # 2. CASO COGENERACIÓN (CHP Ciclo Combinado)
    chp_gas_cost = q_fuel_chp_mw * operating_hours * mwh_to_mmbtu * gas_price_mmbtu
    chp_om_cost = w_total_mw * operating_hours * om_cost_mwh
    total_chp_cost = chp_gas_cost + chp_om_cost

    # Ahorros y Métricas Financieras
    annual_savings = total_base_cost - total_chp_cost
    total_capex = (w_total_mw * 1000.0) * capex_per_kw
    simple_payback = total_capex / annual_savings if annual_savings > 0 else float("inf")

    # Eficiencia Global Primera Ley (CHP) y Segunda Ley (Exergética)
    eta_first_law = ((w_total_mw + q_steam_mw) / q_fuel_chp_mw) * 100.0
    ex_useful_mw = w_total_mw + st_res["ex_process_mw"]
    eta_second_law = (ex_useful_mw / gt_res["ex_fuel_mw"]) * 100.0

    # Emisiones CO2 (Gas natural ~ 0.185 ton CO2/MWh_th; Red eléctrica promedio ~ 0.35 ton CO2/MWh)
    base_co2_tons = (w_total_mw * 0.35 + base_fuel_mw * 0.185) * operating_hours
    chp_co2_tons = (q_fuel_chp_mw * 0.185) * operating_hours
    co2_reduction_tons = base_co2_tons - chp_co2_tons

    return {
        "w_total_mw": w_total_mw,
        "q_steam_mw": q_steam_mw,
        "eta_first_law": eta_first_law,
        "eta_second_law": eta_second_law,
        "ex_useful_mw": ex_useful_mw,
        "annual_savings_usd": annual_savings,
        "total_capex_usd": total_capex,
        "simple_payback_yrs": simple_payback,
        "co2_reduction_tons": co2_reduction_tons
    }

if __name__ == "__main__":
    gt = simulate_brayton_cycle()
    st = simulate_rankine_chp(gt["m_dot_gas"], gt["t4_exhaust_c"])
    fin = evaluate_chp_economics(gt, st)
    print(f"Eficiencia 1ra Ley (Térmica CHP): {fin['eta_first_law']:.1f}%")
    print(f"Eficiencia 2da Ley (Exergética): {fin['eta_second_law']:.1f}%")
    print(f"Ahorro Operativo Anual B2B: ${fin['annual_savings_usd']:,.0f} USD")
    print(f"Retorno de Inversión (Payback): {fin['simple_payback_yrs']:.2f} años")
