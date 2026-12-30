"""Every autotest scenario plays a customer of its own (its own phone)."""

from app.schemas.typings.localization.constrained_strings import (
    CountryCode,
    E164PhoneNumber,
)
from app.utilities.assembly.fact_formatting import (
    find_example_mobile_number,
    scenario_customer_number,
)


def test_scenarios_get_different_numbers_of_the_example_plan() -> None:
    example = find_example_mobile_number(CountryCode("US"))

    first = scenario_customer_number(example, "run_1:booking__en")
    second = scenario_customer_number(example, "run_1:booking_out_of_hours__en")

    assert example == "+12015550123"
    # The 555-01xx block: fictional numbers, nobody's real phone.
    assert first is not None and str(first).startswith("+120155501")
    assert second is not None and str(second).startswith("+120155501")
    assert first != second


def test_the_same_scenario_of_the_same_run_keeps_its_number() -> None:
    example = find_example_mobile_number(CountryCode("GE"))

    assert scenario_customer_number(example, "run_1:a") == scenario_customer_number(
        example, "run_1:a"
    )


def test_no_example_means_no_number() -> None:
    assert scenario_customer_number(None, "run_1:a") is None


def test_an_invalid_variant_keeps_the_example() -> None:
    example = E164PhoneNumber("+12015550123")

    assert scenario_customer_number(example, "x") in {
        example,
        *(E164PhoneNumber(f"+120155501{n:02d}") for n in range(100)),
    }
