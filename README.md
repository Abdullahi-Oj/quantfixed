# QuantFixed

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Tests](https://img.shields.io/badge/Tests-33%20passing-2EA44F)](https://pytest.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

QuantFixed is a lightweight fixed-income analytics framework for teaching, prototyping, and research-oriented bond and yield-curve work. It is built to provide a transparent Python implementation of core fixed-income concepts, making it easier to inspect, extend, and integrate than large commercial analytics stacks.

QuantFixed was created to make fixed-income analytics more approachable by combining a clean domain model layer with a visual Streamlit dashboard. The project is designed to help users understand how zero curves, discount factors, forward rates, and bond cashflow schedules fit together in a single workflow.

## Dashboard preview

![QuantFixed Dashboard](docs/images/dashboard.svg)

## Why QuantFixed exists

The project addresses a common gap in quantitative finance tooling: many environments are either too opaque for learning or too heavy to use for quick experimentation. QuantFixed aims to provide a clean, inspectable foundation for fixed-income concepts that can be used in education, prototyping, and research workflows.

## Architecture

```mermaid
flowchart LR
    A[Market Data] --> B[YieldCurve]
    B --> C[Discount Factors]
    C --> D[Bond]
    D --> E[Cashflow Schedule]
    E --> F[Pricing / Risk]
    F --> G[Streamlit Dashboard]
```

## Core capabilities

| Module | Capability | Status |
| --- | --- | --- |
| Yield Curve | Interpolation and extrapolation | ✅ |
| Yield Curve | Zero-rate and discount-factor lookup | ✅ |
| Yield Curve | Forward-rate calculation | ✅ |
| Yield Curve | Cubic spline interpolation | ✅ |
| Bond Model | Validation and metadata | ✅ |
| Bond Model | Cashflow schedule generation | ✅ |
| Dashboard | Streamlit UI | ✅ |
| Pricing | Clean / dirty pricing | 🚧 |
| Risk | Duration / convexity / DV01 | 🚧 |

## Supported analytics

QuantFixed currently supports:

- zero-rate interpolation across pillar tenors
- discount-factor derivation from the curve
- implied forward-rate calculation between points on the curve
- flat-zero, flat-forward, and natural extrapolation policies
- basis-point curve bumping
- bond cashflow schedule generation

Planned analytics capabilities include:

- Yield to Maturity (YTM)
- Bond duration
- Modified duration
- PV01 / DV01
- Convexity
- Clean price and dirty price
- Accrued interest

## Interpolation and day-count support

The current curve implementation uses cubic spline interpolation. The supported day-count conventions in the codebase include:

- ACT/ACT
- ACT/365
- 30/360

## Design Principles

- Clear separation between domain logic and presentation
- Immutable analytical objects where practical
- Strong validation using Pydantic
- Reusable components for research and production prototypes
- Transparent implementations over opaque abstractions

## Future Research

The repository is positioned as a foundation for more advanced fixed-income research, including:

- Nelson–Siegel and Svensson yield-curve models
- Bootstrapping from coupon-bearing bonds
- OIS discounting
- Multi-curve framework development
- Interest-rate swaps
- Hull–White and other short-rate models
- Key-rate duration analysis
- Credit spread analytics

## Documentation

Additional technical notes, examples, and implementation details can be found in the `docs/` directory.

## Repository structure

```text
quantfixed/
  analytics/        # analytics helpers and reporting modules
  config/           # settings and constants
  core/             # shared utilities and schedule primitives
  curves/           # yield curve implementation
  market/           # market-data and loader support
  models/           # bond and fixed-income domain models
  pricing/          # pricing and solve routines
  risk/             # risk-centric modules
  utils/            # shared utility code
  visualization/    # visualization helpers
app.py               # Streamlit application entry point
examples/            # example workflows and scripts
docs/                # documentation folder
notebooks/           # analysis notebooks
tests/               # unit, regression, and integration tests
```

## Technology stack

- Python 3.12+
- NumPy
- Pandas
- SciPy
- Streamlit
- Pydantic
- Loguru
- Pytest

## Quick start

### 1. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

The recommended install path is through the repository dependency file:

```powershell
python -m pip install -r requirements.txt
```

Or install directly if needed:

```powershell
python -m pip install streamlit pandas numpy scipy pydantic loguru pytest
```

### 3. Run the dashboard

From the project root:

```powershell
streamlit run app.py
```

If the virtual environment is not already activated, use:

```powershell
cd "C:\Users\Ddr Group\Downloads\quantfixed-project"
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Running tests

The current test suite validates the key yield-curve and bond behavior.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/unit -q
```

## Example usage pattern

The dashboard in [app.py](app.py) demonstrates the core workflow:

1. create a `YieldCurve` from pillars and zero rates
2. create a `Bond` from issue and maturity data
3. bump the curve in basis points
4. inspect zero rates, discount factors, and forward rates
5. generate the bond cashflow schedule

A minimal Python example looks like this:

```python
from datetime import date
from quantfixed.curves.yield_curve import YieldCurve
from quantfixed.models.bond import Bond
from quantfixed.core.schedule import generate_schedule

curve = YieldCurve(
    as_of_date=date(2024, 1, 15),
    pillars=[0.5, 1.0, 2.0, 5.0, 10.0, 30.0],
    zero_rates=[0.050, 0.048, 0.045, 0.042, 0.043, 0.045],
    currency="USD",
    day_count_convention="ACT/365",
)

bond = Bond(
    isin="US0000000001",
    issue_date=date(2024, 1, 15),
    maturity_date=date(2034, 1, 15),
    coupon_rate=0.05,
    face_value=100.0,
    frequency=2,
    day_count_convention="ACT/ACT",
    calendar="USD",
    currency="USD",
)

schedule = generate_schedule(bond, date(2024, 1, 15))
print(len(schedule))
```

## Current verified state

The repository has been validated in the current environment and is confirmed to support:

- successful import of the `quantfixed` package
- a passing unit test suite (`33 passed in 1.97s`)
- successful startup of the Streamlit dashboard on `http://localhost:8502` during the latest headless validation run

## Project status

QuantFixed is currently in a functional demo and analytics-dashboard stage with a clean, modular layout, focused on transparent fixed-income exploration rather than opaque black-box pricing.

### Included now

- robust curve validation and interpolation
- bond validation and schedule generation
- an interactive Streamlit dashboard with curve and schedule feedback
- unit-test coverage for the core curve behavior

### Next-stage roadmap

Planned enhancements include:

- richer pricing analytics and dirty/clean price breakdowns
- duration, convexity, and DV01-style risk views
- portfolio-level holdings analysis
- scenario and stress testing
- deeper market-data integration
- improved reporting and visualization polish

## Acknowledgements

QuantFixed draws on established fixed-income principles and is intended as an educational, research-oriented, and prototype-focused implementation.

## Disclaimer

QuantFixed is intended for education, research, and prototyping. It is not designed for production trading or investment decision-making without independent validation.

## Contribution guidance

Before extending the project:

- keep domain-model logic distinct from UI logic
- preserve validation and immutability assumptions in the curve model
- add tests for new analytical behavior
- prefer clean, maintainable abstractions in the dashboard layer

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE) for the full text.
