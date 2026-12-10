const map = L.map('map').setView([39.14, -77.2], 10);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
  maxZoom: 18, attribution: '&copy; OpenStreetMap contributors',
  referrerPolicy: 'strict-origin-when-cross-origin' })   // OSM tiles require a Referer
  .addTo(map);

const colors = ['#fecc5c', '#fd8d3c', '#f03b20', '#bd0026'];   // light to dark = fewer to more
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// Color classes come from each layer's own quartiles, so both layers use all four colors.
function quartiles(values) {
  const s = [...values].sort((a, b) => a - b);
  return [0.25, 0.5, 0.75].map(q => s[Math.floor(q * (s.length - 1))]);
}
const colorFor = (v, breaks) => colors[breaks.filter(b => v > b).length];

// Plain-language wording for the popups
const WHAT = { injury: 'crashes that injured or killed someone',
               pedbike: 'crashes involving a pedestrian or cyclist' };
const PHRASES = { 'Darkness': 'in the dark', 'Rain or snow': 'in rain or snow',
  'Wet or icy road': 'on wet or icy roads', 'Weekday rush hour': 'during weekday rush hours',
  'Weekend': 'on weekends', 'Rear-end': 'as rear-end collisions',
  'Turning or angle': 'while turning or at an angle', 'Pedestrian or bike': 'with a pedestrian or cyclist involved' };

function plainFactor(f) {                       // "Darkness: 2.1× the county rate" -> "in the dark (2.1 times the county average)"
  const m = f.match(/^(.*): ([\d.]+)/);
  return m ? `${PHRASES[m[1]] || m[1]} (${m[2]} times the county average)` : f;
}

function popup(p, layer) {
  const [twoAgo, oneAgo, last] = p.trend;
  const row = (label, n) => `<tr><td>${label}</td><td style="text-align:right;padding-left:14px"><b>${n}</b></td></tr>`;
  return `<b>${esc(p.roads || 'Unnamed roads')}</b><br>` +
    `About <b>${Math.round(p.per_year)}</b> ${WHAT[layer]} each year ` +
    `(${p.crashes} in the last 3 years${p.fatal ? `, including ${p.fatal} fatal` : ''}).` +
    `<table style="margin:6px 0">${row('Last 12 months', last)}${row('Year before that', oneAgo)}` +
    `${row('Two years before that', twoAgo)}</table>` +
    (p.rising ? '<div class="rising" style="display:inline-block;font-size:12px;padding:2px 6px;margin-bottom:6px">' +
                'Getting worse: the last 12 months are well above normal for this spot</div><br>' : '') +
    (p.factors.length
      ? '<b>Compared with the rest of the county, crashes here happen more often:</b>' +
        '<ul style="margin:4px 0;padding-left:18px">' + p.factors.map(f => `<li>${esc(plainFactor(f))}</li>`).join('') + '</ul>'
      : 'Crashes here happen in about the same conditions as in the rest of the county.');
}

async function load(name) {
  const data = await (await fetch(`data/clusters_${name}.geojson`)).json();
  const breaks = quartiles(data.features.map(f => f.properties.per_year));
  const layer = L.geoJSON(data, {
    style: f => ({ fillColor: colorFor(f.properties.per_year, breaks), fillOpacity: 0.8,
      color: f.properties.rising ? '#54278f' : '#333', weight: f.properties.rising ? 3 : 1.5,
      dashArray: f.properties.rising ? '6 4' : null }),
    onEachFeature: (f, l) => l.bindPopup(popup(f.properties, name), { maxWidth: 320 })
  });
  layer.breaks = breaks;
  return layer;
}

function fillList(group) {
  const ol = document.getElementById('list');
  ol.innerHTML = '';
  group.getLayers()
    .sort((a, b) => b.feature.properties.per_year - a.feature.properties.per_year)
    .slice(0, 50)
    .forEach(l => {
      const p = l.feature.properties, li = document.createElement('li');
      li.textContent = `${p.roads || 'Unnamed roads'}— about ${Math.round(p.per_year)} a year${p.rising ? ' (getting worse)' : ''}`;
      li.onclick = () => { map.fitBounds(l.getBounds(), { maxZoom: 17 }); l.openPopup(); };
      ol.appendChild(li);
    });
}

const legend = L.control({ position: 'bottomright' });
legend.onAdd = () => (legend.div = L.DomUtil.create('div', 'legend'));
legend.addTo(map);
function drawLegend(layer) {
  const b = layer.breaks;
  const labels = [`up to ${b[0]}`, `${b[0]}–${b[1]}`, `${b[1]}–${b[2]}`, `over ${b[2]}`];
  legend.div.innerHTML = '<b>Crashes per year</b><br>' +
    colors.map((c, i) => `<i style="background:${c}"></i>${labels[i]}`).join('<br>') +
    '<br><i style="background:transparent;border:2px dashed #54278f"></i>Getting worse';
}

Promise.all([load('injury'), load('pedbike')]).then(([inj, ped]) => {
  inj.addTo(map);
  L.control.layers({ 'Injury & fatal crashes': inj, 'Pedestrian & bike crashes': ped },
                   null, { collapsed: false, position: 'topright' }).addTo(map);
  map.on('baselayerchange', e => { fillList(e.layer); drawLegend(e.layer); });
  fillList(inj);
  drawLegend(inj);
});

fetch('data/meta.json').then(r => r.json()).then(m => {
  document.getElementById('data-date').textContent =
    `Crash data ${m.data_from} to ${m.data_to} · processed ${m.run.slice(0, 10)}`;
});

const about = document.getElementById('about');
document.getElementById('about-btn').onclick = () => about.showModal();
document.getElementById('about-close').onclick = () => about.close();