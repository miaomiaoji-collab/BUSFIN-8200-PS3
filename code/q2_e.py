"""Implement the Q2(e) ICAPM-factor SDF specification."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = REPOSITORY_ROOT / "data" / "ICAPMfactors_2024.csv"
OUTPUT_PATH = REPOSITORY_ROOT / "results" / "q2e_icapm_estimates.tex"

FACTOR_COLUMNS = ["rM", "rE", "rV"]
FACTOR_LABELS = [r"Market ($r_M$)", r"Reinvestment ($r_E$)", r"Volatility ($r_V$)"]
SAMPLE_START = pd.Period("1928-01", freq="M")
SAMPLE_END = pd.Period("2024-12", freq="M")
EXPECTED_OBSERVATIONS = 1164


def load_factor_returns(path: Path) -> tuple[pd.PeriodIndex, np.ndarray]:
    """Load, sort, and validate the complete monthly factor-return sample."""
    data = pd.read_csv(path)
    required_columns = ["YEAR", "MONTH", *FACTOR_COLUMNS]
    missing_columns = [column for column in required_columns if column not in data.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    selected = data.loc[:, required_columns].copy()
    if selected.isna().any().any():
        missing_counts = selected.isna().sum()
        raise ValueError(f"Missing values found:\n{missing_counts[missing_counts > 0]}")

    for column in required_columns:
        selected[column] = pd.to_numeric(selected[column], errors="raise")

    if not np.all(np.equal(selected["YEAR"], np.floor(selected["YEAR"]))):
        raise ValueError("YEAR contains a non-integer value.")
    if not np.all(np.equal(selected["MONTH"], np.floor(selected["MONTH"]))):
        raise ValueError("MONTH contains a non-integer value.")
    if not selected["MONTH"].between(1, 12).all():
        raise ValueError("MONTH contains a value outside 1 through 12.")

    selected["date"] = pd.to_datetime(
        {
            "year": selected["YEAR"].astype(int),
            "month": selected["MONTH"].astype(int),
            "day": 1,
        }
    ).dt.to_period("M")
    selected = selected.sort_values("date").reset_index(drop=True)

    if selected["date"].duplicated().any():
        duplicates = selected.loc[selected["date"].duplicated(False), "date"].tolist()
        raise ValueError(f"Duplicate months found: {duplicates}")

    expected_dates = pd.period_range(SAMPLE_START, SAMPLE_END, freq="M")
    observed_dates = pd.PeriodIndex(selected["date"], freq="M")
    missing_dates = expected_dates.difference(observed_dates)
    extra_dates = observed_dates.difference(expected_dates)
    if len(missing_dates) > 0:
        raise ValueError(f"Missing months found: {missing_dates.tolist()}")
    if len(extra_dates) > 0:
        raise ValueError(f"Months outside the specified sample found: {extra_dates.tolist()}")
    if len(selected) != EXPECTED_OBSERVATIONS:
        raise ValueError(
            f"Expected {EXPECTED_OBSERVATIONS} observations, found {len(selected)}."
        )

    returns = selected[FACTOR_COLUMNS].to_numpy(dtype=float)
    if not np.isfinite(returns).all():
        raise ValueError("Factor returns contain a non-finite value.")
    return observed_dates, returns


def scalar_autocovariance(series: np.ndarray, lag: int) -> float:
    """Calculate a centered scalar autocovariance with divisor T-lag."""
    sample_size = len(series)
    if lag < 0 or lag >= sample_size:
        raise ValueError("Autocovariance lag must be between 0 and T - 1.")
    if lag == 0:
        return float(series @ series / sample_size)
    return float(series[lag:] @ series[:-lag] / (sample_size - lag))


def select_newey_west_bandwidth(
    market_pricing_moment: np.ndarray,
) -> tuple[int, float, float, float, int]:
    """Apply the specified no-prewhitening Newey-West (1994) plug-in rule."""
    centered = market_pricing_moment - market_pricing_moment.mean()
    sample_size = len(centered)
    pilot_lag = int(np.floor(4.0 * (sample_size / 100.0) ** (2.0 / 9.0)))
    pilot_autocovariances = np.array(
        [scalar_autocovariance(centered, lag) for lag in range(pilot_lag + 1)]
    )
    s_zero = float(
        pilot_autocovariances[0] + 2.0 * pilot_autocovariances[1:].sum()
    )
    s_one = float(
        2.0
        * np.arange(1, pilot_lag + 1, dtype=float)
        @ pilot_autocovariances[1:]
    )
    if not np.isfinite(s_zero) or np.isclose(s_zero, 0.0):
        raise ArithmeticError("The Newey-West pilot s0 estimate is zero or non-finite.")

    plug_in_constant = float(1.1447 * ((s_one / s_zero) ** 2) ** (1.0 / 3.0))
    raw_bandwidth = float(plug_in_constant * sample_size ** (1.0 / 3.0))
    bandwidth = int(np.floor(raw_bandwidth))
    if bandwidth < 0 or bandwidth >= sample_size:
        raise ArithmeticError(f"Invalid Newey-West bandwidth L={bandwidth}.")
    return pilot_lag, s_zero, s_one, plug_in_constant, bandwidth


def hac_matrix(centered_moments: np.ndarray, bandwidth: int) -> np.ndarray:
    """Estimate the Bartlett-kernel long-run covariance using divisor T-lag."""
    sample_size = len(centered_moments)
    covariance = centered_moments.T @ centered_moments / sample_size
    for lag in range(1, bandwidth + 1):
        gamma_l = (
            centered_moments[lag:].T @ centered_moments[:-lag]
            / (sample_size - lag)
        )
        weight = 1.0 - lag / (bandwidth + 1.0)
        covariance += weight * (gamma_l + gamma_l.T)
    covariance = (covariance + covariance.T) / 2.0
    if not np.isfinite(covariance).all():
        raise ArithmeticError("The Newey-West covariance matrix is non-finite.")
    return covariance


def estimate_sdf(returns: np.ndarray) -> dict[str, np.ndarray | float | int]:
    """Estimate the linear SDF and its specified just-identified GMM inference."""
    sample_size = len(returns)
    mean_returns = returns.mean(axis=0)
    centered_returns = returns - mean_returns
    return_covariance = centered_returns.T @ centered_returns / sample_size
    if np.linalg.matrix_rank(return_covariance) != len(FACTOR_COLUMNS):
        raise ArithmeticError("The factor covariance matrix is singular.")

    slopes = np.linalg.solve(return_covariance, mean_returns)
    intercept = float(1.0 + slopes @ mean_returns)
    sdf = intercept - returns @ slopes
    moments = np.column_stack((sdf - 1.0, sdf[:, None] * returns))
    mean_moments = moments.mean(axis=0)
    if np.max(np.abs(mean_moments)) > 1e-10:
        raise ArithmeticError(
            "The estimated parameters do not satisfy the sample moment conditions."
        )

    second_moment = returns.T @ returns / sample_size
    derivative = np.empty((4, 4), dtype=float)
    derivative[0, 0] = 1.0
    derivative[0, 1:] = -mean_returns
    derivative[1:, 0] = mean_returns
    derivative[1:, 1:] = -second_moment
    if np.linalg.matrix_rank(derivative) != 4:
        raise ArithmeticError("The GMM derivative matrix is singular.")

    pilot_lag, s_zero, s_one, plug_in_constant, bandwidth = (
        select_newey_west_bandwidth(moments[:, 1])
    )
    centered_moments = moments - mean_moments
    long_run_covariance = hac_matrix(centered_moments, bandwidth)
    derivative_inverse = np.linalg.solve(derivative, np.eye(4))
    parameter_covariance = (
        derivative_inverse
        @ long_run_covariance
        @ derivative_inverse.T
        / sample_size
    )
    parameter_covariance = (parameter_covariance + parameter_covariance.T) / 2.0
    diagonal = np.diag(parameter_covariance)
    if np.any(diagonal <= 0.0) or not np.isfinite(diagonal).all():
        raise ArithmeticError("A parameter variance is non-positive or non-finite.")

    standard_errors = np.sqrt(diagonal)
    slope_standard_errors = standard_errors[1:]
    t_statistics = slopes / slope_standard_errors
    factor_volatilities = np.sqrt(np.diag(return_covariance))
    scaled_slopes = slopes * factor_volatilities

    raw_bandwidth = float(plug_in_constant * sample_size ** (1.0 / 3.0))
    return {
        "mean_returns": mean_returns,
        "return_covariance": return_covariance,
        "slopes": slopes,
        "intercept": intercept,
        "sdf": sdf,
        "moments": moments,
        "mean_moments": mean_moments,
        "derivative": derivative,
        "long_run_covariance": long_run_covariance,
        "parameter_covariance": parameter_covariance,
        "slope_standard_errors": slope_standard_errors,
        "t_statistics": t_statistics,
        "factor_volatilities": factor_volatilities,
        "scaled_slopes": scaled_slopes,
        "pilot_lag": pilot_lag,
        "s_zero": s_zero,
        "s_one": s_one,
        "plug_in_constant": plug_in_constant,
        "raw_bandwidth": raw_bandwidth,
        "bandwidth": bandwidth,
    }


def write_latex_table(
    path: Path,
    scaled_slopes: np.ndarray,
    t_statistics: np.ndarray,
    sample_size: int,
    bandwidth: int,
) -> None:
    """Write the requested three-factor LaTeX table."""
    lines = [
        r"\begin{table}[htbp]",
        r"\centering",
        r"\caption{ICAPM factor SDF estimates}",
        r"\label{tab:q2e-icapm-estimates}",
        r"\begin{tabular}{lrr}",
        r"\hline",
        "Factor & $\\widehat b_j\\widehat\\sigma_j$ & "
        "NW $t$-statistic for $\\widehat b_j$ \\\\",
        r"\hline",
    ]
    for label, scaled_slope, t_statistic in zip(
        FACTOR_LABELS, scaled_slopes, t_statistics, strict=True
    ):
        lines.append(f"{label} & {scaled_slope:.6f} & {t_statistic:.3f} \\\\")
    lines.extend(
        [
            r"\hline",
            (
                f"\\multicolumn{{3}}{{l}}{{Observations: {sample_size:,}; "
                f"Newey--West bandwidth: $L={bandwidth}$.}} \\\\"
            ),
            r"\hline",
            r"\end{tabular}",
            r"\end{table}",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    dates, returns = load_factor_returns(DATA_PATH)
    results = estimate_sdf(returns)
    write_latex_table(
        OUTPUT_PATH,
        np.asarray(results["scaled_slopes"]),
        np.asarray(results["t_statistics"]),
        len(returns),
        int(results["bandwidth"]),
    )

    print(f"Sample: {dates[0]} through {dates[-1]} (T={len(dates)})")
    print(f"a_hat: {float(results['intercept']):.12f}")
    print(f"b_hat: {np.asarray(results['slopes'])}")
    print(f"factor volatility: {np.asarray(results['factor_volatilities'])}")
    print(f"b_hat * factor volatility: {np.asarray(results['scaled_slopes'])}")
    print(f"Newey-West standard errors: {np.asarray(results['slope_standard_errors'])}")
    print(f"Newey-West t-statistics: {np.asarray(results['t_statistics'])}")
    print(f"pilot q: {int(results['pilot_lag'])}")
    print(f"s0: {float(results['s_zero']):.12f}")
    print(f"s1: {float(results['s_one']):.12f}")
    print(f"plug-in constant: {float(results['plug_in_constant']):.12f}")
    print(f"raw bandwidth: {float(results['raw_bandwidth']):.12f}")
    print(f"selected bandwidth L: {int(results['bandwidth'])}")
    print(
        "maximum absolute sample moment: "
        f"{np.max(np.abs(np.asarray(results['mean_moments']))):.3e}"
    )
    print(f"wrote: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
