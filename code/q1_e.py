"""Implement the Q1(e) PCA and factor-regression specification."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PORTFOLIO_PATH = REPOSITORY_ROOT / "data" / "25_Portfolios_5x5 2.csv"
FACTOR_PATH = REPOSITORY_ROOT / "data" / "F-F_Research_Data_Factors.csv"
MARKET_TABLE_PATH = REPOSITORY_ROOT / "results" / "q1e_market_regressions.tex"
FF3_TABLE_PATH = REPOSITORY_ROOT / "results" / "q1e_ff3_regressions.tex"

PORTFOLIO_SECTION = "Average Value Weighted Returns -- Monthly"
FACTOR_COLUMNS = ["Mkt-RF", "HML", "SMB"]
EXPECTED_START = pd.Period("1926-07", freq="M")
MISSING_SENTINELS = (-99.99, -999.0)


@dataclass(frozen=True)
class RegressionResult:
    coefficients: np.ndarray
    standard_errors: np.ndarray
    t_statistics: np.ndarray
    adjusted_r_squared: float
    observations: int
    bandwidth: int
    pilot_lag: int
    raw_bandwidth: float


def parse_csv_line(line: str) -> list[str]:
    """Parse and trim one line from a Ken French CSV file."""
    return [field.strip() for field in next(csv.reader([line]))]


def monthly_table_from_lines(
    lines: list[str], header_index: int, expected_value_columns: int
) -> pd.DataFrame:
    """Parse consecutive YYYYMM rows following a monthly-table header."""
    header = parse_csv_line(lines[header_index])
    if not header or header[0] != "":
        raise ValueError("The monthly table's first header cell must be blank.")
    header[0] = "date_code"
    if len(header) != expected_value_columns + 1:
        raise ValueError(
            f"Expected {expected_value_columns} value columns, found {len(header) - 1}."
        )

    rows: list[list[str]] = []
    for line in lines[header_index + 1 :]:
        fields = parse_csv_line(line)
        first_field = fields[0] if fields else ""
        if re.fullmatch(r"\d{6}", first_field):
            if len(fields) != len(header):
                raise ValueError(
                    f"Monthly row {first_field} has {len(fields) - 1} values; "
                    f"expected {expected_value_columns}."
                )
            rows.append(fields)
        elif rows:
            break
    if not rows:
        raise ValueError("No monthly observations were found after the table header.")

    table = pd.DataFrame(rows, columns=header)
    table["date_code"] = pd.to_numeric(table["date_code"], errors="raise").astype(int)
    for column in table.columns[1:]:
        table[column] = pd.to_numeric(table[column], errors="raise")
    return table


def load_portfolio_returns(path: Path) -> pd.DataFrame:
    """Read the monthly value-weighted 25-portfolio table."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    section_index = next(
        (index for index, line in enumerate(lines) if PORTFOLIO_SECTION in line),
        None,
    )
    if section_index is None:
        raise ValueError(f"Section not found: {PORTFOLIO_SECTION}")
    header_index = next(
        (
            index
            for index in range(section_index + 1, len(lines))
            if lines[index].strip()
        ),
        None,
    )
    if header_index is None:
        raise ValueError("Portfolio monthly-table header not found.")
    return monthly_table_from_lines(lines, header_index, expected_value_columns=25)


def load_factors(path: Path) -> pd.DataFrame:
    """Read the monthly Fama-French factor table."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    header_index = next(
        (
            index
            for index, line in enumerate(lines)
            if line.lstrip().startswith(",Mkt-RF,SMB,HML,RF")
        ),
        None,
    )
    if header_index is None:
        raise ValueError("Monthly FF3 table header not found.")
    return monthly_table_from_lines(lines, header_index, expected_value_columns=4)


def add_and_validate_dates(table: pd.DataFrame, name: str) -> pd.DataFrame:
    """Create monthly dates and require a complete, unique monthly sequence."""
    result = table.copy()
    year = result["date_code"] // 100
    month = result["date_code"] % 100
    if not month.between(1, 12).all():
        raise ValueError(f"{name} has an invalid YYYYMM date code.")
    result["date"] = pd.to_datetime(
        {"year": year, "month": month, "day": 1}
    ).dt.to_period("M")
    result = result.sort_values("date").reset_index(drop=True)
    if result["date"].duplicated().any():
        duplicates = result.loc[result["date"].duplicated(False), "date"].tolist()
        raise ValueError(f"{name} contains duplicate months: {duplicates}")
    observed = pd.PeriodIndex(result["date"], freq="M")
    expected = pd.period_range(observed.min(), observed.max(), freq="M")
    missing = expected.difference(observed)
    if len(missing) > 0:
        raise ValueError(f"{name} contains missing months: {missing.tolist()}")
    return result.drop(columns="date_code")


def validate_values(table: pd.DataFrame, columns: list[str], name: str) -> None:
    """Reject missing, non-finite, and Ken French sentinel values."""
    values = table[columns].to_numpy(dtype=float)
    if table[columns].isna().any().any() or not np.isfinite(values).all():
        raise ValueError(f"{name} contains a missing or non-finite value.")
    for sentinel in MISSING_SENTINELS:
        if np.any(np.isclose(values, sentinel, rtol=0.0, atol=1e-12)):
            raise ValueError(f"{name} contains the missing-value sentinel {sentinel}.")


def prepare_data() -> tuple[pd.PeriodIndex, np.ndarray, np.ndarray]:
    """Parse, merge, validate, and convert the two monthly datasets to decimals."""
    portfolios = add_and_validate_dates(
        load_portfolio_returns(PORTFOLIO_PATH), "25-portfolio data"
    )
    factors = add_and_validate_dates(load_factors(FACTOR_PATH), "FF3 data")
    portfolio_columns = [column for column in portfolios.columns if column != "date"]
    validate_values(portfolios, portfolio_columns, "25-portfolio data")
    validate_values(factors, ["Mkt-RF", "SMB", "HML", "RF"], "FF3 data")

    merged = portfolios.merge(factors, on="date", how="inner", validate="one_to_one")
    merged = merged.sort_values("date").reset_index(drop=True)
    if merged.empty:
        raise ValueError("The portfolio and factor datasets have no common months.")
    dates = pd.PeriodIndex(merged["date"], freq="M")
    expected_common = pd.period_range(dates.min(), dates.max(), freq="M")
    if not dates.equals(expected_common):
        raise ValueError("The merged sample is not a complete monthly sequence.")
    if dates.min() != EXPECTED_START:
        raise ValueError(f"Expected the common sample to start at {EXPECTED_START}.")

    portfolio_returns = merged[portfolio_columns].to_numpy(dtype=float) / 100.0
    risk_free = merged["RF"].to_numpy(dtype=float) / 100.0
    excess_returns = portfolio_returns - risk_free[:, None]
    factors_decimal = merged[FACTOR_COLUMNS].to_numpy(dtype=float) / 100.0
    return dates, excess_returns, factors_decimal


def principal_components(
    excess_returns: np.ndarray, market_factor: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Construct and volatility-normalize the first three sign-fixed PCs."""
    sample_size = len(excess_returns)
    centered_returns = excess_returns - excess_returns.mean(axis=0)
    covariance = centered_returns.T @ centered_returns / sample_size
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    order = np.argsort(eigenvalues)[::-1]
    selected_values = eigenvalues[order[:3]]
    selected_vectors = eigenvectors[:, order[:3]].copy()

    sign_loading_indices = np.empty(3, dtype=int)
    for component in range(3):
        vector = selected_vectors[:, component]
        largest_loading_index = int(np.argmax(np.abs(vector)))
        sign_loading_indices[component] = largest_loading_index
        if vector[largest_loading_index] < 0.0:
            selected_vectors[:, component] = -vector
    largest_loadings = selected_vectors[
        sign_loading_indices, np.arange(3, dtype=int)
    ]
    if np.any(largest_loadings <= 0.0):
        raise ArithmeticError("The PCA sign convention was not applied successfully.")

    component_returns = excess_returns @ selected_vectors
    component_volatility = component_returns.std(axis=0, ddof=0)
    market_volatility = float(np.std(market_factor, ddof=0))
    if np.any(component_volatility <= 0.0) or market_volatility <= 0.0:
        raise ArithmeticError("A PC or market-factor volatility is non-positive.")
    normalized_components = (
        component_returns * market_volatility / component_volatility
    )
    return (
        normalized_components,
        selected_values,
        selected_vectors,
        sign_loading_indices,
    )


def scalar_autocovariance(centered_series: np.ndarray, lag: int) -> float:
    """Calculate an autocovariance using divisor T-lag."""
    sample_size = len(centered_series)
    if lag < 0 or lag >= sample_size:
        raise ValueError("Autocovariance lag must be between 0 and T - 1.")
    if lag == 0:
        return float(centered_series @ centered_series / sample_size)
    return float(
        centered_series[lag:] @ centered_series[:-lag] / (sample_size - lag)
    )


def select_bandwidth(residuals: np.ndarray) -> tuple[int, int, float]:
    """Select the specified residual-based Newey-West (1994) bandwidth."""
    centered = residuals - residuals.mean()
    sample_size = len(centered)
    pilot_lag = int(np.floor(4.0 * (sample_size / 100.0) ** (2.0 / 9.0)))
    pilot = np.array(
        [scalar_autocovariance(centered, lag) for lag in range(pilot_lag + 1)]
    )
    s_zero = float(pilot[0] + 2.0 * pilot[1:].sum())
    s_one = float(2.0 * np.arange(1, pilot_lag + 1) @ pilot[1:])
    if not np.isfinite(s_zero) or np.isclose(s_zero, 0.0):
        raise ArithmeticError("The Newey-West pilot s0 estimate is zero or non-finite.")
    constant = float(1.1447 * ((s_one / s_zero) ** 2) ** (1.0 / 3.0))
    raw_bandwidth = float(constant * sample_size ** (1.0 / 3.0))
    bandwidth = int(np.floor(raw_bandwidth))
    if bandwidth < 0 or bandwidth >= sample_size:
        raise ArithmeticError(f"Invalid Newey-West bandwidth L={bandwidth}.")
    return pilot_lag, bandwidth, raw_bandwidth


def hac_score_covariance(centered_scores: np.ndarray, bandwidth: int) -> np.ndarray:
    """Calculate the Bartlett long-run covariance with divisor T-lag."""
    sample_size = len(centered_scores)
    covariance = centered_scores.T @ centered_scores / sample_size
    for lag in range(1, bandwidth + 1):
        gamma_l = (
            centered_scores[lag:].T @ centered_scores[:-lag]
            / (sample_size - lag)
        )
        weight = 1.0 - lag / (bandwidth + 1.0)
        covariance += weight * (gamma_l + gamma_l.T)
    covariance = (covariance + covariance.T) / 2.0
    if not np.isfinite(covariance).all():
        raise ArithmeticError("The Newey-West score covariance is non-finite.")
    return covariance


def regress(y: np.ndarray, regressors: np.ndarray) -> RegressionResult:
    """Estimate OLS and the specified Newey-West covariance and t-statistics."""
    sample_size = len(y)
    design = np.column_stack((np.ones(sample_size), regressors))
    cross_product = design.T @ design
    if np.linalg.matrix_rank(cross_product) != design.shape[1]:
        raise ArithmeticError("The OLS design matrix is rank deficient.")
    coefficients = np.linalg.solve(cross_product, design.T @ y)
    residuals = y - design @ coefficients
    pilot_lag, bandwidth, raw_bandwidth = select_bandwidth(residuals)

    scores = design * residuals[:, None]
    centered_scores = scores - scores.mean(axis=0)
    long_run_covariance = hac_score_covariance(centered_scores, bandwidth)
    q_hat = cross_product / sample_size
    q_inverse = np.linalg.solve(q_hat, np.eye(q_hat.shape[0]))
    coefficient_covariance = (
        q_inverse @ long_run_covariance @ q_inverse / sample_size
    )
    coefficient_covariance = (
        coefficient_covariance + coefficient_covariance.T
    ) / 2.0
    variances = np.diag(coefficient_covariance)
    if np.any(variances <= 0.0) or not np.isfinite(variances).all():
        raise ArithmeticError("A Newey-West coefficient variance is invalid.")
    standard_errors = np.sqrt(variances)
    t_statistics = coefficients / standard_errors

    centered_y = y - y.mean()
    total_sum_squares = float(centered_y @ centered_y)
    residual_sum_squares = float(residuals @ residuals)
    if total_sum_squares <= 0.0:
        raise ArithmeticError("The dependent variable has zero sample variance.")
    r_squared = 1.0 - residual_sum_squares / total_sum_squares
    parameter_count = design.shape[1]
    adjusted_r_squared = 1.0 - (1.0 - r_squared) * (
        (sample_size - 1.0) / (sample_size - parameter_count)
    )
    return RegressionResult(
        coefficients=coefficients,
        standard_errors=standard_errors,
        t_statistics=t_statistics,
        adjusted_r_squared=float(adjusted_r_squared),
        observations=sample_size,
        bandwidth=bandwidth,
        pilot_lag=pilot_lag,
        raw_bandwidth=raw_bandwidth,
    )


def write_regression_table(
    path: Path,
    caption: str,
    label: str,
    coefficient_labels: list[str],
    results: list[RegressionResult],
) -> None:
    """Write one three-column PC regression table with t-statistics in parentheses."""
    lines = [
        r"\begin{table}[htbp]",
        r"\centering",
        f"\\caption{{{caption}}}",
        f"\\label{{{label}}}",
        r"\begin{tabular}{lrrr}",
        r"\hline",
        " & PC1 & PC2 & PC3 \\\\",
        r"\hline",
    ]
    for coefficient_index, coefficient_label in enumerate(coefficient_labels):
        coefficient_values = " & ".join(
            f"{result.coefficients[coefficient_index]:.4f}" for result in results
        )
        t_values = " & ".join(
            f"({result.t_statistics[coefficient_index]:.2f})" for result in results
        )
        lines.append(f"{coefficient_label} & {coefficient_values} \\\\")
        lines.append(f" & {t_values} \\\\")
    lines.extend(
        [
            r"\hline",
            "Adjusted $R^2$ & "
            + " & ".join(f"{result.adjusted_r_squared:.4f}" for result in results)
            + " \\\\",
            "Observations & "
            + " & ".join(f"{result.observations:,}" for result in results)
            + " \\\\",
            "NW bandwidth $L$ & "
            + " & ".join(str(result.bandwidth) for result in results)
            + " \\\\",
            r"\hline",
            r"\end{tabular}",
            r"\begin{flushleft}",
            r"\footnotesize Newey--West $t$-statistics are reported in parentheses.",
            r"\end{flushleft}",
            r"\end{table}",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    dates, excess_returns, factors = prepare_data()
    market_factor = factors[:, 0]
    normalized_components, eigenvalues, eigenvectors, sign_indices = (
        principal_components(excess_returns, market_factor)
    )

    market_results = [
        regress(normalized_components[:, component], factors[:, [0]])
        for component in range(3)
    ]
    ff3_results = [
        regress(normalized_components[:, component], factors)
        for component in range(3)
    ]
    write_regression_table(
        MARKET_TABLE_PATH,
        "Normalized principal components regressed on the market factor",
        "tab:q1e-market-regressions",
        [r"$\alpha$", r"Mkt--RF"],
        market_results,
    )
    write_regression_table(
        FF3_TABLE_PATH,
        "Normalized principal components regressed on the Fama--French factors",
        "tab:q1e-ff3-regressions",
        [r"$\alpha$", r"Mkt--RF", r"HML", r"SMB"],
        ff3_results,
    )

    print(f"Sample: {dates[0]} through {dates[-1]} (T={len(dates)})")
    print(f"Top three covariance eigenvalues: {eigenvalues}")
    print(f"Largest-absolute-loading indices (zero based): {sign_indices}")
    print(
        "Largest absolute loadings: "
        f"{eigenvectors[sign_indices, np.arange(3, dtype=int)]}"
    )
    print(f"Normalized PC volatility: {normalized_components.std(axis=0, ddof=0)}")
    print(f"Market-factor volatility: {np.std(market_factor, ddof=0):.12f}")
    for name, regression_results in (
        ("Market", market_results),
        ("FF3", ff3_results),
    ):
        print(f"{name} regressions:")
        for component, result in enumerate(regression_results, start=1):
            print(
                f"  PC{component}: coefficients={result.coefficients}, "
                f"t={result.t_statistics}, adj_R2={result.adjusted_r_squared:.12f}, "
                f"q={result.pilot_lag}, raw_L={result.raw_bandwidth:.12f}, "
                f"L={result.bandwidth}"
            )
    print(f"Wrote: {MARKET_TABLE_PATH}")
    print(f"Wrote: {FF3_TABLE_PATH}")


if __name__ == "__main__":
    main()
