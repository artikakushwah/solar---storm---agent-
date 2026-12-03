import requests

KP_URL = "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json"
XRAY_URL = "https://services.swpc.noaa.gov/json/goes/primary/xrays-6-hour.json"


def get_latest_kp() -> dict:
    """Fetch the latest planetary Kp index from NOAA SWPC."""
    try:
        response = requests.get(KP_URL, timeout=15)
        response.raise_for_status()
        data = response.json()

        if not isinstance(data, list) or len(data) < 2:
            raise ValueError("Invalid NOAA response")

        latest = data[-1]

        return {
            "time": latest["time_tag"],
            "kp_index": float(latest["Kp"]),
            "a_running": latest["a_running"],
            "station_count": latest["station_count"],
        }

    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"NOAA API request failed: {e}") from e

    except (ValueError, KeyError, IndexError, TypeError) as e:
        raise RuntimeError(f"NOAA data processing failed: {e}") from e


def get_flare_data() -> dict:
    """Fetch the last 6 hours of GOES X-ray flux and return the peak and latest values."""
    try:
        response = requests.get(XRAY_URL, timeout=15)
        response.raise_for_status()
        data = response.json()

        # Keep only the long-wavelength channel (0.1-0.8 nm), used for flare classes
        readings = [
            d for d in data
            if d.get("energy") == "0.1-0.8nm" and d.get("flux") is not None
        ]
        if not readings:
            raise ValueError("No X-ray readings found")

        peak = max(readings, key=lambda d: d["flux"])
        latest = readings[-1]

        return {
            "peak_flux": float(peak["flux"]),
            "peak_time": peak["time_tag"],
            "latest_flux": float(latest["flux"]),
            "latest_time": latest["time_tag"],
        }

    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"NOAA X-ray request failed: {e}") from e

    except (ValueError, KeyError, IndexError, TypeError) as e:
        raise RuntimeError(f"NOAA X-ray processing failed: {e}") from e