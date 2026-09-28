from datetime import datetime
from zoneinfo import ZoneInfo

def get_time(timezone):
    try:
        current_time = datetime.now(ZoneInfo(timezone))
        return current_time.strftime("%Y-%m-%d %H:%M:%S")
    except Exception as error:
        return f"Time tool error: {error}"
