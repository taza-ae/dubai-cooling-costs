# Changelog

## 1.1.1

No change to the data, the tables or the code: the release that is archived on Zenodo, so that this work can be cited
by DOI.

## 1.1.0

- **Beside DEWA's average the model is low, and the README now says so first.** Release 1.0.0 set its range of homes
  beside the average of 19,188 kWh and called it agreement. Weighted with the city's flats and houses the typical case is
  35% below. The gap, its known causes and their direction are in the README; no assumption was raised to close it.
- **District cooling is priced from the tariff in force**, read on the provider's page on 24 December 2026, with the
  meter charge and the regulator's caps. Release 1.0.0 used the 2022 prospectus, left the meter out, and its high case had a
  surcharge of AED 0.083, above the cap of 0.075.
- **Contracted tons are a range.** The one-bedroom flat was priced on 1.13 tons, the model's own peak load; agreements are
  written for more. The typical case now takes 3 tons, with a table from 1.5 to 5. The yearly figure for that flat goes
  from AED 3,222 to 5,255.
- **Three corrections to the heat balance, each with a source:** the moisture people give off (45 W each, with 70 W of heat
  instead of 75); the coastal temperature corrected to the airport station (+0.87 °C); the hot case adds 0.5 °C on
  top of that instead of 1. The reference flat goes from 4,410 to 4,782 kWh of cooling a year.
- The efficiency of 2.8 stays, now with the rated values that bracket it.
- New `scripts/hourly_check.py` and `data/hourly_check.csv`: the same homes hour by hour. Averages over the day cost 1% to 2%.
- `data/model_annual.csv` and `model_monthly.csv` have every whole degree from 20 to 27 °C, as DATA.md said; 21, 23, 25
  and 27 were missing.
- Calculator: the axis of the Arabic chart no longer loses its digits, Arabic has its own address (`/ar/`) and title,
  links show a picture when shared, and the district cooling case shows the three parts of the bill.
- Documentation follows the data: four points of the city, whole-degree base temperatures from 8 to 34 °C, and
  moisture hours summed over the whole month.
- The monthly check tells a changed tariff from a source that did not answer.

## 1.0.0

- Monthly cooling model for five home types, three envelopes, thermostat 20 to 27 °C, three cases, four points of
  the city and five climate periods; own units on the DEWA meter and the district-cooling case.
- The same model in Python and JavaScript with 145 shared test cases; calculator in English and Arabic.
- Comparison with three official series from Dubai's open data portal.
