[Português](README.md)

# Wasted energy: wind and solar curtailment in Brazil

Brazil orders wind and solar plants to stop even when there is wind and sun.
This project uses official data from the grid operator (ONS): 11.4 million
rows, 276 plants and clusters, January 2024 to December 2026. It answers how
much is lost, why, what it is worth, and **how much one could pay for a battery
that uses that energy**.

## Findings

- **21.6% of potential wind and solar output was curtailed in 2026** (38.3 TWh,
  through December 20). The 2025 figures, 20.7% and 4.25 average GW, match the ones
  published by S&P Global citing ONS.
- **The cause changed.** From April to November 2024, 40% of solar curtailment
  was due to energy surplus. In the same months of 2026 it was 91%, which new
  transmission lines alone do not fix.
- **The jump was risk, not growth.** Of the 12.2 TWh increase in wind
  curtailment from 2024 to 2025, 9.7 TWh came from a higher curtailment rate.
- **69% of the energy curtailed in 2026 was lost while marginal cost was below
  R$ 1/MWh.** At 6 pm the average in the Northeast is R$ 318.
- **Break-even for a battery: R$ 269 per kWh installed**, using the 2024 to 2026
  average (R$ 185 thousand per MW per year, 4-hour battery in the Northeast, simple
  fixed rule, 10% interest, 15 years, and yearly operation at 4% of
  the investment, the NREL 2025 figure, which covers lost capacity). It would be R$ 435 if
  every year were like 2026, and R$ 51 if every year were like 2024.

## How it works

DuckDB reads 72 source files and builds the database in about 5 seconds. Four
checks stop the load if the data is wrong. Ten SQL queries and a battery
simulation (fixed rule versus linear programming) write
[RESPOSTAS.md](RESPOSTAS.md). There are 43 tests, including hand-written files,
planted errors and queries recomputed in pandas.

```bash
pip install -r requirements.txt
python extrair/ons.py     # downloads 175 MB
python responder.py
pytest -q
```

Without downloading anything, `python responder.py --amostra` runs on the
sample in the repository, which is what CI does.

Design decisions, conclusions and interview questions are in [docs/](docs)
(in Portuguese).
