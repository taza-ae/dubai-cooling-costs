# Sources

## Weather

| Source | What is used | Licence and terms |
|---|---|---|
| ERA5 hourly reanalysis, Copernicus Climate Change Service (C3S) / ECMWF, read through Open-Meteo's archive and the cache of [dubai-climate](https://github.com/taza-ae/dubai-climate) | hourly air temperature and dew point, four points of Dubai, 1980 to 2025 | Copernicus licence, free reuse with attribution: "Contains modified Copernicus Climate Change Service information". Open-Meteo data CC BY 4.0. Only monthly statistics derived from it are in this repository |
| [NASA POWER](https://power.larc.nasa.gov/), hourly solar irradiance, 25.25°N 55.25°E, 2015 to 2024 | sun on walls and roof by month | NASA data, free and open, credit asked: "These data were obtained from the NASA Langley Research Center POWER Project funded through the NASA Earth Science Directorate Applied Science Program" |

## Prices

| Id | Source | What is used | Terms |
|---|---|---|---|
| `dubai-home-running-costs` | [taza-ae/dubai-home-running-costs](https://github.com/taza-ae/dubai-home-running-costs), rules `dewa.electricity_slabs`, `dewa.electricity_fuel_surcharge`, `dewa.vat`, read from [DEWA's slab tariff page](https://www.dewa.gov.ae/en/consumer/billing/slab-tariff), the figures seen there again on 24 December 2026 | electricity slabs of 23, 28, 32 and 38 fils, fuel surcharge of 6 fils, VAT 5% | CC BY 4.0; DEWA's page is cited, not copied |
| `empower_charges` | Empower, [explanation of charges](https://www.empower.ae/customer-care/charges-explanation/), read 24 December 2026 | consumption AED 0.568 per ton-hour, demand AED 750 per ton a year, meter upkeep AED 50 per three months or AED 30 a month, fuel surcharge passed on, VAT 5% | all rights reserved; a few figures cited |
| `rsb_rd10` | Regulatory and Supervisory Bureau for Electricity and Water, Dubai, [RD10 Tariffs, version 1.4](https://rsbdubai.gov.ae/media/baufmpnp/rd10-tariffs-v14.pdf), 6 February 2026 | caps: AED 0.643 per ton-hour with the surcharge, surcharge AED 0.075, billing services AED 30 a month; single-building systems AED 0.80 without a capacity charge | regulator's document, cited |
| `market_capacity` | UAE bill calculators: [utilitybilluae.com, district cooling calculator](https://utilitybilluae.com/district-cooling-calculator/) and its [load factors](https://utilitybilluae.com/cooling/); [rentincreaseuae.com, chiller calculator](https://rentincreaseuae.com/chiller-cost-calculator-dubai), read 24 December 2026 | contracted tons common for a studio, one, two and three bedrooms; square feet per ton | secondary sources that disagree with each other; ranges cited |
| `empower_prospectus` | Empower, [IPO prospectus](https://ipo.emiratesnbd.com/-/media/ipo/files/empower/empower-prospectous-en.pdf), 24 October 2022, page 59 | the range of the fuel surcharge from 2011 to 2022, AED 0.047 to 0.083 per ton-hour; 1.6 to 1.8 kW per ton for conventional cooling. Its tariff is no longer used: the charges page above is | all rights reserved; a few figures cited with page numbers |
| `emicool_faq` | Emirates District Cooling (Emicool), [questions and answers](https://www.emicool.com/en/faq), read 23 December 2026 | the structure of a bill; no rates are published | all rights reserved; described, not copied |
| `ecr6_2021` | [Executive Council Resolution No. (6) of 2021](https://dlp.dubai.gov.ae/Legislation%20Reference/2021/Executive%20Council%20Resolution%20No.%20(6)%20of%202021%20Regulating%20the%20Provision%20of%20District.html) Regulating the Provision of District Cooling Services in the Emirate of Dubai, articles 11 and 12 | what a district cooling bill is based on | legislation, cited |

## Building assumptions

| Id | Source | What is used | Terms |
|---|---|---|---|
| `najini2020` | H. Najini, M. Nour, S. Al-Zuhair, F. Ghaith, "Techno-Economic Analysis of Green Building Codes in United Arab Emirates Based on a Case Study Office Building", *Sustainability* 2020, 12, 8773, [doi:10.3390/su12218773](https://doi.org/10.3390/su12218773), Table 1 | U-values of walls, roof and glazing and the shading coefficient under Dubai's Al Sa'fat rules and for the reference building; infiltration rate | CC BY 4.0 (open access) |
| `ashrae_people` | ASHRAE Handbook, Fundamentals, chapter "Nonresidential Cooling and Heating Load Calculations", Table 1, "Representative Rates at Which Heat and Moisture Are Given Off by Human Beings" | a seated adult in an apartment: 70 W of heat and 45 W of moisture | copyright ASHRAE; two figures cited |
| `saudi_meps` | "Transitioning to high efficiency air conditioning in Saudi Arabia: A benefit cost analysis for residential buildings", *Journal of Building Engineering* (2020), Table 5, minimum energy performance standards for split units: [PMC7185004](https://pmc.ncbi.nlm.nih.gov/articles/PMC7185004/) | since 2018 at least EER 11.8 at 35 °C and 8.30 at 46 °C for units up to 65,000 Btu/h | open access article, cited |
| `uae_s_5010` | UAE.S 5010-1 energy label for air conditioners, as set out in Intertek's guide to the UAE scheme | star bands of split units at 46 °C, EER 6.80 to 9.01 | cited |

## Consumption the model is compared with

| Source | What is used | Terms |
|---|---|---|
| Dubai Statistics Centre, Housing and Building Statistics of the Emirate of Dubai, 2019, through the [KAPSARC data portal](https://datasource.kapsarc.org/explore/dataset/housing-and-building-statistics-of-emirate-of-dubai/) | 542,604 apartments, 120,545 villas, 5,979 Arabic houses of 686,480 housing units | public domain, as the portal states |
| A. Giusti, M. Almoosawi, "Impact of building characteristics and occupants' behaviour on the electricity consumption of households in Abu Dhabi (UAE)", *Energy and Buildings* 151 (2017), [S0378778817307454](https://www.sciencedirect.com/science/article/abs/pii/S0378778817307454) | 15 Emirati family villas in Abu Dhabi: 349 kWh per m² a year, cooling on day and night in most rooms of 12 of them | abstract cited |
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
