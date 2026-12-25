<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-cooling-costs"><img src="img/cover.png" alt="Dubai cooling costs: what the heat does to a home's electricity bill, month by month. By Taza." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai cooling costs

How much air conditioning (AC) adds to an electricity bill in Dubai, **month by month, as an open model**: cooling demand
from hourly temperature and humidity history, a heat balance of the home, and the DEWA slab tariff with fuel surcharge
and VAT. Five home types, three ways of building, thermostat from 20 to 27 °C, a low and a high case; district cooling
(chiller charges) at the tariff in force.

**A one-bedroom flat kept at 24 °C spends about AED 1,456 a year on cooling
(AED 853 to 2,729); its electricity bill is about AED 287 in August and AED 115 in January.** Model
results, not metered bills. Weighted with the city's flats and houses the typical case is 35% below DEWA's average residential account, so read it as a low estimate.

**[Map of Dubai homes](https://taza.ae/)** ·
[GitHub]({{GITHUB_URL}}) (the model in Python and JavaScript, the calculator, the method) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-cooling-costs)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-cooling-costs)<!--/kaggle-->

*A model with stated assumptions, not advice and not a forecast of your bill.*

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}). {{ROWS:data/model_annual.csv}} yearly results and
{{ROWS:data/model_monthly.csv}} monthly ones. `case` is `low` (careful home), `central` (typical) or `high` (leaky, hot
home); every assumption is in `assumptions.json` and the formulas in `METHOD.md`.

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

## How to credit

> Source: Taza (https://taza.ae), dubai-cooling-costs

Results and text CC BY 4.0. Contains modified Copernicus Climate Change Service information; official series from
Dubai's open data portal keep its licence. `SOURCES.md` lists every source.

To cite: Taza, "Dubai cooling costs: what the heat does to a home's electricity bill, by month",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_dubai_cooling_costs,
  author       = {{Taza}},
  title        = {Dubai cooling costs: what the heat does to a home's electricity bill, by month},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-cooling-costs}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), dubai-cooling-costs}
}
```
