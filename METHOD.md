# Method

Everything here is implemented twice, in [`python/dubai_cooling_costs/__init__.py`](python/dubai_cooling_costs/__init__.py)
and [`docs/model.js`](docs/model.js), and the two are held equal by `tests/vectors.json`.

## 1. Weather statistics

From the hourly ERA5 record of a point (coast, south-west coast, suburbs, inland) and a period of years, for each calendar month
and each whole-degree base temperature `b` from 8 to 34 °C, with linear interpolation between them:

- `CDH(b)`: cooling degree hours, the sum over hours of `max(0, T - b)`, averaged per month over the years;
- `HA(b)`: the number of hours with `T > b`;
- `MH(t)`: moisture hours for a thermostat setting `t`, the sum over all hours of the month of
  `max(0, w_out - w_in)`, where `w` is grams of water per kilogram of dry air, `w_out` from the dew point and
  `w_in` the air at `t` and 50% relative humidity.

Sun: mean irradiance (W/m², over all 24 hours) on a vertical surface facing north, east, south and west and on
the roof, by month, derived from NASA POWER's hourly horizontal, direct and diffuse irradiance, 2015 to 2024.

## 2. The home

Heat loss coefficient, W/K:

    H = U_wall * A_wall + U_window * A_window + U_roof * A_roof + 0.335 * ACH * V

with `ACH` the air changes per hour and `V` the volume. Gains that do not depend on the outdoor temperature, W,
as monthly means:

    G = solar through glass (irradiation * A_window * g * shading)
      + sun on opaque walls and roof (U * A * absorptance * irradiation * outside surface resistance)
      + people (75 W each, present 60% of the time)
      + 80% of the other electricity

The home needs cooling when the outdoor temperature is above the balance temperature

    T_bal = thermostat - G / H

but never below `thermostat - margin`: in hours cooler than that a window is opened instead (the margin is 1, 2
or 4 °C in the three cases).

## 3. Heat removed in a month

    sensible = ( H * CDH(T_base) + (H * (T_base - thermostat) + G) * HA(T_base) ) / 1000            kWh
    latent   = 0.000817 * ACH * V * MH(thermostat) * HA(T_base) / hours in the month                 kWh

`T_base` is the higher of `T_bal` and `thermostat - margin`. In every hour warmer than `T_base` the unit removes
the heat that flows in, `H * (T - thermostat)`, and the gains `G`; the line above is that sum written with the
monthly statistics. The latent term is the energy to condense the
moisture that outside air brings in, taken for the share of the month's hours in which the unit runs.

## 4. Electricity and money

    cooling kWh = (sensible + latent) / COP
    cooling AED = bill(other kWh + cooling kWh) - bill(other kWh)

where `bill` is DEWA's slab tariff applied band by band, plus the fuel surcharge per kWh, plus 5% VAT. The
tariff figures are the records of dubai-home-running-costs, kept by reference in
[`data/tariffs.json`](data/tariffs.json); a test compares the two repositories.

## 5. District cooling

    ton-hours     = (sensible + latent) / 3.517
    consumption   = ton-hours * (consumption charge + fuel surcharge)
    capacity      = contracted tons * capacity charge per ton per year / 12, every month
    contracted tons, if not given = peak load at 46 °C outdoors with twice the July mean solar gain, plus 15%

plus 5% VAT. The electricity bill then carries only the other electricity.

## 6. The three cases

| | Careful home | Typical | Leaky, hot home |
|---|---|---|---|
| Seasonal COP | 3.5 | 2.8 | 2.1 |
| Air changes per hour | 0.3 | 0.5 | 0.8 |
| Sun reaching the glass | 50% | 70% | 90% |
| Other electricity | 85% | 100% | 115% |
| Added to outdoor temperature | 0 | 0 | +1 °C |
| Open-window margin | 1 °C | 2 °C | 4 °C |

The exact values and the basis of each are in [`data/assumptions.json`](data/assumptions.json); the table above
is a reading aid, and that file is what the code uses.

## 7. What a steady-state sum cannot do

It has no thermal mass, so it does not show the evening peak or the saving from a setback; it treats a month as
a sum of independent hours. For yearly and monthly energy this is the standard degree-hour approach; for sizing a
unit or an hourly load profile use a building simulation.
