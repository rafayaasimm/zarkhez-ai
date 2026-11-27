import { Bar, CartesianGrid, ComposedChart, Legend, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

const DAY_UR = ["اتوار", "پیر", "منگل", "بدھ", "جمعرات", "جمعہ", "ہفتہ"];
const DAY_EN = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

function dayOf(date) {
  // date is "YYYY-MM-DD" (Pakistan time); parse as a plain calendar day.
  const [y, m, d] = date.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d)).getUTCDay();
}

/** X-axis label: weekday + max wind for that day. */
function DayTick({ x, y, payload, data }) {
  const row = data[payload.index] || {};
  const windy = row.wind >= 15;
  return (
    <g transform={`translate(${x},${y})`}>
      <text dy={12} textAnchor="middle" className="tick-day">{row.day}</text>
      <text dy={26} textAnchor="middle" className={windy ? "tick-wind windy" : "tick-wind"}>
        💨{Math.round(row.wind)}
      </text>
    </g>
  );
}

/** 7-day chart: rain bars, crop water use line, wind under each day. */
export default function WeatherChart({ water }) {
  if (!water || !water.days || !water.days.length) return null;
  const data = water.days.map((d) => {
    const wd = dayOf(d.date);
    return {
      day: DAY_EN[wd],
      dayUr: DAY_UR[wd],
      date: d.date,
      rain: d.rain_mm,
      use: d.crop_use_mm,
      wind: d.wind_max_kmh,
      prob: d.rain_prob,
      tmax: d.tmax_c,
    };
  });

  return (
    <section className="card weather">
      <h2 className="card-title">
        <span className="ur">اگلے 7 دن کا موسم</span> <small>7-day weather</small>
      </h2>
      <div className="stats">
        <div>
          <b>{water.rain_7d_mm} mm</b>
          <span className="ur">بارش</span>
          <small>rain, 7 days</small>
        </div>
        <div>
          <b>{water.crop_use_7d_mm} mm</b>
          <span className="ur">فصل کا پانی</span>
          <small>crop water use</small>
        </div>
        <div>
          <b>{water.kc}</b>
          <span className="ur">Kc</span>
          <small>{water.stage}</small>
        </div>
      </div>
      <div className="chart-box">
        <ResponsiveContainer width="100%" height={220}>
          <ComposedChart data={data} margin={{ top: 8, right: 4, left: -18, bottom: 18 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="var(--grid)" />
            <XAxis dataKey="day" interval={0} tickLine={false} tick={<DayTick data={data} />} height={34} />
            <YAxis tickLine={false} axisLine={false} fontSize={11} unit="" allowDecimals />
            <Tooltip
              formatter={(v, name) => [`${v} mm`, name]}
              labelFormatter={(_, p) => (p && p[0] ? `${p[0].payload.dayUr} · ${p[0].payload.date} · wind ${p[0].payload.wind} km/h · rain chance ${p[0].payload.prob}%` : "")}
            />
            <Legend verticalAlign="top" height={24} iconSize={10} wrapperStyle={{ fontSize: 12 }} />
            <Bar dataKey="rain" name="Rain (mm)" fill="var(--rain)" radius={[3, 3, 0, 0]} maxBarSize={26} />
            <Line dataKey="use" name="Crop water (mm)" stroke="var(--crop)" strokeWidth={2.5} dot={{ r: 3 }} type="monotone" />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
      <p className="muted small">
        {water.reason_en} <span className="src">Source: {water.source}</span>
      </p>
    </section>
  );
}
