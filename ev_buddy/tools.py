
"""Tools available to the EV Buddy agent."""

import math
import re

from langchain.tools import tool
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


# --------------------------------------------------
# SHARED VALIDATION
# --------------------------------------------------

def _validate_number(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a valid number.")

    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number.")


# --------------------------------------------------
# TOOL 1: EV KNOWLEDGE SEARCH (RAG)
# --------------------------------------------------

def create_search_tool(retriever):
    """Create a tool for searching EV knowledge."""

    @tool
    def search_ev_knowledge(question: str) -> str:
        """
        Search the EV knowledge base for EV technology,
        batteries, charging, maintenance, range and troubleshooting.
        """
        logger.info("EV knowledge search: %s", question)

        matching_chunks = retriever.invoke(question)

        logger.info("Found %d matching EV knowledge chunks", len(matching_chunks))

        if not matching_chunks:
            return "No relevant information found in the EV knowledge base."

        return "\n\n".join(chunk.page_content for chunk in matching_chunks)

    return search_ev_knowledge


# --------------------------------------------------
# TOOL 2: BATTERY RANGE CALCULATOR
# --------------------------------------------------

def _calculate_range_km(
    battery_capacity_kwh: float,
    consumption_kwh_per_100km: float,
    usable_battery_percentage: float = 100.0,
) -> float:

    values = {
        "Battery capacity": battery_capacity_kwh,
        "Energy consumption": consumption_kwh_per_100km,
        "Usable battery percentage": usable_battery_percentage,
    }

    for name, value in values.items():
        _validate_number(name, value)

    if battery_capacity_kwh <= 0:
        raise ValueError("Battery capacity must be greater than zero.")

    if consumption_kwh_per_100km <= 0:
        raise ValueError("Energy consumption must be greater than zero.")

    if not 0 < usable_battery_percentage <= 100:
        raise ValueError("Usable battery percentage must be greater than 0 and at most 100.")

    usable_capacity = battery_capacity_kwh * usable_battery_percentage / 100
    return round((usable_capacity / consumption_kwh_per_100km) * 100, 2)


@tool
def calculate_ev_range(
    battery_capacity_kwh: float,
    consumption_kwh_per_100km: float,
    usable_battery_percentage: float = 100.0,
) -> str:
    """
    Calculate estimated EV driving range.

    Use when the user provides battery capacity and energy consumption.
    The result is a mathematical estimate, not guaranteed real-world range.
    """

    try:
        estimated_range = _calculate_range_km(
            battery_capacity_kwh,
            consumption_kwh_per_100km,
            usable_battery_percentage,
        )

        usable_capacity = battery_capacity_kwh * usable_battery_percentage / 100

        logger.info("EV range calculated: %.2f km", estimated_range)

        return (
            f"Estimated EV driving range: {estimated_range} km\n\n"
            f"Battery capacity: {battery_capacity_kwh} kWh\n"
            f"Usable battery percentage: {usable_battery_percentage}%\n"
            f"Usable battery energy: {usable_capacity:.2f} kWh\n"
            f"Energy consumption: {consumption_kwh_per_100km} kWh/100 km\n\n"
            "This is a mathematical estimate. Actual range varies with "
            "speed, weather, terrain, vehicle load, climate control and battery condition."
        )

    except (ValueError, TypeError) as error:
        logger.warning("EV range calculation failed: %s", error)
        return f"Unable to calculate EV range: {error}"


# --------------------------------------------------
# TOOL 3: CHARGING COST CALCULATOR
# --------------------------------------------------

def _calculate_charging_cost(
    energy_kwh: float,
    tariff_per_kwh: float,
    currency_code: str = "INR",
    session_fee: float = 0.0,
) -> tuple[float, float]:
    """Calculate charging cost using energy, tariff and optional fee."""

    _validate_number("Energy required", energy_kwh)
    _validate_number("Electricity tariff", tariff_per_kwh)
    _validate_number("Session fee", session_fee)

    if energy_kwh <= 0:
        raise ValueError("Energy required must be greater than zero.")

    if tariff_per_kwh < 0:
        raise ValueError("Electricity tariff cannot be negative.")

    if session_fee < 0:
        raise ValueError("Session fee cannot be negative.")

    if not isinstance(currency_code, str) or not re.fullmatch(
        r"[A-Za-z]{3}", currency_code.strip()
    ):
        raise ValueError("Currency code must be a 3-letter code, such as INR, USD or EUR.")

    currency_code = currency_code.strip().upper()

    energy_cost = energy_kwh * tariff_per_kwh
    total_cost = energy_cost + session_fee

    return round(energy_cost, 2), round(total_cost, 2)


@tool
def calculate_charging_cost(
    energy_kwh: float,
    tariff_per_kwh: float,
    currency_code: str = "INR",
    session_fee: float = 0.0,
) -> str:
    """
    Calculate EV charging cost.

    Args:
        energy_kwh: Energy to be charged in kWh.
        tariff_per_kwh: Electricity price per kWh in the selected currency.
        currency_code: Three-letter currency code, e.g. INR, USD, EUR.
        session_fee: Optional additional charging/session fee.

    Use when a user provides charging energy and electricity tariff.
    """

    try:
        energy_cost, total_cost = _calculate_charging_cost(
            energy_kwh,
            tariff_per_kwh,
            currency_code,
            session_fee,
        )

        currency = currency_code.strip().upper()

        logger.info("Charging cost calculated: %s %.2f", currency, total_cost)

        return (
            "EV Charging Cost Estimate\n\n"
            f"Energy required: {energy_kwh} kWh\n"
            f"Electricity tariff: {currency} {tariff_per_kwh}/kWh\n"
            f"Energy cost: {currency} {energy_cost:.2f}\n"
            f"Session fee: {currency} {session_fee:.2f}\n"
            f"Total charging cost: {currency} {total_cost:.2f}\n\n"
            "Estimate only. Actual cost may include taxes, time-based fees, "
            "parking charges or other provider-specific fees."
        )

    except (ValueError, TypeError) as error:
        logger.warning("Charging cost calculation failed: %s", error)
        return f"Unable to calculate charging cost: {error}"


# --------------------------------------------------
# TOOL 4: CHARGING TIME ESTIMATOR
# --------------------------------------------------

def _estimate_charging_time(
    energy_kwh: float,
    charger_power_kw: float,
    charging_efficiency_percentage: float = 90.0,
) -> float:
    """Estimate charging duration in hours."""

    values = {
        "Energy required": energy_kwh,
        "Charger power": charger_power_kw,
        "Charging efficiency": charging_efficiency_percentage,
    }

    for name, value in values.items():
        _validate_number(name, value)

    if energy_kwh <= 0:
        raise ValueError("Energy required must be greater than zero.")

    if charger_power_kw <= 0:
        raise ValueError("Charger power must be greater than zero.")

    if not 0 < charging_efficiency_percentage <= 100:
        raise ValueError("Charging efficiency must be greater than 0 and at most 100.")

    effective_power = charger_power_kw * charging_efficiency_percentage / 100
    return round(energy_kwh / effective_power, 2)


@tool
def estimate_ev_charging_time(
    energy_kwh: float,
    charger_power_kw: float,
    charging_efficiency_percentage: float = 90.0,
) -> str:
    """
    Estimate EV charging time.

    Args:
        energy_kwh: Energy that needs to be added to the battery.
        charger_power_kw: Effective charger power in kW.
        charging_efficiency_percentage: Assumed charging efficiency, default 90%.

    Use when the user provides energy to add and charger power.
    This is a simplified estimate and does not model battery charging curves.
    """

    try:
        hours = _estimate_charging_time(
            energy_kwh,
            charger_power_kw,
            charging_efficiency_percentage,
        )

        total_minutes = round(hours * 60)
        whole_hours, remaining_minutes = divmod(total_minutes, 60)

        logger.info("Charging time estimated: %.2f hours", hours)

        return (
            "Estimated EV Charging Time\n\n"
            f"Energy to add: {energy_kwh} kWh\n"
            f"Charger power: {charger_power_kw} kW\n"
            f"Assumed charging efficiency: {charging_efficiency_percentage}%\n"
            f"Estimated duration: {hours} hours "
            f"(approximately {whole_hours} hours {remaining_minutes} minutes)\n\n"
            "This is a simplified estimate. Actual charging time depends on "
            "the vehicle's maximum charging rate, battery temperature, "
            "state of charge and charging curve."
        )

    except (ValueError, TypeError) as error:
        logger.warning("Charging time estimation failed: %s", error)
        return f"Unable to estimate charging time: {error}"


# --------------------------------------------------
# TOOL 5: EV TROUBLESHOOTING ASSISTANT
# --------------------------------------------------

def _get_ev_troubleshooting_guidance(symptom: str) -> str:
    """Provide safe initial guidance for common EV symptoms."""

    if not isinstance(symptom, str) or not symptom.strip():
        raise ValueError("Please provide a valid EV symptom.")

    text = symptom.lower()

    # Potential immediate safety hazards
    danger_terms = (
        "smoke", "fire", "flame", "burning smell",
        "battery swelling", "battery overheating",
        "sparks", "electric shock",
    )

    if any(term in text for term in danger_terms):
        return (
            "HIGH-PRIORITY SAFETY WARNING\n\n"
            "Stop using and charging the vehicle if it is safe to do so. "
            "Move away from the vehicle and keep others away. "
            "If there is smoke, fire or immediate danger, contact local "
            "emergency services. Do not touch the high-voltage battery, "
            "cables or damaged components. Do not attempt repairs. "
            "Contact the vehicle manufacturer or a qualified EV emergency service."
        )

    if any(term in text for term in ("not charging", "won't charge", "not charge", "charging stopped")):
        return (
            "CHARGING ISSUE\n\n"
            "1. Check whether the charging station reports an error.\n"
            "2. Check the connector and cable for visible damage without touching damaged parts.\n"
            "3. Confirm that the charging session has been authorized and started.\n"
            "4. Check the vehicle dashboard for charging warnings.\n"
            "5. If the issue continues, try an approved charger if safe and contact the charging provider or manufacturer.\n\n"
            "Do not force the connector or bypass charging safety features."
        )

    if any(term in text for term in ("low range", "reduced range", "range dropped", "range loss")):
        return (
            "REDUCED DRIVING RANGE\n\n"
            "1. Check recent energy consumption on the vehicle display.\n"
            "2. Consider weather, speed, terrain and climate-control usage.\n"
            "3. Check tyre pressure according to the vehicle manual.\n"
            "4. Look for battery or drivetrain warning messages.\n"
            "5. If the reduction is sudden or persistent, arrange a qualified vehicle inspection."
        )

    if any(term in text for term in ("warning light", "warning symbol", "dashboard warning", "error code")):
        return (
            "VEHICLE WARNING\n\n"
            "Check the exact warning message in the vehicle display and owner's manual. "
            "Do not ignore red warnings or instructions to stop the vehicle. "
            "If the vehicle reports a critical battery, brake or electrical fault, "
            "stop in a safe location and contact qualified assistance. "
            "Share the exact warning text, vehicle model and year for more specific guidance."
        )

    if any(term in text for term in ("won't start", "not starting", "does not start", "won't turn on")):
        return (
            "VEHICLE STARTING ISSUE\n\n"
            "1. Check the dashboard for warning messages.\n"
            "2. Check the key fob battery and follow the owner's manual for key recognition.\n"
            "3. Confirm the vehicle is in the required parking state and the brake pedal is applied as instructed by the manufacturer.\n"
            "4. If warnings persist, contact roadside assistance or an authorized service centre.\n\n"
            "Do not attempt high-voltage electrical repairs."
        )

    return (
        "GENERAL EV TROUBLESHOOTING\n\n"
        "I need more details to narrow down the issue. Share the exact symptom, "
        "any dashboard warning or error code, and the vehicle make, model and year. "
        "For vehicle-specific instructions, consult the owner's manual or an "
        "authorized service centre. Do not attempt high-voltage repairs."
    )


@tool
def troubleshoot_ev(symptom: str) -> str:
    """
    Provide safe initial troubleshooting guidance for common EV symptoms.

    Use for charging problems, reduced range, warning lights,
    starting problems or possible battery safety issues.

    This tool does not diagnose the vehicle or replace a qualified technician.
    """

    try:
        guidance = _get_ev_troubleshooting_guidance(symptom)
        logger.info("EV troubleshooting guidance generated for symptom: %s", symptom)
        return guidance

    except (ValueError, TypeError) as error:
        logger.warning("EV troubleshooting failed: %s", error)
        return f"Unable to provide troubleshooting guidance: {error}"


# --------------------------------------------------
# REGISTER ALL EV BUDDY TOOLS
# --------------------------------------------------

def create_ev_tools(retriever):
    """Create and return all tools available to the EV Buddy agent."""

    search_tool = create_search_tool(retriever)

    tools = [
        search_tool,
        calculate_ev_range,
        calculate_charging_cost,
        estimate_ev_charging_time,
        troubleshoot_ev,
    ]

    logger.info(
        "EV Buddy initialized with %d tools: %s",
        len(tools),
        [registered_tool.name for registered_tool in tools],
    )

    return tools
