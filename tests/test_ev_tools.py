
import pytest

from ev_buddy.tools import (
    _calculate_range_km,
    _calculate_charging_cost,
    _estimate_charging_time,
    _get_ev_troubleshooting_guidance,
    create_ev_tools,
)


# Range calculator

def test_range_calculation():
    assert _calculate_range_km(60, 15) == 400


def test_range_with_usable_battery():
    assert _calculate_range_km(75, 18, 80) == 333.33


@pytest.mark.parametrize(
    "capacity, consumption, percentage",
    [
        (0, 15, 100),
        (60, 0, 100),
        (60, 15, 0),
        (60, 15, 101),
        (-10, 15, 100),
    ],
)
def test_invalid_range_inputs(capacity, consumption, percentage):
    with pytest.raises(ValueError):
        _calculate_range_km(capacity, consumption, percentage)


# Charging cost calculator

def test_charging_cost_inr():
    energy_cost, total_cost = _calculate_charging_cost(
        40, 8, "INR", 0
    )
    assert energy_cost == 320
    assert total_cost == 320


def test_charging_cost_with_session_fee():
    energy_cost, total_cost = _calculate_charging_cost(
        40, 8, "USD", 5
    )
    assert energy_cost == 320
    assert total_cost == 325


def test_charging_cost_currency_normalization():
    _, total_cost = _calculate_charging_cost(10, 2, "usd")
    assert total_cost == 20


@pytest.mark.parametrize(
    "energy, tariff, currency, fee",
    [
        (0, 8, "INR", 0),
        (10, -1, "INR", 0),
        (10, 8, "INVALID", 0),
        (10, 8, "INR", -5),
    ],
)
def test_invalid_charging_cost_inputs(energy, tariff, currency, fee):
    with pytest.raises(ValueError):
        _calculate_charging_cost(energy, tariff, currency, fee)


# Charging time estimator

def test_charging_time():
    # 40 kWh / (10 kW * 90%) = 4.44 hours
    assert _estimate_charging_time(40, 10, 90) == 4.44


def test_charging_time_with_full_efficiency():
    assert _estimate_charging_time(40, 10, 100) == 4.0


@pytest.mark.parametrize(
    "energy, power, efficiency",
    [
        (0, 10, 90),
        (40, 0, 90),
        (40, 10, 0),
        (40, 10, 101),
        (-5, 10, 90),
    ],
)
def test_invalid_charging_time_inputs(energy, power, efficiency):
    with pytest.raises(ValueError):
        _estimate_charging_time(energy, power, efficiency)


# Troubleshooting

def test_troubleshooting_charging_problem():
    result = _get_ev_troubleshooting_guidance("EV is not charging")
    assert "CHARGING ISSUE" in result


def test_troubleshooting_reduced_range():
    result = _get_ev_troubleshooting_guidance("My EV has low range")
    assert "REDUCED DRIVING RANGE" in result


def test_troubleshooting_safety_issue():
    result = _get_ev_troubleshooting_guidance("Smoke coming from battery")
    assert "HIGH-PRIORITY SAFETY WARNING" in result


def test_troubleshooting_unknown_symptom():
    result = _get_ev_troubleshooting_guidance("Something feels unusual")
    assert "GENERAL EV TROUBLESHOOTING" in result


def test_troubleshooting_empty_input():
    with pytest.raises(ValueError):
        _get_ev_troubleshooting_guidance("  ")


# Tool registration

def test_all_tools_are_registered():
    class FakeRetriever:
        def invoke(self, question):
            return []

    tools = create_ev_tools(FakeRetriever())
    tool_names = {registered_tool.name for registered_tool in tools}

    assert tool_names == {
        "search_ev_knowledge",
        "calculate_ev_range",
        "calculate_charging_cost",
        "estimate_ev_charging_time",
        "troubleshoot_ev",
    }
