#!/usr/bin/env python3
"""Prediction-market edge calculator.

A small, dependency-free tool for comparing a model probability with a
market price. It reports the implied probability, edge, expected value
per unit staked, and a capped Kelly fraction for research purposes.

This is a calculation aid, not financial or betting advice.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class EdgeResult:
    model_probability: float
    market_price: float
    implied_probability: float
    edge: float
    expected_value_per_unit: float
    kelly_fraction: float
    capped_kelly_fraction: float


def _validate_probability(name: str, value: float) -> None:
    if not 0.0 < value < 1.0:
        raise ValueError(f"{name} must be between 0 and 1 (exclusive), got {value}")


def calculate_edge(
    model_probability: float,
    market_price: float,
    kelly_cap: float = 0.05,
    kelly_multiplier: float = 0.25,
) -> EdgeResult:
    """Compare a model probability with a prediction-market price.

    Args:
        model_probability: Estimated probability of the outcome, in (0, 1).
        market_price: Price of a share that pays 1 if the outcome happens,
            in (0, 1). For decimal odds ``d``, use ``1 / d``.
        kelly_cap: Maximum Kelly fraction to report, in [0, 1].
        kelly_multiplier: Fraction of full Kelly to apply, in [0, 1].
    """
    _validate_probability("model_probability", model_probability)
    _validate_probability("market_price", market_price)
    if not 0.0 <= kelly_cap <= 1.0:
        raise ValueError("kelly_cap must be between 0 and 1")
    if not 0.0 <= kelly_multiplier <= 1.0:
        raise ValueError("kelly_multiplier must be between 0 and 1")

    edge = model_probability - market_price
    # Buying at `market_price` pays 1 with probability `model_probability`.
    expected_value = model_probability - market_price
    # Full Kelly for a binary contract bought at price p with true prob q:
    # f* = (q - p) / (1 - p). Negative values mean no bet.
    kelly = max(0.0, edge / (1.0 - market_price))
    capped = min(kelly * kelly_multiplier, kelly_cap)

    return EdgeResult(
        model_probability=model_probability,
        market_price=market_price,
        implied_probability=market_price,
        edge=edge,
        expected_value_per_unit=expected_value,
        kelly_fraction=kelly,
        capped_kelly_fraction=capped,
    )


def price_from_decimal_odds(decimal_odds: float) -> float:
    """Convert decimal odds (e.g. 2.50) to an implied probability price."""
    if decimal_odds <= 1.0:
        raise ValueError("decimal_odds must be greater than 1")
    return 1.0 / decimal_odds


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-probability", type=float, required=True,
                        help="Model probability in (0, 1), e.g. 0.58")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--market-price", type=float,
                       help="Prediction-market price in (0, 1), e.g. 0.52")
    group.add_argument("--decimal-odds", type=float,
                       help="Decimal odds, e.g. 1.92")
    parser.add_argument("--kelly-cap", type=float, default=0.05)
    parser.add_argument("--kelly-multiplier", type=float, default=0.25)
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    args = parser.parse_args()

    price = (args.market_price if args.market_price is not None
             else price_from_decimal_odds(args.decimal_odds))
    result = calculate_edge(args.model_probability, price,
                            args.kelly_cap, args.kelly_multiplier)

    if args.json:
        print(json.dumps(asdict(result), indent=2))
        return

    print(f"Model probability : {result.model_probability:.2%}")
    print(f"Market price      : {result.market_price:.4f} "
          f"(implied {result.implied_probability:.2%})")
    print(f"Edge              : {result.edge:+.2%}")
    print(f"EV per unit       : {result.expected_value_per_unit:+.4f}")
    print(f"Full Kelly        : {result.kelly_fraction:.2%}")
    print(f"Capped Kelly      : {result.capped_kelly_fraction:.2%} "
          f"(x{args.kelly_multiplier:g}, cap {args.kelly_cap:.0%})")


if __name__ == "__main__":
    main()
