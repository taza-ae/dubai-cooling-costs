<p align="center"><a href="https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-cooling-costs&utm_content=readme-cover">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/cover-dark.webp">
  <img src="img/cover-light.webp" alt="Dubai cooling costs: what the heat does to a home's electricity bill, month by month. By Taza." width="100%">
</picture></a></p>

# Dubai cooling costs

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25604595.svg)](https://doi.org/10.5281/zenodo.25604595)

How much air conditioning (AC) adds to an electricity bill in Dubai, **month by month, as an open model**: cooling
demand from 46 years of hourly temperature and humidity, a simple heat balance of the home, and the official DEWA
slab tariff with its fuel surcharge. Five home types, three ways of building, any thermostat setting, a low and a high
case around every figure, and **district cooling (chiller charges)** priced from the tariff in force today.

> **A one-bedroom flat of 70 m² kept at 24 °C spends about AED 1,456 a year on cooling
> (AED 853 to 2,729): its electricity bill is about AED 287 in August and AED 115 in January.
> On district cooling the same flat pays about AED 5,255 a year (AED 2,682 to 7,928), and the tons
> in the contract decide most of it.** A model, not metered bills; climate of 2016 to 2025, tariffs of December 2026.
>
> **Read it as a low estimate.** Weighted with the city's flats and houses, the typical case comes out
> 35% below the average DEWA residential account (19,188 kWh in 2025). The model's homes are insulated and
> of ordinary size; [what is missing, and in which direction](#compared-with-official-figures).

Written by [Taza](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-cooling-costs&utm_content=readme): the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best. People choosing a home here ask what the summer will cost; we did not find that published by month, so we
built the sum in the open, where every assumption can be changed.

**[Open the cooling cost calculator](https://taza-ae.github.io/dubai-cooling-costs/)** · [in Arabic](https://taza-ae.github.io/dubai-cooling-costs/ar/)

For context, see [how often Dubai nights stay at or above 30 °C](https://taza.ae/research/dubai-hot-nights/).

<p align="center"><img src="img/calculator.webp" alt="The calculator on a phone: moving the thermostat from 20 to 27 °C changes the yearly cooling cost and the bill of every month." width="320"></p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/bill-by-month-dark.svg">
  <img src="img/bill-by-month-light.svg" alt="Two bar charts of the monthly electricity bill of a one-bedroom flat and a four-bedroom villa in Dubai, split into cooling and everything else, with a low-to-high range on each month." width="100%">
</picture>

*A model with stated assumptions, not advice and not a forecast of your bill. Your own meter prevails.*

**Also on:** [Zenodo](https://doi.org/10.5281/zenodo.25604595) · [Hugging Face](https://huggingface.co/datasets/taza-ae/dubai-cooling-costs) · [Kaggle](https://www.kaggle.com/datasets/tazaae/dubai-cooling-costs)

## What it says

Built to the current rules, thermostat at 24 °C, own air conditioners on the DEWA meter, typical case with the
careful-to-leaky range in brackets. From [`data/model_annual.csv`](data/model_annual.csv).

| Home | Cooling, kWh a year | Cooling, AED a year | Bill in August, AED | Bill in January, AED |
|---|---:|---:|---:|---:|
| Studio flat, 40 m² | 2,937 (1,741 to 5,450) | 894 (530 to 1,660) | 182 | 80 |
| One-bedroom flat, 70 m² | 4,782 (2,802 to 8,961) | 1,456 (853 to 2,729) | 287 | 115 |
| Two-bedroom flat, 120 m² | 7,906 (4,617 to 14,868) | 2,407 (1,406 to 4,613) | 460 | 168 |
| Three-bedroom townhouse, 200 m² | 14,138 (8,477 to 26,166) | 4,422 (2,581 to 8,645) | 836 | 256 |
| Four-bedroom villa, 350 m² | 27,755 (16,974 to 50,498) | 9,465 (5,488 to 18,886) | 1,723 | 446 |

- **Cooling is 59% of the one-bedroom flat's electricity over a year**, and 53% of the cooling falls in June to
  September.
- **About 32% of the heat an air conditioner removes is moisture**, not temperature. A model that counts degrees
  only misses nearly a third of a coastal summer.
- **The range is wide on purpose.** The same flat costs AED 853 with an efficient unit, tight windows and good
  shading, and AED 2,729 with an old unit, leaks and bare glass. The unit's efficiency alone moves it from AED
  1,165 to 1,941, air leaks from AED 1,213 to 1,821.
- **Insulation and double glazing nearly halve a villa's cooling.** The same four-bedroom villa costs AED 9,465 a year
  built to the current rules and AED 18,426 uninsulated with single glazing.
- **The climate has moved.** The same flat needed 4,159 kWh a year in the weather of 1980 to 1989 and needs 4,782 kWh
  in that of 2016 to 2025, 15% more.

### The thermostat

Yearly cooling cost of the one-bedroom flat, AED:

| 20 °C | 21 °C | 22 °C | 23 °C | 24 °C | 25 °C | 26 °C | 27 °C |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,910 | 1,804 | 1,692 | 1,576 | 1,456 | 1,337 | 1,219 | 1,106 |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/thermostat-dark.svg">
  <img src="img/thermostat-light.svg" alt="Line chart: yearly cooling cost against thermostat setting for five home types." width="100%">
</picture>

DEWA's own rule of thumb is lower: raising the thermostat by 1 °C can cut the electricity used for cooling by up to
5% ([Gulf News, 28 November 2026](https://gulfnews.com/uae/how-much-electricity-could-you-save-by-raising-your-ac-thermostat-by-1c-1.500763993)). The model's figure is for a home that keeps one setting day and night all
year; Dubai's outdoor average is only a few degrees above the setting, so each degree is a large share of the heat
that gets in. Take 5% to 8% as the range.

## Compared with official figures

**The level: the model is lower than the city's average account.** DEWA sold 19,188 kWh per residential account in
2025 (1,003,334 accounts, 19,252 GWh). Flats are 81% and houses 19% of the city's homes of these two kinds (housing
statistics of 2019). How many flats have one bedroom and how many two is not published, so here are three mixes:

| Every home is | Typical case, kWh a year | Against DEWA's average | High case, kWh a year | Against DEWA's average |
|---|---:|---:|---:|---:|
| the smallest of its kind: studio, townhouse | 8,362 | 56% below | 13,171 | 31% below |
| in the middle: one-bedroom flat, between townhouse and villa | 12,378 | **35% below** | 19,736 | 3% above |
| the largest: two-bedroom flat, villa | 17,820 | 7% below | 28,691 | 50% above |

Even the largest homes do not bring the typical case up to the average. What we know about the gap:

| What | Direction | Size |
|---|---|---|
| Many homes are older than the insulation rules, and the table above is for homes built to them | model low | the middle mix without insulation uses 16,860 kWh, 12% below the average |
| Large villas: 15 Emirati family villas in Abu Dhabi used [349 kWh per m² a year](SOURCES.md), with cooling running day and night in most rooms; the model's villa uses 114 | model low | not in the model; a small number of such homes lifts an average |
| Sun and moisture arrive in the warm hours, the model spreads them over the day | model low | about 1%, measured hour by hour in [`data/hourly_check.csv`](data/hourly_check.csv) |
| Cooking, showers and laundry add moisture; pools, garden pumps and staff rooms use electricity | model low | not counted |
| Homes left empty or switched off in summer | model high | not counted |
| A DEWA account is not always one home, and the housing count is six years older | either way | unknown |

We did not raise any assumption to close the gap. The high case, an old unit in a leaky home, lands near the average.

**The shape of the year** agrees with two more official series, tidied by [`scripts/official.py`](scripts/official.py) into
[`data/official/`](data/official):

| Official figure | What it says | What the model says |
|---|---|---|
| City power generation by month | 162.4 GWh a day in August against 81.3 in January; generation follows cooling degree days with R² 0.978, and about 49% of the year's generation moves with temperature | cooling is 59% of a flat's electricity; homes are more seasonal than a city that also runs offices, industry and desalination |
| A metered chiller plant, 81 months | 0.713 kWh of electricity per ton-hour of cooling (0.628 to 0.846), a COP of 4.93; monthly cooling follows degree days with R² 0.947 | split units are taken at a seasonal COP of 2.1 to 3.5; a central plant is that much more efficient, which is the engineering case for district cooling |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/city-load-dark.svg">
  <img src="img/city-load-light.svg" alt="Dubai's power generation by month against cooling degree days." width="100%">
</picture>

No official source publishes the electricity use of a typical flat by month, so the level for a given home stays an
estimate, which is why every figure has a range.

## District cooling (chiller charges)

In many towers the chilled water comes from a district plant and is billed by a cooling company, not DEWA. The bill
has three parts ([tariff page](https://www.empower.ae/customer-care/charges-explanation/) of the provider that
publishes its rates, Empower, read on 24 December 2026; VAT of 5% goes on top of each):

| Part | Rate | Regulator's cap ([RD10](SOURCES.md), February 2026) |
|---|---|---|
| Consumption | AED 0.568 per ton-hour, plus the fuel surcharge passed on | AED 0.643 per ton-hour with the surcharge, the surcharge itself AED 0.075 |
| Capacity ("demand") | AED 750 a year for each contracted ton, used or not | set by the contract; a home's tons are its share of the building's |
| Meter | AED 50 for three months or AED 30 a month, by location | AED 30 a month |

For the one-bedroom flat of 70 m², 3,807 ton-hours a year, the contracted tons decide the bill:

| Contracted tons | 1.5 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| AED a year, with VAT | 4,074 | 4,467 | 5,255 | 6,042 | 6,830 |

- **Look for the tons in your cooling agreement.** The model's own estimate of what this flat needs at the hottest hour
  is 1.14 tons. Contracts are larger: UAE bill calculators give 3 to 5 tons for one bedroom, while one of them also
  quotes 400 to 500 square feet per ton, which would be 1.5 to 1.9. The typical case here takes 3 tons, the low case
  the model's own peak for a careful home, 0.85, and the high case 5: **AED 5,255 a year (AED 2,682 to 7,928)**, against
  AED 1,456 for the flat's own units on the DEWA meter.
- A ton-hour of cooling costs AED 0.306 to 0.51 in electricity from a split unit, depending on its efficiency, and AED 0.646 to
  0.675 from the district network. The district price also pays for the plant, its upkeep and its replacement, which
  the owner of split units pays separately and this model does not count.
- The capacity charge is due in January as in August. In many buildings the owner or the service charge carries it and
  the tenant pays consumption and the meter: AED 2,892 a year for this flat. The calculator has a switch for that.
- A building with its own chillers that bills by consumption only may charge up to AED 0.80 per ton-hour, with no
  capacity charge.

## How it works

1. **Weather.** Hourly temperature and humidity for four points of the city from ERA5, through the cache of
   [dubai-climate](https://github.com/taza-ae/dubai-climate). [`scripts/degree_hours.py`](scripts/degree_hours.py)
   turns them into cooling degree hours for every base temperature, hours above the base, and moisture hours, by
   month and period. Sun on walls and windows by orientation comes from NASA POWER.
2. **The home.** Heat enters through walls, roof and glass, with the outside air, as sunshine through windows, and
   from people and appliances. The temperature is corrected to the airport station, 0.87 °C warmer than ERA5 on the
   coast. The model finds the outdoor temperature at which the home starts to need cooling
   and sums the heat above it, plus the moisture of outside air and of people
   that the unit has to condense.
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
estimate(home="flat_1br", system="district", contracted_tons=2.5)["year"]["cooling_cost_aed"]
```

The same model runs in the browser ([`docs/model.js`](docs/model.js)); 145 shared cases keep the two equal.

## Limits

- **It is probably low for the average home**, by the comparison above.
- **A steady-state model.** No setback while the home is empty, one thermostat setting all year. The same homes computed
  hour by hour give 1% to 2% more cooling, so the monthly arithmetic is not what limits it.
- **ERA5 is a grid, not a street.** The coastal point is corrected to the airport station; the other three have no long
  station record behind them and may read low. Towers, courtyards and sea breeze are not resolved.
- **Flats are modelled on a middle floor** with neighbours at the same temperature. A top-floor or corner flat
  sits nearer the high case.
- **Not counted:** buying, servicing and replacing units, fan coil electricity under district cooling, cooling of
  corridors and lobbies paid through service charges.
- **Tariff:** DEWA's residential slab table. The rates DEWA applies to UAE nationals' homes are not modelled.

## Files

| File | What it is |
|---|---|
| [`data/model_annual.csv`](data/model_annual.csv), [`data/model_monthly.csv`](data/model_monthly.csv) | the model's results for every home, envelope, thermostat setting and case |
| [`data/degree_hours.csv`](data/degree_hours.csv), [`data/moisture_hours.csv`](data/moisture_hours.csv), [`data/solar_by_month.csv`](data/solar_by_month.csv) | the weather the model runs on, by month |
| [`data/assumptions.json`](data/assumptions.json), [`data/tariffs.json`](data/tariffs.json) | every assumption and every price |
| [`data/official/`](data/official) | the official series it is compared with |
| [`data/hourly_check.csv`](data/hourly_check.csv) | the same homes computed hour by hour, beside the model's monthly sum |
| [`python/`](python), [`docs/`](docs) | the model in Python, and the calculator with the same model in JavaScript |
| [METHOD.md](METHOD.md), [DATA.md](DATA.md), [SOURCES.md](SOURCES.md) | formulas, columns, sources and their licences |

```bash
python3 scripts/build.py && python3 scripts/make_vectors.py && python3 scripts/figures.py
python3 tests/test_model.py && node tests/test_model.mjs
```

`scripts/degree_hours.py`, `scripts/solar.py`, `scripts/official.py` and `scripts/hourly_check.py` rebuild the inputs from the hourly cache of
dubai-climate, NASA POWER and the portal's files; their outputs are committed, so the model builds without them.

## Questions

**How much does air conditioning cost a month in Dubai?** For a one-bedroom flat at 24 °C the model gives about
AED 202 of cooling in August (AED 119 to 372) and AED 29 in January.

**Why is my summer DEWA bill more than double my winter bill?** Cooling is more than half of a flat's yearly
electricity and half of it falls in four months; and DEWA's slabs make each extra kWh dearer once a home passes
2,000 kWh in a month.

**Does 1 °C on the thermostat matter?** About 8% of the cooling per degree around 24 °C in this model; DEWA says up to 5%.

**Is district cooling more expensive?** For this model's flat, yes for the resident's bill: the capacity charge is paid
all year on more tons than the flat uses. See the section above for what that bill pays for and who carries it.

**Is my home's bill higher than this?** Likely, if it is older, larger, on the top floor, or cooled day and night.

**Does this include water, housing fee and sewerage?** No. Those are in
[dubai-home-running-costs](https://github.com/taza-ae/dubai-home-running-costs).

## How to credit

> Source: Taza (https://taza.ae), dubai-cooling-costs

In a paper, please cite the DOI: https://doi.org/10.5281/zenodo.25604595

```bibtex
@misc{taza_dubai_cooling_costs,
  author       = {{Taza}},
  title        = {Dubai cooling costs: what the heat does to a home's electricity bill, by month},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-cooling-costs}},
  doi          = {10.5281/zenodo.25604595},
  note         = {Source: Taza (https://taza.ae), dubai-cooling-costs}
}
```

Model results, tables, charts and text: CC BY 4.0. Code: MIT. The official series keep the licence of Dubai's open
data portal. See [LICENSE.md](LICENSE.md), [SOURCES.md](SOURCES.md) and [CITATION.cff](CITATION.cff).

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-cooling-costs&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=github&utm_medium=referral&utm_campaign=dubai-cooling-costs&utm_content=about)**

## More open data from Taza

- [Dubai climate at home](https://github.com/taza-ae/dubai-climate): balcony evenings, hot nights and humidity by
  month since 1940
- [UAE utility tariffs](https://github.com/taza-ae/uae-utility-tariffs): electricity and water rates of the seven
  emirates side by side, with a bill function for Python and JavaScript
- [Dubai home running costs](https://github.com/taza-ae/dubai-home-running-costs): DEWA tariffs, the housing and
  sewerage fees, Salik and parking as data, with Python and JavaScript libraries
- [Dubai sunlight](https://github.com/taza-ae/dubai-sunlight): hours and strength of sun on each side of a home,
  month by month
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=github&utm_medium=referral&utm_campaign=dubai-cooling-costs&utm_content=readme), also on [GitHub](https://github.com/taza-ae)
