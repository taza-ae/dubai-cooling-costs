<p align="center"><a href="https://taza.ae/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/cover-dark.webp">
  <img src="img/cover-light.webp" alt="Dubai cooling costs: what the heat does to a home's electricity bill, month by month. By Taza." width="100%">
</picture></a></p>

# Dubai cooling costs

What Dubai's heat does to a home's electricity bill, **month by month, as an open model**: cooling demand from 46
years of hourly temperature and humidity, a simple heat balance of the home, and the official DEWA slab tariff with
its fuel surcharge. Five home types, three ways of building, any thermostat setting, a low and a high case around
every figure, and the district-cooling case priced from a provider's published tariff.

> **A one-bedroom flat kept at 24 °C spends about AED 1,343 a year on cooling
> (AED 775 to 2,625): its electricity bill is about
> AED 279 in August and AED 105 in January. Every degree warmer on the
> thermostat takes about 9% off the cooling.** A model, not metered
> bills; climate of 2016 to 2025, DEWA tariff of December 2026.

Written by [Taza](https://taza.ae/), a Dubai company that makes a free map of Dubai homes and publishes open data
about the city. People choosing a home here ask what the summer will cost; we did not find that published by month, so we
built the sum in the open, where every assumption can be changed.

**[Open the calculator](https://taza-ae.github.io/dubai-cooling-costs/)** (English and Arabic, works on a phone)

<p align="center"><img src="img/calculator.webp" alt="The calculator on a phone: moving the thermostat from 20 to 27 °C changes the yearly cooling cost and the bill of every month." width="320"></p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/bill-by-month-dark.svg">
  <img src="img/bill-by-month-light.svg" alt="Two bar charts of the monthly electricity bill of a one-bedroom flat and a four-bedroom villa in Dubai, split into cooling and everything else, with a low-to-high range on each month." width="100%">
</picture>

*A model with stated assumptions, not advice and not a forecast of your bill. Your own meter prevails.*

## What it says

Built to the current rules, thermostat at 24 °C, own air conditioners on the DEWA meter, typical case with the
careful-to-leaky range in brackets. From [`data/model_annual.csv`](data/model_annual.csv).

| Home | Cooling, kWh a year | Cooling, AED a year | Bill in August, AED | Bill in January, AED |
|---|---:|---:|---:|---:|
| Studio flat, 40 m² | 2,692 (1,569 to 5,219) | 820 (478 to 1,589) | 177 | 74 |
| One-bedroom flat, 70 m² | 4,410 (2,544 to 8,621) | 1,343 (775 to 2,625) | 279 | 105 |
| Two-bedroom flat, 120 m² | 7,307 (4,203 to 14,328) | 2,225 (1,280 to 4,440) | 446 | 153 |
| Three-bedroom townhouse, 200 m² | 13,114 (7,765 to 25,297) | 4,087 (2,364 to 8,344) | 808 | 232 |
| Four-bedroom villa, 350 m² | 25,840 (15,631 to 49,021) | 8,782 (5,043 to 18,272) | 1,663 | 401 |

- **Cooling is 57% of the one-bedroom flat's electricity over a year**, and
  55% of the cooling falls in June to September.
- **About 31% of the heat an air conditioner removes is moisture**, not
  temperature. A model that counts degrees only misses nearly a third of a coastal summer.
- **The range is wide on purpose.** The same flat costs AED 775 with an efficient
  unit, tight windows and good shading, and AED 2,625 with an old unit, leaks and
  bare glass. The unit's efficiency alone moves it from AED 1,074 to 1,791, air leaks from AED 1,110 to 1,693.
- **Insulation and double glazing nearly halve a villa's cooling.** The same four-bedroom villa costs AED 8,782 a year
  built to the current rules and AED 16,921 uninsulated with single glazing.
- **The climate has moved.** The same flat needed 3,811 kWh a year in the weather of
  1980 to 1989 and needs 4,410 kWh in that of 2016 to 2025,
  16% more.

### The thermostat

Yearly cooling cost of the one-bedroom flat, AED:

| 20 °C | 21 °C | 22 °C | 23 °C | 24 °C | 25 °C | 26 °C | 27 °C |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,803 | 1,693 | 1,579 | 1,461 | 1,343 | 1,226 | 1,114 | 1,008 |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/thermostat-dark.svg">
  <img src="img/thermostat-light.svg" alt="Line chart: yearly cooling cost against thermostat setting for five home types." width="100%">
</picture>

DEWA's own rule of thumb is lower: raising the thermostat by 1 °C can cut the electricity used for cooling by up to
5% ([Gulf News, 28 November 2026](https://gulfnews.com/uae/how-much-electricity-could-you-save-by-raising-your-ac-thermostat-by-1c-1.500763993)). The model's figure is for a home that keeps one setting day and night all
year; Dubai's outdoor average is only a few degrees above the setting, so each degree is a large share of the heat
that gets in. Take 5% to 9% as the range.

## Compared with official figures

A model is worth as much as its checks. Three official series from Dubai's open data portal, tidied by
[`scripts/official.py`](scripts/official.py) into [`data/official/`](data/official):

| Official figure | What it says | What the model says |
|---|---|---|
| DEWA residential consumption, 2025 | 19,188 kWh per residential account (1,003,334 accounts, 19,252 GWh) | 5,092 kWh for a studio to 37,840 for a villa. The city average sits between the two-bedroom flat (12,107) and the townhouse (20,314), where an average over flats, townhouses and villas should |
| City power generation by month | 162.4 GWh a day in August against 81.3 in January; generation follows cooling degree days with R² 0.978, and about 49% of the year's generation moves with temperature | cooling is 57% of a flat's electricity; homes are more seasonal than a city that also runs offices, industry and desalination |
| A metered chiller plant, 81 months | 0.713 kWh of electricity per ton-hour of cooling (0.628 to 0.846), a COP of 4.93; monthly cooling follows degree days with R² 0.947 | split units are taken at a seasonal COP of 2.1 to 3.5; a central plant is that much more efficient, which is the engineering case for district cooling |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/city-load-dark.svg">
  <img src="img/city-load-light.svg" alt="Dubai's power generation by month against cooling degree days." width="100%">
</picture>

No official source publishes the electricity use of a typical flat by month. Where the model and the official
figures can be compared they agree on the shape of the year and on the share that follows the heat; the level for a
given home stays an estimate, which is why every figure has a range.

## District cooling

In many towers the chilled water comes from a district plant and is billed by a cooling company, not DEWA. The
structure is set by [Executive Council Resolution 6 of 2021](SOURCES.md): a capacity charge on the contracted tons
of refrigeration, paid all year, and a consumption charge on the ton-hours used. One provider, Empower, published
its tariff in its 2022 prospectus: AED 0.568 per ton-hour, AED 750 per ton a year, and a fuel surcharge that moved
between AED 0.047 and 0.083 per ton-hour. Emicool publishes the structure of its bill and no rates.

For the one-bedroom flat the model gives about **AED 3,222 a year
(AED 2,294 to 4,721)** on that tariff: AED 2,334
for 3,511 ton-hours and AED 889 for 1.13 tons of capacity,
against AED 1,343 for its own units on the DEWA meter. Three things to read with it:

- A ton-hour of cooling costs AED 0.306 to 0.51 in electricity from a
  split unit, depending on its efficiency, and AED 0.646 to
  0.684 from the district network. The district price also pays for the
  plant, its upkeep and its replacement, which the owner of split units pays separately and this model does not count.
- The capacity charge is due in January as in August, and agreements are often written for more tons than this
  model's estimate. The calculator takes the figure from your agreement.
- In many buildings the owner or the service charge carries the capacity charge and the tenant pays consumption.
  The calculator has a switch for that.

## How it works

1. **Weather.** Hourly temperature and humidity for three points of the city from ERA5, through the cache of
   [dubai-climate](https://github.com/taza-ae/dubai-climate). [`scripts/degree_hours.py`](scripts/degree_hours.py)
   turns them into cooling degree hours for every base temperature, hours above the base, and moisture hours, by
   month and period. Sun on walls and windows by orientation comes from NASA POWER.
2. **The home.** Heat enters through walls, roof and glass, with the outside air, as sunshine through windows, and
   from people and appliances. The model finds the outdoor temperature at which the home starts to need cooling
   and sums the heat above it, plus the moisture the unit has to condense.
3. **Electricity.** Heat divided by the unit's seasonal efficiency (COP).
4. **Money.** The DEWA bill with cooling minus the bill without it, slab by slab, so cooling is priced at the
   slabs it pushes the home into.

The formulas are in [METHOD.md](METHOD.md); every number that is not measured is in
[`data/assumptions.json`](data/assumptions.json) with its basis.

```python
import sys; sys.path.insert(0, "python")
from dubai_cooling_costs import estimate

e = estimate(home="flat_2br", envelope="current_rules", thermostat_c=23)
e["year"]["cooling_cost_aed"], [m["bill_aed"] for m in e["months"]]
estimate(home="villa_4br", scenario="high", point="inland", cop=2.4)    # any assumption can be overridden
estimate(home="flat_1br", system="district", contracted_tons=2.5)
```

The same model runs in the browser ([`docs/model.js`](docs/model.js)); 145 shared cases keep the two equal.

## Limits

- **A steady-state model.** No hour-by-hour simulation of the building's mass, no setback while the home is empty,
  one thermostat setting all year.
- **ERA5 is a grid, not a street.** At the coastal point it reads 1.4 °C below the airport station by day; the high
  case adds a degree. Towers, courtyards and sea breeze are not resolved.
- **Flats are modelled on a middle floor** with neighbours at the same temperature. A top-floor or corner flat
  sits nearer the high case.
- **Not counted:** servicing and replacing units, fan coil electricity under district cooling, cooling of
  corridors and lobbies paid through service charges.
- **Tariff:** DEWA's residential slab table. The rates DEWA applies to UAE nationals' homes are not modelled.

## Files

| File | What it is |
|---|---|
| [`data/model_annual.csv`](data/model_annual.csv), [`data/model_monthly.csv`](data/model_monthly.csv) | the model's results for every home, envelope, thermostat setting and case |
| [`data/degree_hours.csv`](data/degree_hours.csv), [`data/moisture_hours.csv`](data/moisture_hours.csv), [`data/solar_by_month.csv`](data/solar_by_month.csv) | the weather the model runs on, by month |
| [`data/assumptions.json`](data/assumptions.json), [`data/tariffs.json`](data/tariffs.json) | every assumption and every price |
| [`data/official/`](data/official) | the official series it is compared with |
| [`python/`](python), [`docs/`](docs) | the model in Python, and the calculator with the same model in JavaScript |
| [METHOD.md](METHOD.md), [DATA.md](DATA.md), [SOURCES.md](SOURCES.md) | formulas, columns, sources and their licences |

```bash
python3 scripts/build.py && python3 scripts/make_vectors.py && python3 scripts/figures.py
python3 tests/test_model.py && node tests/test_model.mjs
```

`scripts/degree_hours.py`, `scripts/solar.py` and `scripts/official.py` rebuild the inputs from the hourly cache of
dubai-climate, NASA POWER and the portal's files; their outputs are committed, so the model builds without them.

## Questions

**How much does air conditioning cost a month in Dubai?** For a one-bedroom flat at 24 °C the model gives about
AED 193 of cooling in August (AED 113 to
364) and AED 20 in January.

**Why is my summer bill more than double my winter bill?** Cooling is more than half of a flat's yearly
electricity and half of it falls in four months; and DEWA's slabs make each extra kWh dearer once a home passes
2,000 kWh in a month.

**Does 1 °C on the thermostat matter?** About 9% of the cooling per
degree around 24 °C in this model; DEWA says up to 5%.

**Is district cooling more expensive?** On the one published tariff, for this model's flat, yes for the resident's
bill; see the section above for what that bill pays for and who carries the capacity charge.

**Does this include water, housing fee and sewerage?** No. Those are in
[dubai-home-running-costs](https://github.com/taza-ae/dubai-home-running-costs).

## How to credit

> Source: Taza (https://taza.ae), dubai-cooling-costs

Model results, tables, charts and text: CC BY 4.0. Code: MIT. The official series keep the licence of Dubai's open
data portal. See [LICENSE.md](LICENSE.md), [SOURCES.md](SOURCES.md) and [CITATION.cff](CITATION.cff).

## More open data from Taza

- [Dubai climate at home](https://github.com/taza-ae/dubai-climate): balcony evenings, hot nights and humidity by
  month since 1940
- [UAE utility tariffs](https://github.com/taza-ae/uae-utility-tariffs): electricity and water rates of the seven
  emirates side by side, with a bill function for Python and JavaScript
- [Dubai home running costs](https://github.com/taza-ae/dubai-home-running-costs): DEWA tariffs, the housing and
  sewerage fees, Salik and parking as data, with Python and JavaScript libraries
- [Dubai sunlight](https://github.com/taza-ae/dubai-sunlight): hours and strength of sun on each side of a home,
  month by month
- [All open data and tools from Taza](https://taza.ae/open-data/), also on [GitHub](https://github.com/taza-ae)
