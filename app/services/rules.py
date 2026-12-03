def kp_to_g_scale(kp: float) -> dict:
    """Convert a Kp index to NOAA's G-scale geomagnetic storm level."""
    if kp >= 9:
        code, label = "G5", "Extreme"
    elif kp >= 8:
        code, label = "G4", "Severe"
    elif kp >= 7:
        code, label = "G3", "Strong"
    elif kp >= 6:
        code, label = "G2", "Moderate"
    elif kp >= 5:
        code, label = "G1", "Minor"
    else:
        code, label = "G0", "No storm"

    return {
        "g_scale": code,
        "label": label,
        "storm_happening": code != "G0",
    }


def flux_to_flare_class(flux: float) -> str:
    """Convert X-ray flux (W/m^2) to a flare class like 'M2.3'."""
    for base, letter in [(1e-4, "X"), (1e-5, "M"), (1e-6, "C"), (1e-7, "B")]:
        if flux >= base:
            return f"{letter}{flux / base:.1f}"
    return f"A{flux / 1e-8:.1f}"


def get_danger_level(g_code: str, flare_class: str) -> str:
    """Combine storm level and flare class into low / moderate / high."""
    g = int(g_code[1])
    letter = flare_class[0]

    if g >= 3 or letter == "X":
        return "high"
    if g >= 1 or letter == "M":
        return "moderate"
    return "low"