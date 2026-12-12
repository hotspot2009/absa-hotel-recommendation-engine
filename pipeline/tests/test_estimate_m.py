"""A2: estimate-m on hand-made sums, no database."""
from decimal import Decimal
from fractions import Fraction

from pipeline.stages.estimate_m import DEFAULT_M, HotelStats, aspect_m, median_m


def hotel(scores):
    """A hotel's stats from its mention scores."""
    xs = [Decimal(str(s)) for s in scores]
    return HotelStats(sum(xs, Decimal(0)), sum((x * x for x in xs), Decimal(0)), len(xs))


def test_known_noise_and_signal():
    # A: 1, 3 (average 2); B: -1, 1 (average 0); C: 5, 5 (average 5).
    # noise = (2 + 2 + 0) / 3 degrees of freedom = 4/3
    # signal = population variance of (2, 0, 5) - mean(noise / 2) = 38/9 - 2/3 = 32/9
    # m = (4/3) / (32/9) = 3/8
    # Decimal divides thirds to 50 digits, so compare to well within that.
    assert abs(aspect_m([hotel([1, 3]), hotel([-1, 1]), hotel([5, 5])]) - Decimal("0.375")) < Decimal("1e-40")


def test_no_degrees_of_freedom_gives_no_estimate():
    assert aspect_m([hotel([0.5]), hotel([-0.2]), hotel([0.9])]) is None
    assert aspect_m([]) is None


def test_hotels_that_look_identical_give_no_estimate():
    # Same average, noisy reviews: the spread between hotels is all noise, so signal <= 0.
    assert aspect_m([hotel([0, 2]), hotel([2, 0])]) is None


def test_identical_reviews_give_no_estimate():
    assert aspect_m([hotel([0.4, 0.4]), hotel([0.9, 0.9])]) is None


def test_no_qualifying_aspect_gives_the_default():
    small = {"room": [hotel([1, 3]), hotel([-1, 1]), hotel([5, 5])]}  # 6 mentions, under 200
    assert median_m(small) == (DEFAULT_M, 0)
    assert median_m({}) == (Decimal("10.00"), 0)


def aspect(spread):
    """Three hotels, 70 mentions each (210 in all, so the aspect qualifies). spread scales how far apart they are."""
    return [hotel([1, 3] * 35), hotel([-1, 1] * 35), hotel([spread] * 70)]


def expected_m(spread):
    noise = Fraction(140, 207)  # (70 + 70 + 0) / (69 * 3)
    averages = [Fraction(2), Fraction(0), Fraction(spread)]
    mean = sum(averages) / 3
    signal = sum((a - mean) ** 2 for a in averages) / 3 - noise / 70
    return noise / signal


def test_median_of_odd_count_and_rounding():
    by_aspect = {"a": aspect(5), "b": aspect(9), "c": aspect(3)}
    for name, spread in (("a", 5), ("b", 9), ("c", 3)):
        assert abs(Fraction(aspect_m(by_aspect[name])) - expected_m(spread)) < Fraction(1, 10**30)
    ms = sorted((expected_m(5), expected_m(9), expected_m(3)))
    m, used = median_m(by_aspect)
    assert used == 3
    assert m == Decimal(float(ms[1])).quantize(Decimal("0.01"))


def test_median_of_even_count_takes_the_lower_middle():
    by_aspect = {"a": aspect(5), "b": aspect(9), "c": aspect(3), "d": aspect(7)}
    ms = sorted(expected_m(s) for s in (5, 9, 3, 7))
    m, used = median_m(by_aspect)
    assert used == 4
    assert m == Decimal(float(ms[1])).quantize(Decimal("0.01"))


def test_thin_aspects_and_failed_estimates_are_left_out():
    by_aspect = {"a": aspect(5), "thin": [hotel([1, 3]), hotel([-1, 1]), hotel([5, 5])],
                 "flat": [hotel([0, 2] * 50), hotel([2, 0] * 50), hotel([1, 1] * 50)]}
    m, used = median_m(by_aspect)
    assert used == 1
    assert m == Decimal(float(expected_m(5))).quantize(Decimal("0.01"))
