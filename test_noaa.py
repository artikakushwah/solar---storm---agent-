from app.services.noaa_services import get_latest_kp

data = get_latest_kp()
print("Latest observation:", data["time"])
print("Kp index:", data["kp_index"])