# Sources

## Weather

| Source | What is used | Licence and terms |
|---|---|---|
| ERA5 hourly reanalysis, Copernicus Climate Change Service (C3S) / ECMWF, read through Open-Meteo's archive and the cache of [dubai-climate](https://github.com/taza-ae/dubai-climate) | hourly air temperature and dew point, three points of Dubai, 1980 to 2025 | Copernicus licence, free reuse with attribution: "Contains modified Copernicus Climate Change Service information". Open-Meteo data CC BY 4.0. Only monthly statistics derived from it are in this repository |
| [NASA POWER](https://power.larc.nasa.gov/), hourly solar irradiance, 25.25°N 55.25°E, 2015 to 2024 | sun on walls and roof by month | NASA data, free and open, credit asked: "These data were obtained from the NASA Langley Research Center POWER Project funded through the NASA Earth Science Directorate Applied Science Program" |

## Prices

| Id | Source | What is used | Terms |
|---|---|---|---|
| `dubai-home-running-costs` | [taza-ae/dubai-home-running-costs](https://github.com/taza-ae/dubai-home-running-costs), rules `dewa.electricity_slabs`, `dewa.electricity_fuel_surcharge`, `dewa.vat`, read from [DEWA's slab tariff page](https://www.dewa.gov.ae/en/consumer/billing/slab-tariff) on 13 December 2026 | electricity slabs of 23, 28, 32 and 38 fils, fuel surcharge of 6 fils, VAT 5% | CC BY 4.0; DEWA's page is cited, not copied |
| `empower_prospectus` | Emirates Central Cooling Systems Corporation (Empower), [IPO prospectus](https://ipo.emiratesnbd.com/-/media/ipo/files/empower/empower-prospectous-en.pdf), 24 October 2022, pages 59 and 60, "Tariff Structure" | consumption charge AED 0.568 per ton-hour, capacity charge AED 750 per ton a year, fuel surcharge range, connection fee; 1.6 to 1.8 kW per ton for conventional cooling | all rights reserved; a few figures cited with page numbers |
| `emicool_faq` | Emirates District Cooling (Emicool), [questions and answers](https://www.emicool.com/en/faq), read 23 December 2026 | the structure of a bill; no rates are published | all rights reserved; described, not copied |
| `ecr6_2021` | [Executive Council Resolution No. (6) of 2021](https://dlp.dubai.gov.ae/Legislation%20Reference/2021/Executive%20Council%20Resolution%20No.%20(6)%20of%202021%20Regulating%20the%20Provision%20of%20District.html) Regulating the Provision of District Cooling Services in the Emirate of Dubai, articles 11 and 12 | what a district cooling bill is based on | legislation, cited |

## Building assumptions

| Id | Source | What is used | Terms |
|---|---|---|---|
| `najini2020` | H. Najini, M. Nour, S. Al-Zuhair, F. Ghaith, "Techno-Economic Analysis of Green Building Codes in United Arab Emirates Based on a Case Study Office Building", *Sustainability* 2020, 12, 8773, [doi:10.3390/su12218773](https://doi.org/10.3390/su12218773), Table 1 | U-values of walls, roof and glazing and the shading coefficient under Dubai's Al Sa'fat rules and for the reference building; infiltration rate | CC BY 4.0 (open access) |
| assumption | stated in [`data/assumptions.json`](data/assumptions.json) with the reasoning | home sizes, efficiency of units, shading, presence, the three cases | ours |

## Official figures the model is compared with

All from Dubai's open data portal, [data.dubai](https://data.dubai/), under the Dubai Open Data Licence, which
allows reuse with attribution. The tidy tables in `data/official/` are derived from them and keep that licence.

| Publisher | Dataset | Used for |
|---|---|---|
| Dubai Electricity and Water Authority | Annual Statistics for the Power and Water Sectors | residential customers and consumption by year |
| Dubai Data and Statistics Establishment | Total Energy Required and Consumed by Type of Consumption | cross-check of residential consumption |
| Dubai Electricity and Water Authority | Gross Power Generation in Megawatt-Hours | generation by month |
| Dubai Airport Freezone | Chiller Plant Optimization | electricity per ton-hour of a metered chiller plant |

DEWA's estimate of the saving per degree of thermostat (up to 5%) is quoted from [Gulf News, 28 November 2026](https://gulfnews.com/uae/how-much-electricity-could-you-save-by-raising-your-ac-thermostat-by-1c-1.500763993);
all rights reserved, one figure cited.

None of these publishers has reviewed or endorsed this work.
