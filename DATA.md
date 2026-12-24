# Data dictionary

Energy is in kWh, money in UAE dirhams (AED), temperature in °C. "Case" is `low` (careful home), `central`
(typical) or `high` (leaky, hot home), defined in `data/assumptions.json`.

## Model results

`data/model_annual.csv`: one row per home, envelope, thermostat setting (20 to 27 °C) and case; coastal point,
climate of 2016 to 2025, own air conditioners on the DEWA meter.

| Column | Meaning |
|---|---|
| `home` | `studio`, `flat_1br`, `flat_2br`, `townhouse_3br`, `villa_4br` |
| `envelope` | `current_rules`, `earlier_insulated`, `uninsulated` |
| `thermostat_c` | thermostat setting |
| `case` | `low`, `central`, `high` |
| `cooling_heat_kwh` | heat the air conditioner removes in a year, sensible and latent |
| `cooling_kwh` | electricity used for it |
| `other_kwh` | the home's other electricity in the year |
| `cooling_cost_aed` | DEWA bill with cooling minus the bill without it, with fuel surcharge and VAT |
| `bill_aed` | the year's electricity bill |
| `cooling_share_of_kwh`, `cooling_share_of_cost` | cooling as a share of the year's electricity and of its cost |
| `capacity_tons` | the model's own estimate of the cooling capacity the home needs, tons of refrigeration; cooling agreements are usually written for more |

`data/model_monthly.csv`: the same by `month` (1 to 12).

## Weather inputs

| File | Columns |
|---|---|
| `data/degree_hours.csv` | `point` (coast, coast_west towards Jebel Ali, suburbs, inland), `period` (for example 2016-2025), `month`, `base_c`, `degree_hours` (mean sum of degrees above the base over the month's hours), `hours_above` |
| `data/degree_hours_by_year.csv` | `point`, `year`, `base_c`, `degree_hours` for the whole year |
| `data/moisture_hours.csv` | `point`, `period`, `month`, `indoor_g_per_kg` (moisture of the indoor air the unit holds), `moisture_hours` (sum over all hours of the month of grams of water per kilogram of air above it) |
| `data/climate_months.csv` | `point`, `period`, `month`, `hours`, mean temperature, mean dew point, mean humidity ratio, the 99.6th percentile temperature |
| `data/solar_by_month.csv` | `month`, mean irradiance over all hours in W/m² on a horizontal surface and on walls facing north, east, south and west |

## Assumptions and prices

`data/assumptions.json`: homes (areas, outside wall, glass share, roof, people, other electricity), envelopes
(U-values and glass), the three cases, physical constants; each with its `basis`.
`data/tariffs.json`: the DEWA records by reference to dubai-home-running-costs, the district cooling tariff in force and
the regulator's caps on it.
`data/hourly_check.csv`: `home`, `method` (`monthly`: gains spread over the month as in the model; `mass`: the sun of
each hour, delayed by the building; `no_mass`: the sun of each hour at once), `cooling_heat_kwh_year`, `ratio_to_monthly`.
`data/facts.json`: the figures quoted in the README, written by `scripts/build.py`.

## Official series, `data/official/`

| File | Columns |
|---|---|
| `residential_electricity_by_year.csv` | `year`, `residential_customers`, `residential_gwh`, `kwh_per_customer`, and whether the same total stands in DEWA's statistics booklet |
| `power_generation_by_month.csv` | `year`, `month`, `generation_mwh`, `gwh_per_day`, cooling degree days of the month to bases 18 and 24 °C, mean temperature, and whether the year's sum matches the published total (years that do not are left out of the fit) |
| `chiller_plant_by_month.csv` | `year`, `month`, `cooling_ton_hours`, `plant_kwh`, `kwh_per_ton_hour`, degree days |
| `housing_units_2019.csv` | `kind` of housing unit, `units`, `share_of_all`; Dubai Statistics Centre |
| `summary.json` | the comparison figures quoted in the README |

## `tests/vectors.json`

145 inputs to `estimate()` with expected results, shared by the Python and JavaScript tests.
