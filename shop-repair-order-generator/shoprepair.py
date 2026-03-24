#!/usr/bin/env python3
"""
Shop Repair Order Generator — Day 1 MVP

Interactive CLI that:
- collects customer + vehicle details
- collects labor and parts line items
- computes totals + optional tax
- prints a formatted repair order
- optionally saves to a .txt file
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path


SHOP_NAME = "Ntune Auto Shop"
SEVERE_DAMAGE_LABOR_MULTIPLIER = 1.25
EXPENSIVE_PART_SURCHARGE_PERCENT = 10.0
METAL_PART_HANDLING_FEE = 7.5


@dataclass
class LaborLine:
    description: str
    hours: float
    rate: float
    severe_damage: bool = False

    @property
    def total(self) -> float:
        return self.hours * self.rate


@dataclass
class PartLine:
    description: str
    qty: float
    unit_price: float
    expensive: bool = False
    metal: bool = False
    also_plastic: bool = False
    also_aluminum: bool = False
    also_steel: bool = False
    also_copper: bool = False
    also_brass: bool = False
    also_bronze: bool = False
    also_zinc: bool = False
    also_lead: bool = False
    also_tin: bool = False
    also_other: bool = False

    @property
    def total(self) -> float:
        return self.qty * self.unit_price


@dataclass
class RepairOrder:
    ro_number: str
    ro_date: str
    customer_name: str
    customer_phone: str
    vehicle: str
    mileage: str
    labor_lines: list[LaborLine] = field(default_factory=list)
    part_lines: list[PartLine] = field(default_factory=list)
    tax_percent: float = 0.0

    @property
    def labor_subtotal(self) -> float:
        return sum(labor_line_total(x) for x in self.labor_lines)

    @property
    def parts_subtotal(self) -> float:
        return sum(part_line_total(x) for x in self.part_lines)

    @property
    def subtotal(self) -> float:
        return self.labor_subtotal + self.parts_subtotal

    @property
    def tax_amount(self) -> float:
        return self.subtotal * (self.tax_percent / 100.0)

    @property
    def grand_total(self) -> float:
        return self.subtotal + self.tax_amount


def ask_non_empty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Please enter a value.")


def ask_float(prompt: str, min_value: float = 0.0) -> float:
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if value < min_value:
                print(f"Value must be at least {min_value}.")
                continue
            return value
        except ValueError:
            print("Please enter a valid number.")


def ask_yes_no(prompt: str) -> bool:
    while True:
        raw = input(f"{prompt} [y/n]: ").strip().lower()
        if raw in {"y", "yes"}:
            return True
        if raw in {"n", "no"}:
            return False
        print("Please answer y or n.")


def collect_labor_lines() -> list[LaborLine]:
    lines: list[LaborLine] = []
    print("\n--- Labor Lines ---")
    while ask_yes_no("Add labor line?"):
        desc = ask_non_empty("  Description: ")
        hours = ask_float("  Hours: ", min_value=0.0)
        rate = ask_float("  Rate ($/hr): ", min_value=0.0)
        severe_damage = ask_yes_no("  Severe damage involved?")
        lines.append(
            LaborLine(
                description=desc,
                hours=hours,
                rate=rate,
                severe_damage=severe_damage,
            )
        )
    return lines


def collect_part_lines() -> list[PartLine]:
    lines: list[PartLine] = []
    print("\n--- Part Lines ---")
    while ask_yes_no("Add part line?"):
        desc = ask_non_empty("  Description: ")
        qty = ask_float("  Quantity: ", min_value=0.0)
        unit_price = ask_float("  Unit price ($): ", min_value=0.0)
        expensive = ask_yes_no("  Is this an expensive/special-order part?")
        metal = ask_yes_no("  Is this part primarily metal?")
        material = ask_non_empty(
            "  Material (plastic/aluminum/steel/copper/brass/bronze/zinc/lead/tin/other): "
        ).strip().lower()

        material_flags = {
            "also_plastic": material == "plastic",
            "also_aluminum": material == "aluminum",
            "also_steel": material == "steel",
            "also_copper": material == "copper",
            "also_brass": material == "brass",
            "also_bronze": material == "bronze",
            "also_zinc": material == "zinc",
            "also_lead": material == "lead",
            "also_tin": material == "tin",
            "also_other": material not in {
                "plastic",
                "aluminum",
                "steel",
                "copper",
                "brass",
                "bronze",
                "zinc",
                "lead",
                "tin",
            },
        }

        lines.append(
            PartLine(
                description=desc,
                qty=qty,
                unit_price=unit_price,
                expensive=expensive,
                metal=metal,
                **material_flags,
            )
        )
    return lines


def money(value: float) -> str:
    return f"${value:,.2f}"


def labor_line_total(line: LaborLine) -> float:
    base_total = line.total
    if line.severe_damage:
        return base_total * SEVERE_DAMAGE_LABOR_MULTIPLIER
    return base_total


def labor_line_note(line: LaborLine) -> str:
    if line.severe_damage:
        return f" (severe x{SEVERE_DAMAGE_LABOR_MULTIPLIER:.2f})"
    return ""


def part_line_total(line: PartLine) -> float:
    total = line.total
    if line.expensive:
        total += total * (EXPENSIVE_PART_SURCHARGE_PERCENT / 100.0)
    if line.metal:
        total += METAL_PART_HANDLING_FEE
    return total


def part_line_note(line: PartLine) -> str:
    notes: list[str] = []
    if line.expensive:
        notes.append(f"expensive +{EXPENSIVE_PART_SURCHARGE_PERCENT:.0f}%")
    if line.metal:
        notes.append(f"metal fee +{money(METAL_PART_HANDLING_FEE)}")
    if notes:
        return " (" + ", ".join(notes) + ")"
    return ""


def render_ro(ro: RepairOrder) -> str:
    width = 72
    lines: list[str] = []

    lines.append("=" * width)
    lines.append(f"{SHOP_NAME}".center(width))
    lines.append("REPAIR ORDER".center(width))
    lines.append("=" * width)
    lines.append(f"RO #: {ro.ro_number:<20} Date: {ro.ro_date}")
    lines.append(f"Customer: {ro.customer_name}")
    lines.append(f"Phone:    {ro.customer_phone}")
    lines.append(f"Vehicle:  {ro.vehicle}")
    lines.append(f"Mileage:  {ro.mileage}")
    lines.append("-" * width)

    lines.append("LABOR")
    if ro.labor_lines:
        for i, item in enumerate(ro.labor_lines, start=1):
            line_total = labor_line_total(item)
            lines.append(
                f"{i:>2}. {item.description}{labor_line_note(item)} | {item.hours:.2f}h x {money(item.rate)} = {money(line_total)}"
            )
    else:
        lines.append("  (none)")
    lines.append(f"Labor subtotal: {money(ro.labor_subtotal)}")
    lines.append("-" * width)

    lines.append("PARTS")
    if ro.part_lines:
        for i, item in enumerate(ro.part_lines, start=1):
            line_total = part_line_total(item)
            lines.append(
                f"{i:>2}. {item.description}{part_line_note(item)} | {item.qty:.2f} x {money(item.unit_price)} = {money(line_total)}"
            )
    else:
        lines.append("  (none)")
    lines.append(f"Parts subtotal: {money(ro.parts_subtotal)}")
    lines.append("-" * width)

    lines.append(f"Subtotal:   {money(ro.subtotal)}")
    lines.append(f"Tax ({ro.tax_percent:.2f}%): {money(ro.tax_amount)}")
    lines.append(f"GRAND TOTAL: {money(ro.grand_total)}")
    lines.append("=" * width)

    return "\n".join(lines)


def build_output_filename(ro_number: str, ro_date: str) -> str:
    safe_ro = "".join(ch for ch in ro_number if ch.isalnum() or ch in {"-", "_"}).strip("_-")
    safe_ro = safe_ro or "unknown"
    return f"repair_order_{safe_ro}_{ro_date}.txt"


def run_interactive() -> int:
    print("\nShop Repair Order Generator")
    print("Create a repair order and optionally save it as a .txt file.\n")

    ro_number = ask_non_empty("RO number: ")
    ro_date = input("Date [YYYY-MM-DD] (blank = today): ").strip() or date.today().isoformat()
    customer_name = ask_non_empty("Customer name: ")
    customer_phone = ask_non_empty("Customer phone: ")
    vehicle = ask_non_empty("Vehicle (e.g. 2015 Toyota Camry): ")
    mileage = ask_non_empty("Mileage: ")

    labor_lines = collect_labor_lines()
    part_lines = collect_part_lines()
    tax_percent = ask_float("\nTax percent (e.g. 8.25, blank not allowed): ", min_value=0.0)

    ro = RepairOrder(
        ro_number=ro_number,
        ro_date=ro_date,
        customer_name=customer_name,
        customer_phone=customer_phone,
        vehicle=vehicle,
        mileage=mileage,
        labor_lines=labor_lines,
        part_lines=part_lines,
        tax_percent=tax_percent,
    )

    output = render_ro(ro)
    print("\n" + output + "\n")

    if ask_yes_no("Save repair order to a text file?"):
        filename = build_output_filename(ro.ro_number, ro.ro_date)
        path = Path(filename)
        path.write_text(output + "\n", encoding="utf-8")
        print(f"Saved: {path.resolve()}")

    return 0


def main() -> int:
    return run_interactive()


if __name__ == "__main__":
    raise SystemExit(main())


