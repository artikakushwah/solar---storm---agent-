from app.services.noaa_services import get_latest_kp, get_flare_data
from app.services.rules import kp_to_g_scale, flux_to_flare_class, get_danger_level


def build_status() -> dict:
    """Fetch NOAA data and process it with the rules layer."""
    kp_data = get_latest_kp()
    flare_data = get_flare_data()

    storm = kp_to_g_scale(kp_data["kp_index"])
    peak_class = flux_to_flare_class(flare_data["peak_flux"])
    latest_class = flux_to_flare_class(flare_data["latest_flux"])

    return {
        "kp_index": kp_data["kp_index"],
        "kp_time": kp_data["time"],
        "g_scale": storm["g_scale"],
        "storm_label": storm["label"],
        "storm_happening": storm["storm_happening"],
        "peak_flare_6h": peak_class,
        "peak_flare_time": flare_data["peak_time"],
        "current_flare_level": latest_class,
        "danger_level": get_danger_level(storm["g_scale"], peak_class),
    }