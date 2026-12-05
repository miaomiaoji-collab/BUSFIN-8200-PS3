"""Compute and plot Q4(b) expected log equity returns."""

from __future__ import annotations

from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import q4_a


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
FIGURE_PATH = REPOSITORY_ROOT / "results" / "q4b_expected_returns.pdf"
PLOT_SURPLUS_FLOOR = 0.004


def monthly_log_risk_free_rate() -> float:
    """Return the constant monthly log risk-free rate from Equation (4.8)."""
    return float(
        -np.log(q4_a.DELTA)
        + q4_a.GAMMA * q4_a.G
        - (q4_a.GAMMA / 2.0) * (1.0 - q4_a.PHI)
    )


def expected_log_equity_return(
    solution: q4_a.PDSolution,
    nodes_per_innovation: int = q4_a.BASELINE_QUADRATURE_NODES,
) -> np.ndarray:
    """Evaluate Equation (4.6) on the solution grid by product quadrature."""
    nodes, weights = q4_a.normal_quadrature(nodes_per_innovation)
    z_c, z_independent_d = np.meshgrid(nodes, nodes, indexing="ij")
    joint_weights = weights[:, None] * weights[None, :]
    consumption_innovation = q4_a.SIGMA_C * z_c
    dividend_innovation = q4_a.SIGMA_D * (
        q4_a.RHO_CD * z_c
        + np.sqrt(1.0 - q4_a.RHO_CD**2) * z_independent_d
    )

    lambda_grid = q4_a.sensitivity(solution.s_grid)
    next_states = (
        (1.0 - q4_a.PHI) * q4_a.S_BAR_LOG
        + q4_a.PHI * solution.s_grid[:, None, None]
        + lambda_grid[:, None, None] * consumption_innovation[None, :, :]
    )
    pd_next = solution.evaluate(next_states)
    expected_payoff_growth = np.sum(
        joint_weights[None, :, :]
        * (q4_a.G + dividend_innovation[None, :, :] + np.log1p(pd_next)),
        axis=(1, 2),
    )
    expected_return = expected_payoff_growth - np.log(solution.pd_ratio)
    if not np.isfinite(expected_return).all():
        raise ArithmeticError("Expected log equity returns contain invalid values.")
    return expected_return


def write_figure(
    solution: q4_a.PDSolution,
    expected_return: np.ndarray,
    risk_free_rate: float,
    path: Path,
) -> None:
    """Plot annualized expected log returns and the risk-free rate in percent."""
    path.parent.mkdir(parents=True, exist_ok=True)
    annualization = 12.0 * 100.0
    plot_mask = solution.surplus_ratio >= PLOT_SURPLUS_FLOOR
    figure, axis = plt.subplots(figsize=(7.0, 4.8))
    axis.plot(
        solution.surplus_ratio[plot_mask],
        expected_return[plot_mask] * annualization,
        color="#1f4e79",
        linewidth=2.0,
        label="Expected log equity return",
    )
    axis.axhline(
        risk_free_rate * annualization,
        color="#a23b3b",
        linestyle="--",
        linewidth=1.5,
        label="Log risk-free rate",
    )
    axis.axvline(
        q4_a.S_BAR,
        color="#777777",
        linestyle=":",
        linewidth=1.0,
        label=r"Steady state $\overline{S}$",
    )
    axis.set_xlabel(r"Surplus-to-consumption ratio $S=e^s$")
    axis.set_ylabel("Annualized log return (%)")
    axis.set_title("Expected Equity Return and Risk-Free Rate")
    axis.set_xlim(PLOT_SURPLUS_FLOOR, float(np.exp(q4_a.S_MAX)))
    axis.grid(True, color="#d9d9d9", linewidth=0.6, alpha=0.8)
    axis.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(path, format="pdf", bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    solution, _, stability_error = q4_a.solve_baseline_and_validate()
    expected_return = expected_log_equity_return(solution)
    risk_free_rate = monthly_log_risk_free_rate()
    write_figure(solution, expected_return, risk_free_rate, FIGURE_PATH)
    plot_mask = solution.surplus_ratio >= PLOT_SURPLUS_FLOOR
    print(f"Q4(a) stability max relative difference: {stability_error:.3e}")
    print(
        "Annualized expected log equity return range (%): "
        f"{expected_return[plot_mask].min() * 1200.0:.12f} to "
        f"{expected_return[plot_mask].max() * 1200.0:.12f}"
    )
    print(
        "Annualized expected log equity return at S_bar (%): "
        f"{float(np.interp(q4_a.S_BAR_LOG, solution.s_grid, expected_return)) * 1200.0:.12f}"
    )
    print(f"Annualized log risk-free rate (%): {risk_free_rate * 1200.0:.12f}")
    print(f"Wrote: {FIGURE_PATH}")


if __name__ == "__main__":
    main()
