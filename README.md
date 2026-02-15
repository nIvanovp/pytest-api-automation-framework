# Open-Meteo API Test Automation

Automated API tests for the [Open-Meteo](https://open-meteo.com/) weather forecast API, built with **Python 3.10+**, **requests**, **Pydantic**, **pytest**, and **Allure**.

---

## Demo

![Test run demo](media/output.gif)

---

## Test Cases

| # | Test class / method | Purpose | Validations |
|---|---------------------|---------|-------------|
| 1 | `TestCurrentWeather::test_current_weather[Berlin\|Tokyo]` | Verify the `current_weather` object (parametrized over two cities) | Status 200 · Pydantic schema parse · Lat/lon proximity (±0.1°) · Temperature in [-50, 55] · Windspeed ≥ 0 |
| 2 | `TestHourlyForecast::test_hourly_temperature[Berlin\|Tokyo]` | Verify hourly temperature arrays (parametrized over two cities) | Status 200 · Schema parse · Lat/lon proximity · `time` and `temperature_2m` array lengths match · All temperatures in [-90, 60] |
| 3 | `TestDailyForecast::test_daily_min_max[Berlin\|Tokyo]` | Verify daily min/max temps (parametrized over two cities) | Status 200 · Schema parse · Lat/lon proximity · `time`, `max`, `min` array lengths match · Temperatures in range · min ≤ max for every day |
| 4 | `TestInvalidCoordinates::test_invalid_coordinates[bad-lat\|bad-lon\|bad-both]` | Reject out-of-range coordinates | Status 400 · `ErrorResponse` schema parse · `error` is True · `reason` non-empty |
| 5 | `TestMalformedParams::test_malformed_params[non-numeric-lat\|bad-hourly-variable]` | Reject malformed / non-parseable parameter values | Status 400 · `ErrorResponse` schema parse · `error` is True · `reason` non-empty |

---

## Validation Strategy

Every test follows a **three-layer assertion** approach:

| Layer | What it checks | Why |
|-------|----------------|-----|
| **Status code** | HTTP response code equals the expected value (200 or 400) | Fast-fail on unexpected server behaviour; catches transport & routing issues before inspecting the body. |
| **Schema (Pydantic)** | Response JSON parses against a typed Pydantic model | Detects structural drift — missing fields, wrong types — early. `ValidationError` gives a readable diff, which makes failures self-documenting. |
| **Content rules** | Domain-specific invariants: coordinate proximity, array consistency, numeric plausibility, min ≤ max | Status + schema can both pass while the data is logically wrong. Content rules catch silent data corruption — e.g. the API returning a temperature of 9999 or arrays of mismatched length. |

Negative tests additionally verify the **error contract** (`error: true`, non-empty `reason`), ensuring the API communicates failures clearly.

---

## Running Locally

### Prerequisites

* Python 3.10+
* (Optional) [Allure CLI](https://docs.qameta.io/allure/#_installing_a_commandline) for viewing reports

### Install & run

```bash
# create a virtual environment (recommended)
python -m venv .venv && source .venv/bin/activate

# install the project + dependencies
make install          # or: pip install -e ".[dev]"

# run tests (writes allure-results/)
make test             # or: pytest
```

### View the Allure report

```bash
make allure-report    # generate from allure-results/
make allure-open      # open in browser
```

Or manually:

```bash
allure generate allure-results -o allure-report --clean
allure open allure-report
```

---

## Running in Docker

```bash
# build the image
make docker-build     # or: docker build -t home-test-api .

# run tests; results are mounted back to the host
make docker-test
# or:
docker run --rm -v "$(pwd)/allure-results:/app/allure-results" home-test-api
```

After the container exits, generate the report locally:

```bash
allure generate allure-results -o allure-report --clean
allure open allure-report
```

---

## CI — GitHub Actions

The workflow (`.github/workflows/api.yml`) runs on every push / PR to `main` and on manual dispatch.

### How to download CI artifacts

1. Go to the **Actions** tab of the repository.
2. Select the workflow run.
3. Scroll to the **Artifacts** section at the bottom.
4. Download **allure-results** (raw data) or **allure-report** (ready-to-view HTML).
5. Unzip `allure-report` and open `index.html` in a browser, or run `allure open allure-report/`.

---

## Project Structure

```
home-test-api/
├── api/
│   ├── config/
│   │   └── settings.py          # pydantic-settings: BASE_URL, TIMEOUT, RETRY
│   ├── client/
│   │   └── open_meteo_client.py # requests session with retry adapter
│   ├── models/
│   │   ├── forecast.py          # ForecastResponse, CurrentWeather, Hourly, Daily
│   │   └── error.py             # ErrorResponse
│   └── utils/
│       ├── assertions.py        # layered assertion helpers
│       └── allure_attachments.py
├── tests/
│   ├── conftest.py              # session-scoped client fixture
│   └── test_open_meteo_forecast.py
├── .github/workflows/api.yml
├── pyproject.toml
├── pytest.ini
├── Makefile
├── Dockerfile
└── README.md
```
