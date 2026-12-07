"""Build the Almaty PM2.5 dashboard.

Outputs (all in dashboard/):
  tableau_daily.csv, tableau_hourly.csv  - tidy extracts for Tableau / Power BI
  dashboard.html                         - self-contained interactive Plotly dashboard

Run from the project root:  .venv/bin/python dashboard/build_dashboard.py
"""
import json
from pathlib import Path

import pandas as pd
from plotly.offline import get_plotlyjs

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dashboard"
WHO_24H = 15  # WHO 2021 guideline, 24-hour mean PM2.5 (µg/m³)

# US EPA PM2.5 breakpoints (2012 NAAQS AQI table, upper bound of each class, µg/m³)
AQI_BINS = [-1, 12.0, 35.4, 55.4, 150.4, 250.4, float("inf")]
AQI_LABELS = ["Good", "Moderate", "Unhealthy for sensitive groups",
              "Unhealthy", "Very unhealthy", "Hazardous"]
AQI_COLORS = ["#00a65a", "#e6c300", "#ff7e00", "#e0201b", "#8f3f97", "#7e0023"]
SEASON_COLORS = {"winter": "#2b6cb0", "spring": "#38a169",
                 "summer": "#dd8a1e", "autumn": "#9c4221"}
SEASON_ORDER = ["winter", "spring", "summer", "autumn"]
SECTOR_ORDER = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]


def aqi_category(s):
    return pd.cut(s, AQI_BINS, labels=AQI_LABELS).astype(str)


# ---------- 1. Tableau-ready extracts ----------
daily = pd.read_csv(ROOT / "data/clean/almaty_daily_clean.csv", parse_dates=["date_local"])
hourly = pd.read_csv(ROOT / "data/clean/almaty_hourly_clean.csv")

t_daily = pd.DataFrame({
    "Date": daily["date_local"].dt.date,
    "Year": daily["year"],
    "Month": daily["month"],
    "Month name": daily["date_local"].dt.strftime("%b"),
    "Weekday": daily["weekday"],
    "Season": daily["season"].str.title(),
    "Heating season": daily["heating_season"],
    "Winter label": daily["winter_label"],
    "PM2.5 daily mean (µg/m³)": daily["pm25_mean"].round(2),
    "PM2.5 daily max (µg/m³)": daily["pm25_max"].round(1),
    "Valid hours": daily["valid_hours"],
    "Temperature (°C)": daily["temperature_2m"].round(2),
    "Relative humidity (%)": daily["relative_humidity_2m"].round(1),
    "Wind speed (m/s)": daily["wind_speed_ms"].round(2),
    "Wind U (m/s)": daily["wind_u"].round(3),
    "Wind V (m/s)": daily["wind_v"].round(3),
    "Precipitation (mm)": daily["precipitation_sum"].round(2),
    "Surface pressure (hPa)": daily["surface_pressure"].round(1),
    "Boundary layer height (m)": daily["boundary_layer_height"].round(0),
    "Exceeds WHO 24h (15)": daily["pm25_mean"] > WHO_24H,
    "AQI-style category": aqi_category(daily["pm25_mean"]),
})
t_daily.to_csv(OUT / "tableau_daily.csv", index=False, encoding="utf-8")

# datetime_local carries +06:00/+05:00 offsets; keep the local wall-clock time only
t_hourly = pd.DataFrame({
    "Datetime (local)": hourly["datetime_local"].str[:19],
    "Date": hourly["date_local"],
    "Year": hourly["year"],
    "Month": hourly["month"],
    "Hour": hourly["hour"],
    "Weekday": hourly["weekday"],
    "Season": hourly["season"].str.title(),
    "Heating season": hourly["heating_season"],
    "PM2.5 hourly (µg/m³)": hourly["pm25"],
    "Temperature (°C)": hourly["temperature_2m"],
    "Relative humidity (%)": hourly["relative_humidity_2m"],
    "Wind speed (m/s)": hourly["wind_speed_ms"].round(2),
    "Wind direction (°)": hourly["wind_direction_10m"],
    "Wind sector": hourly["wind_sector"],
    "Precipitation (mm)": hourly["precipitation"],
    "Boundary layer height (m)": hourly["boundary_layer_height"],
    "Is spike": hourly["is_spike"],
    "Is interpolated": hourly["is_interpolated"],
    "AQI-style category (hourly, indicative)": aqi_category(hourly["pm25"]),
})
t_hourly.to_csv(OUT / "tableau_hourly.csv", index=False, encoding="utf-8")

# ---------- 2. Data for the HTML dashboard ----------
# Daily rows go in as-is; hourly data is pre-summed per (year, month, season, heating, hour/sector)
# so the browser can re-aggregate it for any filter without shipping 35k rows.
d = daily.assign(date=daily["date_local"].dt.strftime("%Y-%m-%d"))[
    ["date", "year", "month", "season", "heating_season", "pm25_mean", "pm25_max", "temperature_2m",
     "wind_speed_ms", "boundary_layer_height"]].round(2)
keys = ["year", "month", "season", "heating_season"]
by_hour = hourly.groupby(keys + ["hour"])["pm25"].agg(["sum", "count"]).reset_index()
by_sector = hourly.groupby(keys + ["wind_sector"])["pm25"].agg(["sum", "count"]).reset_index()

data = {
    "daily": json.loads(d.to_json(orient="records")),
    "hour": json.loads(by_hour.round(2).to_json(orient="records")),
    "sector": json.loads(by_sector.round(2).to_json(orient="records")),
    "years": sorted(daily["year"].unique().tolist()),
    "who": WHO_24H, "seasonColors": SEASON_COLORS, "seasons": SEASON_ORDER,
    "sectors": SECTOR_ORDER, "aqiLabels": AQI_LABELS, "aqiColors": AQI_COLORS,
    "aqiBins": AQI_BINS[1:-1],
}

# ---------- 3. HTML page: plotly.js inline (works offline) + small filter script ----------
HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Almaty winter smog: PM2.5 and weather</title>
<script>__PLOTLY__</script>
<style>
 body{font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;background:#f6f7f9;color:#1f2933;margin:0}
 header{background:#fff;border-bottom:1px solid #e3e6ea;padding:18px 28px}
 h1{margin:0;font-size:22px} header p{margin:4px 0 0;color:#5f6b7a;font-size:14px}
 .filters{display:flex;gap:18px;align-items:center;padding:14px 28px;flex-wrap:wrap;font-size:14px}
 select{padding:5px 8px;border:1px solid #c9ced6;border-radius:6px;background:#fff;font-size:14px}
 .kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;padding:0 28px}
 .kpi{background:#fff;border:1px solid #e3e6ea;border-radius:10px;padding:14px 18px}
 .kpi .v{font-size:28px;font-weight:700} .kpi .l{font-size:13px;color:#5f6b7a}
 .grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;padding:14px 28px}
 .card{background:#fff;border:1px solid #e3e6ea;border-radius:10px;padding:6px;min-height:340px}
 .wide{grid-column:1 / -1}
 footer{padding:8px 28px 24px;font-size:12px;color:#5f6b7a;line-height:1.5}
 @media(max-width:900px){.grid,.kpis{grid-template-columns:1fr}}
</style></head><body>
<header><h1>Almaty winter smog: which weather conditions drive PM2.5?</h1>
<p>Daily and hourly PM2.5 at the Almaty AirNow monitor with ERA5 weather, Apr 2020 to Nov 2025. Dashed line = WHO 24-hour guideline (15 µg/m³).</p></header>
<div class="filters">
 <label>Year <select id="fYear"><option value="all">All years</option></select></label>
 <label>Season <select id="fSeason"><option value="all">All seasons</option></select></label>
 <label>Heating season <select id="fHeat"><option value="all">All</option><option value="true">Heating season</option><option value="false">Non-heating</option></select></label>
 <label>Month <select id="fMonth"><option value="all">All months</option></select></label>
</div>
<div class="kpis">
 <div class="kpi"><div class="v" id="kMean"></div><div class="l">Mean daily PM2.5 (µg/m³)</div></div>
 <div class="kpi"><div class="v" id="kPct"></div><div class="l">Days above WHO 24h guideline (15 µg/m³)</div></div>
 <div class="kpi"><div class="v" id="kWorst"></div><div class="l" id="kWorstL">Worst day</div></div>
 <div class="kpi"><div class="v" id="kDays"></div><div class="l">Days with data</div></div>
</div>
<div class="grid">
 <div class="card wide" id="gTs"></div>
 <div class="card" id="gCal"></div>
 <div class="card" id="gScatter"></div>
 <div class="card" id="gHour"></div>
 <div class="card" id="gWind"></div>
</div>
<footer>
 <b>Sources.</b> PM2.5: OpenAQ archive, location 8876 "Almaty" (AirNow feed), US Public Domain (usa.gov label 1.0).
 Weather: Open-Meteo historical weather API (ERA5 reanalysis), CC BY 4.0, "Weather data by Open-Meteo.com".
 Categories use US EPA PM2.5 AQI breakpoints (2012 table: Good ≤12, Moderate ≤35.4, USG ≤55.4, Unhealthy ≤150.4, Very unhealthy ≤250.4, Hazardous above), applied to daily means.
 Gaps in the monitor record (e.g. 2021, 2022) mean yearly figures are not fully comparable.
</footer>
<script>
const D = __DATA__;
const $ = id => document.getElementById(id);
const LAYOUT = {paper_bgcolor:'#fff', plot_bgcolor:'#fff', margin:{l:55,r:20,t:45,b:45},
  font:{size:12,color:'#1f2933'}, hoverlabel:{bgcolor:'#fff'}};
const CFG = {displaylogo:false, responsive:true};
const MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];

D.years.forEach(y => $('fYear').add(new Option(y, y)));
D.seasons.forEach(s => $('fSeason').add(new Option(s[0].toUpperCase()+s.slice(1), s)));
MONTHS.forEach((m,i) => $('fMonth').add(new Option(m, i+1)));

// one predicate shared by every view, so all filters apply to all charts
function keep(r){
  const y=$('fYear').value, s=$('fSeason').value, h=$('fHeat').value, m=$('fMonth').value;
  return (y==='all'||r.year==+y) && (s==='all'||r.season===s) &&
         (h==='all'||String(r.heating_season)===h) && (m==='all'||r.month==+m);
}
const mean = a => a.reduce((x,y)=>x+y,0)/a.length;
const fmt = (v,n=1) => (v==null||isNaN(v)) ? '–' : v.toFixed(n);

function title(t){ return {text:t, x:0.02, font:{size:15}}; }

function draw(){
  const d = D.daily.filter(keep);
  const pm = d.map(r=>r.pm25_mean);

  // KPI tiles
  $('kMean').textContent = fmt(mean(pm));
  $('kPct').textContent = d.length ? fmt(100*pm.filter(v=>v>D.who).length/d.length,0)+'%' : '–';
  const worst = d.reduce((a,r)=>(!a||r.pm25_mean>a.pm25_mean)?r:a, null);
  $('kWorst').textContent = worst ? fmt(worst.pm25_mean) : '–';
  $('kWorstL').textContent = worst ? 'Worst day: '+worst.date+' (µg/m³)' : 'Worst day';
  $('kDays').textContent = d.length.toLocaleString();

  // 1. Time series with range slider and WHO line
  // markers only: a connecting line would bridge the multi-month gaps in the monitor record
  Plotly.react('gTs', [{x:d.map(r=>r.date), y:pm, type:'scatter', mode:'markers', name:'Daily mean',
      marker:{size:4,color:pm.map(v=>D.aqiColors[D.aqiBins.filter(b=>v>b).length])},
      customdata:pm.map(v=>D.aqiLabels[D.aqiBins.filter(b=>v>b).length]),
      hovertemplate:'%{x}<br>%{y:.1f} µg/m³<br>%{customdata}<extra></extra>'}],
    {...LAYOUT, title:title('Daily mean PM2.5 (colour = EPA category)'), showlegend:false,
     yaxis:{title:{text:'µg/m³'}}, xaxis:{type:'date', rangeslider:{visible:true}},
     shapes:[{type:'line', xref:'paper', x0:0, x1:1, y0:D.who, y1:D.who, line:{color:'#e0201b',dash:'dash',width:1.5}}],
     annotations:[{xref:'paper', x:1, y:D.who, text:'WHO 15', showarrow:false, yanchor:'bottom', xanchor:'right', font:{color:'#e0201b'}}]}, CFG);

  // 2. Calendar heatmap: month x year
  const z = D.years.map(y => MONTHS.map((_,i) => { const v=d.filter(r=>r.year==y&&r.month==i+1).map(r=>r.pm25_mean); return v.length?mean(v):null; }));
  Plotly.react('gCal', [{type:'heatmap', x:MONTHS, y:D.years.map(String), z:z, colorscale:'YlOrRd', reversescale:true, zmin:0,
      colorbar:{title:{text:'µg/m³'}}, hovertemplate:'%{x} %{y}<br>%{z:.1f} µg/m³<extra></extra>', xgap:2, ygap:2}],
    {...LAYOUT, title:title('Monthly mean PM2.5 by year'), yaxis:{type:'category', autorange:'reversed'}}, CFG);

  // 3. PM2.5 vs temperature, coloured by season
  Plotly.react('gScatter', D.seasons.map(s => { const r=d.filter(x=>x.season===s); return {
      x:r.map(x=>x.temperature_2m), y:r.map(x=>x.pm25_mean), type:'scatter', mode:'markers', name:s,
      marker:{color:D.seasonColors[s], size:6, opacity:0.6},
      customdata:r.map(x=>[x.date, x.wind_speed_ms]),
      hovertemplate:'%{customdata[0]}<br>T %{x:.1f} °C<br>PM2.5 %{y:.1f} µg/m³<br>wind %{customdata[1]:.1f} m/s<extra>'+s+'</extra>'}; }),
    {...LAYOUT, title:title('Colder days are smoggier: PM2.5 vs temperature'), xaxis:{title:{text:'Daily mean temperature (°C)'}},
     yaxis:{title:{text:'PM2.5 (µg/m³)'}}, legend:{orientation:'h', y:-0.28},
     shapes:[{type:'line', xref:'paper', x0:0, x1:1, y0:D.who, y1:D.who, line:{color:'#e0201b',dash:'dash',width:1}}]}, CFG);

  // 4. Hourly profile by season
  const hr = D.hour.filter(keep);
  Plotly.react('gHour', D.seasons.map(s => { const ys=[...Array(24).keys()].map(h => {
      const r=hr.filter(x=>x.season===s&&x.hour===h), c=r.reduce((a,x)=>a+x.count,0);
      return c ? r.reduce((a,x)=>a+x.sum,0)/c : null; });
      return {x:[...Array(24).keys()], y:ys, type:'scatter', mode:'lines+markers', name:s,
        line:{color:D.seasonColors[s],width:2}, marker:{size:4},
        hovertemplate:'%{x}:00<br>%{y:.1f} µg/m³<extra>'+s+'</extra>'}; }),
    {...LAYOUT, title:title('Average PM2.5 by hour of day (local time)'), xaxis:{title:{text:'Hour'}, dtick:3},
     yaxis:{title:{text:'µg/m³'}}, legend:{orientation:'h', y:-0.28}}, CFG);

  // 5. PM2.5 by wind sector
  const sc = D.sector.filter(keep);
  const sv = D.sectors.map(s => { const r=sc.filter(x=>x.wind_sector===s), c=r.reduce((a,x)=>a+x.count,0);
      return [c ? r.reduce((a,x)=>a+x.sum,0)/c : null, c]; });
  Plotly.react('gWind', [{type:'barpolar', theta:D.sectors, r:sv.map(v=>v[0]), customdata:sv.map(v=>v[1]),
      marker:{color:sv.map(v=>v[0]), colorscale:'YlOrRd', reversescale:true, line:{color:'#fff',width:1}},
      hovertemplate:'Wind from %{theta}<br>mean PM2.5 %{r:.1f} µg/m³<br>%{customdata} hours<extra></extra>'}],
    {...LAYOUT, title:title('Mean hourly PM2.5 by wind direction (from)'),
     polar:{angularaxis:{direction:'clockwise', rotation:90}, radialaxis:{ticksuffix:''}}}, CFG);
}
['fYear','fSeason','fHeat','fMonth'].forEach(id => $(id).addEventListener('change', draw));
draw();
</script></body></html>"""

html = HTML.replace("__PLOTLY__", get_plotlyjs()).replace("__DATA__", json.dumps(data))
(OUT / "dashboard.html").write_text(html, encoding="utf-8")

# quick self-check
assert len(t_daily) == len(daily) and t_daily["AQI-style category"].ne("nan").all()
print("daily rows", len(t_daily), "| hourly rows", len(t_hourly),
      "| html KB", (OUT / "dashboard.html").stat().st_size // 1024)
print("Full period KPIs: mean %.1f, %% days > WHO %.0f%%, worst %.1f on %s, days %d" % (
    daily.pm25_mean.mean(), 100 * (daily.pm25_mean > WHO_24H).mean(),
    daily.pm25_mean.max(), daily.loc[daily.pm25_mean.idxmax(), "date_local"].date(), len(daily)))
