"""Simulate the Q4(c) Campbell-Cochrane economy and report annual moments."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

import q4_a
from q4_b import monthly_log_risk_free_rate


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TABLE_PATH = REPOSITORY_ROOT / "results" / "q4c_simulation.tex"
SIMULATION_MONTHS = 500_000
MONTHS_PER_YEAR = 12
RANDOM_SEED = 42


@dataclass(frozen=True)
class SimulationResults:
    """Q4(c) annual log excess-return moments."""

    mean_excess_return: float
    standard_deviation: float
    mean_to_standard_deviation: float
    simulated_months: int
    complete_years: int
    discarded_months: int
    minimum_state: float
    maximum_state: float


def simulate(solution: q4_a.PDSolution) -> SimulationResults:
    """Run the seeded 500,000-month simulation specified for Q4(c)."""
    rng = np.random.default_rng(RANDOM_SEED)
    covariance = np.array(
        [
            [q4_a.SIGMA_C**2, q4_a.RHO_CD * q4_a.SIGMA_C * q4_a.SIGMA_D],
            [q4_a.RHO_CD * q4_a.SIGMA_C * q4_a.SIGMA_D, q4_a.SIGMA_D**2],
        ]
    )
    innovations = rng.multivariate_normal(
        mean=np.zeros(2), cov=covariance, size=SIMULATION_MONTHS
    )
    consumption_innovation = innovations[:, 0]
    dividend_innovation = innovations[:, 1]

    states = np.empty(SIMULATION_MONTHS, dtype=float)
    previous_state = q4_a.S_BAR_LOG
    for month in range(SIMULATION_MONTHS):
        current_state = (
            (1.0 - q4_a.PHI) * q4_a.S_BAR_LOG
            + q4_a.PHI * previous_state
            + float(q4_a.sensitivity(previous_state))
            * consumption_innovation[month]
        )
        states[month] = current_state
        previous_state = current_state

    previous_states = np.empty_like(states)
    previous_states[0] = q4_a.S_BAR_LOG
    previous_states[1:] = states[:-1]
    pd_current = solution.evaluate(states)
    pd_previous = solution.evaluate(previous_states)
    if np.any(pd_current <= 0.0) or np.any(pd_previous <= 0.0):
        raise ArithmeticError(
            "The simulation left the positive-P/D interpolation region."
        )

    dividend_growth = q4_a.G + dividend_innovation
    log_equity_return = (
        dividend_growth + np.log1p(pd_current) - np.log(pd_previous)
    )
    monthly_risk_free_rate = monthly_log_risk_free_rate()

    complete_years = SIMULATION_MONTHS // MONTHS_PER_YEAR
    used_months = complete_years * MONTHS_PER_YEAR
    annual_equity_return = log_equity_return[:used_months].reshape(
        complete_years, MONTHS_PER_YEAR
    ).sum(axis=1)
    annual_excess_return = (
        annual_equity_return - MONTHS_PER_YEAR * monthly_risk_free_rate
    )
    mean_excess_return = float(np.mean(annual_excess_return))
    standard_deviation = float(np.std(annual_excess_return, ddof=0))
    if standard_deviation <= 0.0:
        raise ArithmeticError("The simulated excess-return volatility is invalid.")
    return SimulationResults(
        mean_excess_return=mean_excess_return,
        standard_deviation=standard_deviation,
        mean_to_standard_deviation=mean_excess_return / standard_deviation,
        simulated_months=SIMULATION_MONTHS,
        complete_years=complete_years,
        discarded_months=SIMULATION_MONTHS - used_months,
        minimum_state=float(states.min()),
        maximum_state=float(states.max()),
    )


def write_table(results: SimulationResults, path: Path) -> None:
    """Write the requested annual log excess-return moments as a LaTeX table."""
    path.parent.mkdir(parents=True, exist_ok=True)
    line_break = r"\\"
    rows = [
        r"\begin{table}[!htbp]",
        r"\centering",
        r"\caption{Simulated Annual Log Excess-Return Moments}",
        r"\label{tab:q4c_simulation}",
        r"\begin{tabular}{lr}",
        r"\toprule",
        f"Moment & Estimate {line_break}",
        r"\midrule",
        f"Mean annual log excess return (\\%) & {results.mean_excess_return * 100.0:.3f} {line_break}",
        f"Annual log excess-return standard deviation (\\%) & {results.standard_deviation * 100.0:.3f} {line_break}",
        f"Mean / standard deviation & {results.mean_to_standard_deviation:.3f} {line_break}",
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table}",
        "",
    ]
    path.write_text("\n".join(rows), encoding="utf-8")


def main() -> None:
    solution, _, stability_error = q4_a.solve_baseline_and_validate()
    results = simulate(solution)
    write_table(results, TABLE_PATH)
    print(f"Q4(a) stability max relative difference: {stability_error:.3e}")
    print(f"Simulated months: {results.simulated_months}")
    print(f"Complete years: {results.complete_years}")
    print(f"Discarded months: {results.discarded_months}")
    print(f"Mean annual log excess return (%): {results.mean_excess_return * 100.0:.12f}")
    print(f"Annual log excess-return standard deviation (%): {results.standard_deviation * 100.0:.12f}")
    print(f"Mean / standard deviation: {results.mean_to_standard_deviation:.12f}")
    print(f"Minimum simulated s: {results.minimum_state:.12f}")
    print(f"Maximum simulated s: {results.maximum_state:.12f}")
    print(f"Wrote: {TABLE_PATH}")


if __name__ == "__main__":
    main()
