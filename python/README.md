# dubai-cooling-costs

What air conditioning adds to a Dubai home's electricity bill, month by month: an open model with stated assumptions.

```python
from dubai_cooling_costs import estimate
estimate(home="flat_1br", thermostat_c=24)["year"]["cooling_cost_aed"]
```

Method, assumptions and sources: https://github.com/taza-ae/dubai-cooling-costs

Source: Taza (https://taza.ae), dubai-cooling-costs. Code MIT, results CC BY 4.0.
