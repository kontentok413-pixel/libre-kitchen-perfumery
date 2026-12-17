"""Libre-inspired kitchen Eau de Parfum (20.0 g, 20% EdP).

Blend design:
- Classic 20% EdP concentrate (4.0 g) in perfumer's alcohol (16.0 g) for a 20.0 g
  small-bottle batch measurable on a 0.1 g kitchen scale.
- Lavender (1.1 g total) bridges top (0.5 g) and heart (0.6 g) as the dominant
  floral note, outsizing orange blossom (0.5 g) and jasmine (0.3 g).
- Top tier (1.1 g) keeps mandarin, petitgrain, and blackcurrant bright and
  light; heart (1.4 g) builds the floral core; base (1.5 g) anchors with
  heavier musk, vanilla, cedar, and trace ambergris.
- Blackcurrant (0.1 g) and ambergris (0.1 g) sit at the 0.1 g minimum so neither
  overwhelms the blend.
"""

from decimal import Decimal
import os
from pathlib import Path

# Named gram constants (0.1 g precision)
TOP_NOTES = {
    "lavender": Decimal("0.5"),
    "mandarin": Decimal("0.3"),
    "petitgrain": Decimal("0.2"),
    "blackcurrant": Decimal("0.1"),
}

HEART_NOTES = {
    "lavender": Decimal("0.6"),
    "orange blossom": Decimal("0.5"),
    "jasmine": Decimal("0.3"),
}

BASE_NOTES = {
    "musk": Decimal("0.5"),
    "vanilla": Decimal("0.5"),
    "cedar": Decimal("0.4"),
    "ambergris": Decimal("0.1"),
}

CARRIER_NAME = "perfumer's alcohol"
CARRIER_GRAMS = Decimal("16.0")
STATED_TOTAL_GRAMS = Decimal("20.0")

REQUIRED_NOTES = (
    "lavender",
    "mandarin",
    "blackcurrant",
    "petitgrain",
    "orange blossom",
    "jasmine",
    "musk",
    "vanilla",
    "cedar",
    "ambergris",
)


def _format_group(notes: dict[str, Decimal]) -> str:
    return ", ".join(f"{name} {grams}g" for name, grams in notes.items())


def build_recipe() -> str:
    """Build the validated recipe entry text from the gram constants."""
    top_sum = sum(TOP_NOTES.values(), Decimal("0"))
    heart_sum = sum(HEART_NOTES.values(), Decimal("0"))
    base_sum = sum(BASE_NOTES.values(), Decimal("0"))
    concentrate_sum = top_sum + heart_sum + base_sum
    lavender_total = TOP_NOTES["lavender"] + HEART_NOTES["lavender"]

    return (
        f"Libre-Inspired Kitchen Perfume ({STATED_TOTAL_GRAMS}g, 20% EdP)\n"
        f"Top ({top_sum}g): {_format_group(TOP_NOTES)}.\n"
        f"Heart ({heart_sum}g): {_format_group(HEART_NOTES)}.\n"
        f"Base ({base_sum}g): {_format_group(BASE_NOTES)}.\n"
        f"Carrier: {CARRIER_NAME} {CARRIER_GRAMS}g.\n"
        f"Total: {STATED_TOTAL_GRAMS}g ({concentrate_sum}g concentrate + "
        f"{CARRIER_GRAMS}g carrier; {lavender_total}g lavender bridges top & heart).\n\n"
        "Steps:\n"
        "1. Tare a dark glass bottle on a 0.1g scale; weigh base, heart, then top notes and swirl.\n"
        f"2. Add {CARRIER_GRAMS}g {CARRIER_NAME}, cap, and shake 15 sec.\n"
        "3. Macerate 14 days in a dark cupboard, shaking every 2-3 days.\n"
        "4. Rest 24h cold, strain via coffee filter into a 25mL spray bottle.\n"
        "Safety: Patch-test 1 drop on inner forearm; wait 24h before wear."
    )


def validate_recipe(text: str) -> None:
    """Verify length gate, all required notes, and exact gram summation."""
    length = len(text)
    if not (1 <= length <= 800):
        raise ValueError(f"Entry length {length} outside 1-800 character gate.")

    lowered = text.lower()
    missing = [note for note in REQUIRED_NOTES if note not in lowered]
    if missing:
        raise ValueError(f"Missing required notes: {', '.join(missing)}")

    for section in ("top (", "heart (", "base ("):
        if section not in lowered:
            raise ValueError(f"Missing pyramid group: {section}")

    if f"total: {STATED_TOTAL_GRAMS}g" not in lowered:
        raise ValueError(f"Stated total {STATED_TOTAL_GRAMS}g missing from recipe text.")

    all_grams = (
        list(TOP_NOTES.values())
        + list(HEART_NOTES.values())
        + list(BASE_NOTES.values())
        + [CARRIER_GRAMS]
    )
    for g in all_grams:
        if g <= 0 or g != g.quantize(Decimal("0.1")):
            raise ValueError(f"Amount {g}g is not a positive 0.1g scale increment.")

    computed_total = sum(all_grams, Decimal("0"))
    if computed_total != STATED_TOTAL_GRAMS:
        raise ValueError(
            f"Gram sum {computed_total}g does not match stated total {STATED_TOTAL_GRAMS}g."
        )


def main() -> None:
    recipe = build_recipe()
    validate_recipe(recipe)

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "entry.txt").write_text(recipe, encoding="utf-8")


if __name__ == "__main__":
    main()
