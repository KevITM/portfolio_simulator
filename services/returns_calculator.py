from datetime import datetime


def calculate_net_return(initial_value: float, final_value: float, fees: float = 0.0) -> float:
    if initial_value == 0:
        return 0.0
    return (final_value - initial_value - fees) / initial_value


def annualized_return(initial_value: float, final_value: float, start_date: datetime, end_date: datetime, fees: float = 0.0) -> float:
    elapsed_years = (end_date - start_date).days / 365.25
    if elapsed_years <= 0:
        return 0.0
    net_return = calculate_net_return(initial_value, final_value, fees)
    return (1 + net_return) ** (1 / elapsed_years) - 1
