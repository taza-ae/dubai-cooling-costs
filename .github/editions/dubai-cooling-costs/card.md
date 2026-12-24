<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-cooling-costs"><img src="img/cover.png" alt="Dubai cooling costs: what the heat does to a home's electricity bill, month by month. By Taza." width="100%"></a></p>
<!--/hf-->

# Dubai cooling costs

What Dubai's heat does to a home's electricity bill, **month by month, as an open model**: cooling demand from
hourly temperature and humidity history, a heat balance of the home, and the DEWA slab tariff with fuel surcharge
and VAT. Five home types, three ways of building, thermostat from 20 to 27 °C, a low and a high case.

**A one-bedroom flat kept at 24 °C spends about AED 1,343 a year on cooling
(AED 775 to 2,625); its electricity bill is about
AED 279 in August and AED 105 in January.** Model results, not
metered bills.

**[Map of Dubai homes](https://taza.ae/)** ·
[GitHub]({{GITHUB_URL}}) (the model in Python and JavaScript, the calculator, the method) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-cooling-costs)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-cooling-costs)<!--/kaggle-->

*A model with stated assumptions, not advice and not a forecast of your bill.*

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}). {{ROWS:data/model_annual.csv}} yearly results and
{{ROWS:data/model_monthly.csv}} monthly ones. `case` is `low` (careful home), `central` (typical) or `high` (leaky, hot
home); every assumption is in `assumptions.json` and the formulas in `METHOD.md`.

## How to credit

> Source: Taza (https://taza.ae), dubai-cooling-costs

Results and text CC BY 4.0. Contains modified Copernicus Climate Change Service information; official series from
Dubai's open data portal keep its licence. `SOURCES.md` lists every source.
