from decimal import Decimal, ROUND_HALF_UP


def to_decimal(value):
    """Convert a numerical value to Decimal."""

    return Decimal(str(value))


def percentage_point_difference(value, benchmark):
    """Calculate the difference between two percentage rates."""

    difference = (
        to_decimal(value) - to_decimal(benchmark)
    )

    return difference.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def relative_percentage_difference(value, benchmark):
    """Calculate the relative percentage difference."""

    value = to_decimal(value)
    benchmark = to_decimal(benchmark)

    if benchmark == 0:
        return None

    difference = (
        (value - benchmark) / benchmark
    ) * Decimal("100")

    return difference.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def compare_percentage_metrics(value, benchmark):
    """Compare a percentage metric against a benchmark."""

    value = to_decimal(value)
    benchmark = to_decimal(benchmark)

    return {
        "metric_value_pct": value,
        "benchmark_value_pct": benchmark,
        "difference_percentage_points":
            percentage_point_difference(
                value,
                benchmark
            ),
        "relative_difference_pct":
            relative_percentage_difference(
                value,
                benchmark
            ),
        "comparison": (
            "above benchmark"
            if value > benchmark
            else "below benchmark"
            if value < benchmark
            else "equal to benchmark"
        )
    }


if __name__ == "__main__":

    result = compare_percentage_metrics(
        "17.13",
        "13.18"
    )

    print("OpsPilot Analytical Calculation Test")
    print("-" * 40)

    for key, value in result.items():
        print(f"{key}: {value}")

    assert (
        result["difference_percentage_points"]
        == Decimal("3.95")
    )

    assert (
        result["relative_difference_pct"]
        == Decimal("29.97")
    )

    print("\nCALCULATION TEST: PASSED")