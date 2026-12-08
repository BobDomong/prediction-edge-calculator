# Prediction Edge Calculator

A small, dependency-free Python tool for comparing a model probability with a
prediction-market price. It reports the market's implied probability, the
model's edge, expected value per unit staked, and a capped Kelly fraction.

Built for research and model evaluation: checking whether a forecast actually
disagrees with the market, and by how much, before any decision is made.

## Usage

Requires Python 3.9+. No dependencies.

Prediction-market price (a share that pays 1):

```bash
python3 edge_calculator.py --model-probability 0.58 --market-price 0.52
```

Decimal odds:

```bash
python3 edge_calculator.py --model-probability 0.58 --decimal-odds 1.92
```

JSON output, for use in scripts and backtests:

```bash
python3 edge_calculator.py --model-probability 0.58 --market-price 0.52 --json
```

Example output:

```text
Model probability : 58.00%
Market price      : 0.5200 (implied 52.00%)
Edge              : +6.00%
EV per unit       : +0.0600
Full Kelly        : 12.50%
Capped Kelly      : 3.12% (x0.25, cap 5%)
```

## How it works

- **Implied probability** is the market price itself for a binary contract
  that pays 1, or `1 / decimal_odds` for decimal odds.
- **Edge** is `model_probability - market_price`.
- **Expected value per unit** equals the edge for a contract bought at the
  market price.
- **Full Kelly** is `(q - p) / (1 - p)`, floored at zero. The reported
  capped value applies a fractional-Kelly multiplier (default 0.25) and a
  hard cap (default 5% of bankroll), both configurable.

## Tests

```bash
python3 -m unittest -v
```

## Roadmap

- Batch mode: score a CSV of model probabilities against market prices
- Calibration reporting (Brier score, log loss) for backtests
- Fee-aware edge calculation for prediction markets

## Disclaimer

This is a calculation aid for research and education. It is not financial or
betting advice, and a positive calculated edge does not guarantee a profit:
the model probability may simply be wrong.

## License

MIT
