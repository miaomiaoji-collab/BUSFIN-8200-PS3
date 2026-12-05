"""Solve the Campbell-Cochrane Q4(a) price-dividend functional equation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
FIGURE_PATH = REPOSITORY_ROOT / "results" / "q4a_pd_ratio.pdf"

G = 0.0189 / 12.0
SIGMA_C = 0.0150 / np.sqrt(12.0)
SIGMA_D = 0.112 / np.sqrt(12.0)
RHO_CD = 0.2
PHI = 0.87 ** (1.0 / 12.0)
DELTA = 0.89 ** (1.0 / 12.0)
GAMMA = 2.0
S_BAR = 0.057
S_BAR_LOG = float(np.log(S_BAR))
S_MAX = float(S_BAR_LOG + 0.5 * (1.0 - S_BAR**2))
S_MIN = float(np.log(1.0e-4))

BASELINE_GRID_SIZE = 2_000
BASELINE_QUADRATURE_NODES = 15
REFINED_GRID_SIZE = 4_000
REFINED_QUADRATURE_NODES = 21
ITERATION_TOLERANCE = 1.0e-8
STABILITY_COMPARISON_FLOOR = 0.004
STABILITY_TOLERANCE = 5.0e-4
MAX_ITERATIONS = 100_000


@dataclass(frozen=True)
class PDSolution:
    """Numerical price-dividend solution on a log-surplus grid."""

    s_grid: np.ndarray
    pd_ratio: np.ndarray
    iterations: int
    final_iteration_error: float
    quadrature_nodes_per_innovation: int

    @property
    def surplus_ratio(self) -> np.ndarray:
        return np.exp(self.s_grid)

    def evaluate(self, s_values: np.ndarray | float) -> np.ndarray:
        """Interpolate using zero below the grid and the upper endpoint above it."""
        values = np.asarray(s_values, dtype=float)
        return np.interp(
            values,
            self.s_grid,
            self.pd_ratio,
            left=0.0,
            right=float(self.pd_ratio[-1]),
        )


def sensitivity(s_values: np.ndarray | float) -> np.ndarray:
    """Evaluate the Campbell-Cochrane sensitivity function lambda(s)."""
    values = np.asarray(s_values, dtype=float)
    result = np.zeros_like(values, dtype=float)
    active = values <= S_MAX
    radicand = 1.0 - 2.0 * (values[active] - S_BAR_LOG)
    if np.any(radicand < 0.0):
        raise ArithmeticError("The sensitivity-function square root is undefined.")
    result[active] = np.sqrt(radicand) / S_BAR - 1.0
    return result


def normal_quadrature(nodes_per_innovation: int) -> tuple[np.ndarray, np.ndarray]:
    """Return standard-normal Gauss-Hermite nodes and weights."""
    nodes, weights = np.polynomial.hermite.hermgauss(nodes_per_innovation)
    normal_nodes = np.sqrt(2.0) * nodes
    normal_weights = weights / np.sqrt(np.pi)
    if not np.isclose(normal_weights.sum(), 1.0, rtol=0.0, atol=1.0e-14):
        raise ArithmeticError("Gauss-Hermite weights do not sum to one.")
    return normal_nodes, normal_weights


def interpolation_map(
    grid: np.ndarray, next_states: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Precompute linear-interpolation indices and weights with endpoint rules."""
    upper_indices = np.searchsorted(grid, next_states, side="right")
    lower_indices = upper_indices - 1
    below = next_states <= grid[0]
    above = next_states >= grid[-1]
    lower_indices = np.clip(lower_indices, 0, len(grid) - 2)
    fractions = (
        (next_states - grid[lower_indices])
        / (grid[lower_indices + 1] - grid[lower_indices])
    )
    lower_indices[below] = 0
    fractions[below] = 0.0
    lower_indices[above] = len(grid) - 2
    fractions[above] = 1.0
    return lower_indices, fractions, below


def build_iteration_operator(
    grid: np.ndarray, nodes_per_innovation: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Precompute transition interpolation and joint-quadrature pricing weights."""
    standard_nodes, normal_weights = normal_quadrature(nodes_per_innovation)
    consumption_innovation = SIGMA_C * standard_nodes
    independent_dividend_innovation = (
        SIGMA_D * np.sqrt(1.0 - RHO_CD**2) * standard_nodes
    )
    conditional_dividend_term = float(
        normal_weights @ np.exp(independent_dividend_innovation)
    )
    correlated_dividend_innovation = RHO_CD * SIGMA_D * standard_nodes

    lambda_grid = sensitivity(grid)
    next_states = (
        (1.0 - PHI) * S_BAR_LOG
        + PHI * grid[:, None]
        + lambda_grid[:, None] * consumption_innovation[None, :]
    )
    lower_indices, fractions, below_grid = interpolation_map(grid, next_states)

    state_term = (
        np.log(DELTA)
        + (1.0 - GAMMA) * G
        + GAMMA * (1.0 - PHI) * (grid - S_BAR_LOG)
    )
    innovation_term = (
        -GAMMA
        * (1.0 + lambda_grid[:, None])
        * consumption_innovation[None, :]
        + correlated_dividend_innovation[None, :]
    )
    pricing_weights = (
        normal_weights[None, :]
        * conditional_dividend_term
        * np.exp(state_term[:, None] + innovation_term)
    )
    if not np.isfinite(pricing_weights).all() or np.any(pricing_weights <= 0.0):
        raise ArithmeticError("The quadrature pricing weights are invalid.")
    return lower_indices, fractions, below_grid, pricing_weights


def solve_pd_function(
    grid_size: int,
    quadrature_nodes_per_innovation: int,
    tolerance: float = ITERATION_TOLERANCE,
    max_iterations: int = MAX_ITERATIONS,
) -> PDSolution:
    """Solve the Q4(a) functional equation through value-function iteration."""
    if grid_size < 2:
        raise ValueError("The state grid must contain at least two points.")
    if quadrature_nodes_per_innovation < 1:
        raise ValueError("Quadrature must contain at least one node per innovation.")
    grid = np.linspace(S_MIN, S_MAX, grid_size)
    lower_indices, fractions, below_grid, pricing_weights = build_iteration_operator(
        grid, quadrature_nodes_per_innovation
    )
    pd_ratio = np.zeros(grid_size, dtype=float)
    final_error = np.inf
    for iteration in range(1, max_iterations + 1):
        continuation = (
            (1.0 - fractions) * pd_ratio[lower_indices]
            + fractions * pd_ratio[lower_indices + 1]
        )
        continuation[below_grid] = 0.0
        updated = np.sum(pricing_weights * (1.0 + continuation), axis=1)
        if not np.isfinite(updated).all() or np.any(updated < 0.0):
            raise ArithmeticError("Function iteration produced an invalid P/D value.")
        final_error = float(np.max(np.abs(updated - pd_ratio)))
        pd_ratio = updated
        if final_error < tolerance:
            return PDSolution(
                s_grid=grid,
                pd_ratio=pd_ratio,
                iterations=iteration,
                final_iteration_error=final_error,
                quadrature_nodes_per_innovation=quadrature_nodes_per_innovation,
            )
    raise ArithmeticError(
        f"Function iteration failed to converge after {max_iterations} iterations; "
        f"last error={final_error:.6e}."
    )


def solve_baseline_and_validate() -> tuple[PDSolution, PDSolution, float]:
    """Solve the baseline and refined cases and enforce the requested stability check."""
    baseline = solve_pd_function(
        BASELINE_GRID_SIZE, BASELINE_QUADRATURE_NODES
    )
    refined = solve_pd_function(REFINED_GRID_SIZE, REFINED_QUADRATURE_NODES)
    refined_on_baseline = refined.evaluate(baseline.s_grid)
    comparison_mask = baseline.surplus_ratio >= STABILITY_COMPARISON_FLOOR
    absolute_differences = np.abs(
        refined_on_baseline[comparison_mask] - baseline.pd_ratio[comparison_mask]
    )
    stability_error = float(
        np.max(
            absolute_differences
            / np.maximum(np.abs(refined_on_baseline[comparison_mask]), 1.0)
        )
    )
    if stability_error >= STABILITY_TOLERANCE:
        raise ArithmeticError(
            "The refined-grid stability check failed: "
            f"max relative difference={stability_error:.6e}."
        )
    return baseline, refined, stability_error


def write_figure(solution: PDSolution, path: Path) -> None:
    """Plot price divided by annualized dividends against the surplus ratio."""
    path.parent.mkdir(parents=True, exist_ok=True)
    figure, axis = plt.subplots(figsize=(7.0, 4.8))
    axis.plot(
        solution.surplus_ratio,
        solution.pd_ratio / 12.0,
        color="#1f4e79",
        linewidth=2.0,
    )
    axis.axvline(
        S_BAR,
        color="#777777",
        linestyle="--",
        linewidth=1.0,
        label=r"Steady state $\overline{S}$",
    )
    axis.set_xlabel(r"Surplus-to-consumption ratio $S=e^s$")
    axis.set_ylabel("Price / annualized dividends (monthly P/D divided by 12)")
    axis.set_title("Campbell-Cochrane Price-Dividend Ratio")
    axis.set_xlim(0.0, float(np.exp(S_MAX)))
    axis.grid(True, color="#d9d9d9", linewidth=0.6, alpha=0.8)
    axis.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(path, format="pdf", bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    baseline, refined, stability_error = solve_baseline_and_validate()
    write_figure(baseline, FIGURE_PATH)
    print(
        f"Calibration: phi={PHI:.12f}, delta={DELTA:.12f}, "
        f"s_bar={S_BAR_LOG:.12f}, s_max={S_MAX:.12f}"
    )
    print(
        f"Baseline: grid={len(baseline.s_grid)}, "
        f"nodes={baseline.quadrature_nodes_per_innovation} per innovation, "
        f"iterations={baseline.iterations}, "
        f"final error={baseline.final_iteration_error:.3e}"
    )
    print(
        f"Refined: grid={len(refined.s_grid)}, "
        f"nodes={refined.quadrature_nodes_per_innovation} per innovation, "
        f"iterations={refined.iterations}, "
        f"final error={refined.final_iteration_error:.3e}"
    )
    refined_on_baseline = refined.evaluate(baseline.s_grid)
    comparison_mask = baseline.surplus_ratio >= STABILITY_COMPARISON_FLOOR
    absolute_stability_error = float(
        np.max(
            np.abs(
                refined_on_baseline[comparison_mask]
                - baseline.pd_ratio[comparison_mask]
            )
        )
    )
    print(
        f"Stability range: S >= {STABILITY_COMPARISON_FLOOR:.3f}; "
        f"max absolute difference={absolute_stability_error:.3e}; "
        f"max relative difference={stability_error:.3e}"
    )
    print(
        f"Baseline P/D range: {baseline.pd_ratio.min():.12f} to "
        f"{baseline.pd_ratio.max():.12f}"
    )
    print(f"P/D at S_bar: {float(baseline.evaluate(S_BAR_LOG)):.12f}")
    print(
        "P / annualized dividends at S_bar: "
        f"{float(baseline.evaluate(S_BAR_LOG) / 12.0):.12f}"
    )
    print(f"Wrote: {FIGURE_PATH}")


if __name__ == "__main__":
    main()
