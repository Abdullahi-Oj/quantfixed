# QuantFixed Feature Roadmap

This document turns the proposed repository roadmap into a structured implementation plan for the QuantFixed fixed-income analytics engine.

## Executive Summary

QuantFixed should evolve in a staged sequence that prioritizes mathematical completeness before engineering maturity. The primary goal is to build a credible fixed-income analytics core that can support pricing, risk measurement, and curve analysis with transparent Python implementations.

The recommended sequence is:

1. Complete the quantitative finance engine
2. Add portfolio analytics
3. Add market data integration
4. Improve documentation and examples
5. Add CI/CD and release engineering
6. Add production-readiness controls

---

## Phase 1: Complete the Quantitative Finance Engine

Priority: Highest

Goal: Make QuantFixed analytically complete enough to serve as a serious fixed-income library foundation.

### 1.1 Bond Pricing

#### Tasks
- Implement clean price calculation
- Implement dirty price calculation
- Implement accrued interest calculation
- Validate pricing against known bond conventions and settlement assumptions

#### Acceptance Criteria
- Clean and dirty price are produced from the same curve and bond inputs
- Accrued interest is consistent with the selected day-count convention
- Pricing outputs are unit-tested with deterministic reference examples

### 1.2 Yield Analytics

#### Tasks
- Implement Yield to Maturity (YTM)
- Implement current yield
- Add solver support for YTM calculation where applicable
- Document assumptions used for coupon frequency, settlement date, and date conventions

#### Acceptance Criteria
- YTM can be solved from bond cashflow data and market price inputs
- Current yield is computed from coupon and price inputs
- Edge cases such as zero coupon or irregular settlement are handled cleanly

### 1.3 Interest-Rate Risk

#### Tasks
- Implement Macaulay Duration
- Implement Modified Duration
- Implement DV01 / PV01
- Implement Convexity
- Ensure risk metrics are derived from the same curve and cashflow assumptions used for pricing

#### Acceptance Criteria
- Duration and convexity outputs are reproducible and mathematically consistent
- DV01/PV01 is measurable in a comparable basis-point framework
- Risk metrics are documented with formulas and assumptions

### 1.4 Curve Analytics

#### Tasks
- Implement curve bootstrapping from coupon-bearing bond inputs
- Add Nelson–Siegel curve fitting
- Add Nelson–Siegel–Svensson curve fitting
- Support curve comparison and calibration diagnostics

#### Acceptance Criteria
- The bootstrap process produces a consistent zero curve or discount curve
- Nelson–Siegel and Nelson–Siegel–Svensson models can be fit and evaluated
- Curve fitting quality is testable against synthetic and benchmark data

### Phase 1 Deliverable

A mathematically credible fixed-income analytics core capable of pricing bonds, evaluating yields, measuring interest-rate risk, and fitting or constructing curves.

---

## Phase 2: Portfolio Analytics

Priority: High

Goal: Extend the single-bond engine into portfolio-level analytics.

### Tasks
- Implement portfolio valuation
- Implement portfolio duration
- Implement portfolio DV01
- Add exposure by maturity bucket
- Add sector and currency summaries
- Add cashflow aggregation across bonds

### Acceptance Criteria
- Portfolio metrics can be aggregated from bond-level analytics
- Portfolio exposures are transparent and explainable
- Cashflow schedules can be combined into a portfolio cashflow view

### Phase 2 Deliverable

A portfolio analytics layer that transforms the single-bond engine into a practical research and analysis toolkit.

---

## Phase 3: Market Data Integration

Priority: High

Goal: Replace manual curve inputs with practical data ingestion for research workflows.

### Tasks
- Add CSV input support
- Add Excel input support
- Add FRED integration where applicable
- Add government and market yield-curve data loaders
- Normalize datasets into the internal curve model format

### Acceptance Criteria
- Curves can be loaded from common file formats with minimal manual transformation
- Data ingestion preserves validation and reproducibility controls
- Unsupported or missing market inputs fail clearly with actionable errors

### Phase 3 Deliverable

A market-data integration layer that turns the library into a more realistic research tool.

---

## Phase 4: Documentation

Priority: High

Goal: Improve the developer experience and analytical transparency.

### Tasks
- Write API reference documentation
- Document mathematical formulas and assumptions
- Add worked examples
- Add tutorials and walkthroughs
- Add Jupyter notebook-based examples

### Acceptance Criteria
- New users can install, run, and understand the library from the repository alone
- Each core analytical method has a documented formula and usage pattern
- Examples cover both exploratory and benchmark-style workflows

### Phase 4 Deliverable

A documentation set that makes the fixed-income engine understandable, reproducible, and reusable.

---

## Phase 5: Engineering Maturity

Priority: Medium

Goal: Increase maintainability and release confidence after the analytics core is solid.

### Tasks
- Add GitHub Actions for CI
- Test across multiple Python versions
- Add code coverage reporting
- Add release/versioning workflows
- Add packaging for PyPI
- Add Docker support

### Acceptance Criteria
- Pull requests are validated automatically
- Core tests run consistently across supported Python versions
- Package distribution is reproducible and maintainable

### Phase 5 Deliverable

A stable engineering workflow suitable for project growth and external collaboration.

---

## Phase 6: Production Readiness

Priority: Medium-Low

Goal: Prepare the library for institutional or operational use after the analytical core has matured.

### Tasks
- Add performance profiling
- Improve logging and observability
- Harden error handling and validation
- Add configuration management
- Add reproducibility controls
- Add audit trail support
- Conduct security reviews

### Acceptance Criteria
- The library can be run with predictable and inspectable operational behavior
- Failures are understandable and traceable
- The system is appropriate for controlled deployment scenarios, not just research exploration

### Phase 6 Deliverable

A production-oriented operating model for a mature analytics platform.

---

## Recommended Sequencing

### Priority order

1. Bond pricing and yield analytics
2. Interest-rate risk analytics
3. Curve analytics and bootstrap support
4. Portfolio analytics
5. Market-data integration
6. Documentation and examples
7. CI/CD and packaging
8. Production-readiness controls

---

## Suggested Implementation Strategy

### Sprint 1
- Bond pricing fundamentals
- Accrued interest and settlement logic
- YTM and current yield

### Sprint 2
- Macaulay duration
- Modified duration
- DV01 / PV01
- Convexity

### Sprint 3
- Yield-curve bootstrapping
- Nelson–Siegel model
- Nelson–Siegel–Svensson model

### Sprint 4
- Portfolio valuation and portfolio risk summaries
- Maturity-bucket and currency exposure views

### Sprint 5
- CSV/Excel/FRED integration
- Benchmark and load-test validation

### Sprint 6
- Documentation, examples, notebook updates
- Release and packaging preparation

---

## Notes for Execution

The analytical engine should be built and validated before any heavy DevOps investment. In fixed-income work, financial correctness is more valuable than deployment polish. Once pricing, yield, duration, and curve construction functions are mathematically trustworthy, the remaining phases can be used to improve usability, reproducibility, and operational maturity.
