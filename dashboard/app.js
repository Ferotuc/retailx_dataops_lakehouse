const data = window.RETAILX_DASHBOARD_DATA;

const money = new Intl.NumberFormat("es-GT", {
  style: "currency",
  currency: "GTQ",
  maximumFractionDigits: 0,
});
const number = new Intl.NumberFormat("es-GT");
const compact = new Intl.NumberFormat("es-GT", {
  notation: "compact",
  maximumFractionDigits: 1,
});

const colors = ["#18d7b0", "#39a6ff", "#ffba49", "#b987ff", "#63d471", "#ff5964"];

function formatMoney(value) {
  return money.format(Number(value));
}

function formatCompactMoney(value) {
  return money.format(Number(value)).replace(/\d[\d,.]*/, compact.format(Number(value)));
}

function renderKpis() {
  const k = data.kpis;
  const items = [
    ["Transacciones", number.format(k.total_transacciones)],
    ["Ingresos", formatCompactMoney(k.ingresos_totales)],
    ["Ticket promedio", formatMoney(k.ticket_promedio)],
    ["Clientes unicos", number.format(k.clientes_unicos)],
    ["Productos", number.format(k.productos_unicos)],
    ["Formatos", number.format(k.formatos_ingestados)],
  ];

  document.getElementById("kpiGrid").innerHTML = items
    .map(([label, value], index) => `
      <div class="kpi-card" style="border-top: 3px solid ${colors[index % colors.length]}">
        <span>${label}</span>
        <strong>${value}</strong>
      </div>
    `)
    .join("");
}

function renderLineChart() {
  const svg = document.getElementById("monthlyLine");
  const rows = data.ventas_por_mes;
  const values = rows.map((row) => Number(row.total_vendido));
  const max = Math.max(...values);
  const min = Math.min(...values);
  const width = 900;
  const height = 280;
  const padX = 46;
  const padY = 34;
  const chartW = width - padX * 2;
  const chartH = height - padY * 2;

  const points = values.map((value, index) => {
    const x = padX + (index / (values.length - 1)) * chartW;
    const y = padY + (1 - (value - min) / (max - min || 1)) * chartH;
    return [x, y, value, rows[index]];
  });

  const path = points.map(([x, y], index) => `${index === 0 ? "M" : "L"} ${x} ${y}`).join(" ");
  const area = `${path} L ${padX + chartW} ${height - padY} L ${padX} ${height - padY} Z`;
  const peak = points.reduce((best, point) => (point[2] > best[2] ? point : best), points[0]);
  document.getElementById("monthPeak").textContent = `Pico: ${peak[3].anio}-${String(peak[3].mes).padStart(2, "0")}`;

  svg.innerHTML = `
    <defs>
      <linearGradient id="lineFill" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#18d7b0" stop-opacity="0.45"/>
        <stop offset="100%" stop-color="#18d7b0" stop-opacity="0"/>
      </linearGradient>
    </defs>
    <line x1="${padX}" y1="${height - padY}" x2="${width - padX}" y2="${height - padY}" stroke="#30353d"/>
    <line x1="${padX}" y1="${padY}" x2="${padX}" y2="${height - padY}" stroke="#30353d"/>
    <path d="${area}" fill="url(#lineFill)"></path>
    <path d="${path}" fill="none" stroke="#18d7b0" stroke-width="4" stroke-linecap="round"></path>
    ${points.map(([x, y, value, row], index) => `
      <g>
        <circle cx="${x}" cy="${y}" r="${index === points.indexOf(peak) ? 7 : 4}" fill="${index === points.indexOf(peak) ? "#ffba49" : "#39a6ff"}"/>
        ${index % 2 === 0 ? `<text x="${x}" y="${height - 9}" text-anchor="middle" fill="#9ea8b6" font-size="12">${row.mes}/${String(row.anio).slice(2)}</text>` : ""}
        <title>${row.anio}-${row.mes}: ${formatMoney(value)}</title>
      </g>
    `).join("")}
  `;
}

function renderBars(id, rows, labelKey, valueKey, formatter = formatMoney) {
  const max = Math.max(...rows.map((row) => Number(row[valueKey])));
  document.getElementById(id).innerHTML = rows.map((row, index) => {
    const value = Number(row[valueKey]);
    const pct = Math.max(4, (value / max) * 100);
    return `
      <div class="bar-row">
        <div class="bar-meta">
          <span>${row[labelKey]}</span>
          <strong>${formatter(value)}</strong>
        </div>
        <div class="bar-track">
          <div class="bar-fill" style="width:${pct}%; background: linear-gradient(90deg, ${colors[index % colors.length]}, ${colors[(index + 1) % colors.length]})"></div>
        </div>
      </div>
    `;
  }).join("");
}

function renderPareto() {
  const p = data.pareto_clientes_80;
  const pct = Number(p.porcentaje_clientes);
  const radius = 82;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - pct / 100);
  document.getElementById("paretoClients").textContent = number.format(p.clientes_para_80_pct_ingreso);
  document.getElementById("paretoDonut").innerHTML = `
    <circle cx="110" cy="110" r="${radius}" fill="none" stroke="#30353d" stroke-width="22"/>
    <circle cx="110" cy="110" r="${radius}" fill="none" stroke="#ffba49" stroke-width="22"
      stroke-linecap="round" stroke-dasharray="${circumference}" stroke-dashoffset="${offset}"
      transform="rotate(-90 110 110)"/>
    <text x="110" y="104" text-anchor="middle" fill="#f4f7fb" font-size="36" font-weight="700">${pct}%</text>
    <text x="110" y="132" text-anchor="middle" fill="#9ea8b6" font-size="14">clientes</text>
  `;
}

function renderRoutes() {
  document.getElementById("routeBoard").innerHTML = data.streaming_kpis.map((row, index) => `
    <div class="route-card" style="border-top: 3px solid ${colors[index % colors.length]}">
      <strong>${row.ruta}</strong>
      <div class="route-stats">
        <div><span>Camiones</span><b>${number.format(row.camiones_activos)}</b></div>
        <div><span>Toneladas</span><b>${number.format(row.toneladas_transportadas)}</b></div>
        <div><span>Velocidad</span><b>${number.format(row.velocidad_promedio)} km/h</b></div>
        <div><span>Eficiencia</span><b>${row.eficiencia_flota_pct}%</b></div>
      </div>
    </div>
  `).join("");
}

function renderTopSales() {
  document.getElementById("topSalesRows").innerHTML = data.top_10_ventas.map((row) => `
    <tr>
      <td>${row.id_venta}</td>
      <td>${row.fecha}</td>
      <td>${row.id_cliente}</td>
      <td>${row.producto}</td>
      <td>${row.fuente_origen}</td>
      <td>${formatMoney(row.total_venta)}</td>
    </tr>
  `).join("");
}

function cycleEvents() {
  const card = document.getElementById("eventCard");
  let index = 0;
  const draw = () => {
    const event = data.streaming_events[index % data.streaming_events.length];
    card.innerHTML = `
      <div class="event-row"><span>Camion</span><strong>${event.camion_id}</strong></div>
      <div class="event-row"><span>Ruta</span><strong>${event.ruta}</strong></div>
      <div class="event-row"><span>Coordenadas</span><strong>${event.lat}, ${event.lon}</strong></div>
      <div class="event-row"><span>Velocidad</span><strong>${event.velocidad_kmh} km/h</strong></div>
      <div class="event-row"><span>Estado</span><strong style="color:${event.estado === "normal" ? "#63d471" : "#ff5964"}">${event.estado}</strong></div>
    `;
    index += 1;
  };
  draw();
  window.setInterval(draw, 2200);
}

function init() {
  renderKpis();
  renderLineChart();
  renderBars("sourceBars", data.ventas_por_fuente, "fuente_origen", "total_vendido");
  renderBars("categoryBars", data.ventas_por_categoria, "categoria", "total_vendido");
  renderPareto();
  renderRoutes();
  renderTopSales();
  cycleEvents();
}

init();
