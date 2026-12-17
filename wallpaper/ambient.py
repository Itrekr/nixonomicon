"""Civil twilight phase rules matching NixSeason astro.py. No network lookup."""
import json, os
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from functools import lru_cache

def location():
    root=Path(os.environ.get("XDG_CONFIG_HOME") or Path.home()/".config")
    for path in (root/"nixonomicon/location.json", root/"omarchy-seasonal/config.json"):
        try:
            data=json.loads(path.read_text()); loc=data.get("location",data)
            lat,lon=float(loc["latitude"]),float(loc["longitude"]); zone=loc["timezone"]
            if not (-90<=lat<=90 and -180<=lon<=180): continue
            ZoneInfo(zone); return dict(latitude=lat,longitude=lon,timezone=zone)
        except (OSError,ValueError,TypeError,KeyError): pass
    return None
def classify(now, events):
    dawn,sunrise,sunset,dusk=events
    return "night" if now<dawn else "dawn" if now<sunrise else "day" if now<sunset else "dusk" if now<dusk else "night"
@lru_cache(maxsize=16)
def boundaries(day,lat,lon,zone):
    from astral import Observer
    from astral.sun import dawn,sunrise,sunset,dusk
    obs=Observer(latitude=lat,longitude=lon); tz=ZoneInfo(zone)
    return tuple(fn(obs,date=day,tzinfo=tz) for fn in (dawn,sunrise,sunset,dusk))
def phase(now=None):
    loc=location()
    if loc is None:
        # No location is inferred or transmitted. Use local clock until configured.
        local=(now or datetime.now(timezone.utc)).astimezone()
        minute=local.hour*60+local.minute
        return "night" if minute<360 or minute>=1140 else "dawn" if minute<420 else "day" if minute<1080 else "dusk"
    tz=ZoneInfo(loc["timezone"]); now=(now or datetime.now(timezone.utc)).astimezone(tz)
    try: return classify(now,boundaries(now.date(),loc["latitude"],loc["longitude"],loc["timezone"]))
    except (ValueError,ImportError):
        # Polar days/nights: use solar elevation when an event does not occur.
        try:
            from astral import Observer
            from astral.sun import elevation
            obs=Observer(latitude=loc["latitude"],longitude=loc["longitude"])
            el=elevation(obs,now); later=elevation(obs,now.replace(second=0,microsecond=0)+__import__('datetime').timedelta(minutes=2))
            return "day" if el>=-.833 else "night" if el< -6 else "dawn" if later>el else "dusk"
        except (ImportError,ValueError): return "day" if 7<=now.hour<18 else "night"
if __name__=="__main__": print(phase())
