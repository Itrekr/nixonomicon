#!/usr/bin/env python3
"""Print the embedded ephemeris JS declaration; development only (pyswisseph)."""
import datetime as dt, json, swisseph as swe
start=dt.datetime(2020,1,1,tzinfo=dt.timezone.utc); end=dt.datetime(2041,1,1,tzinfo=dt.timezone.utc); jd=swe.julday(2020,1,1,0); fl=swe.FLG_MOSEPH
ph=[]
for i in range((end-start).days+1):
 sun=swe.calc_ut(jd+i,swe.SUN,fl)[0][0]; moon=swe.calc_ut(jd+i,swe.MOON,fl)[0][0];ph.append(round((moon-sun)%360*100)%36000)
seasons=[]
for yr in range(2019,2042):
 for i,ang in enumerate((0,90,180,270)):
  cross=swe.solcross_ut(ang,swe.julday(yr,1,1,0),fl); d=(cross-2440587.5)*86400000;seasons.append([round(d),i])
astro='''// Precomputed Moshier ephemeris: daily apparent ecliptic elongations; solar crossings.\nconst ASTRO_START=%d, LUNAR=%s, SEASONS=%s;\n'''%(int(start.timestamp()*1000),json.dumps(ph,separators=(',',':')),json.dumps(seasons,separators=(',',':')))
print(astro)
