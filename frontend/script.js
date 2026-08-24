/* =========================================================
   FORTYGUARD — HEAT GUARDIAN
   frontend/script.js
   ========================================================= */


/* =========================================================
   THERMAL GAUGE
   ========================================================= */


function animateGauge(targetTemp, maxTemp) {
  var circumference = 314;

  var fill = document.getElementById('gaugeFill');
  var valEl = document.getElementById('gaugeVal');

  var pct = Math.min(targetTemp / maxTemp, 1);
  var offset = circumference - (circumference * pct);

  requestAnimationFrame(function () {
    fill.style.strokeDashoffset = offset;
  });

  var current = 0;
  var duration = 1500;
  var steps = 40;
  var stepTime = duration / steps;
  var inc = targetTemp / steps;

  var timer = setInterval(function () {
    current += inc;

    if (current >= targetTemp) {
      current = targetTemp;
      clearInterval(timer);
    }

    valEl.textContent = Math.round(current) + '°';

  }, stepTime);
}


/* =========================================================
   INITIALIZE GAUGE
   ========================================================= */

window.addEventListener('DOMContentLoaded', function () {
  animateGauge(49, 60);
});

/* =========================================================
   BACKEND API
   ========================================================= */

var API_BASE_URL = 'http://127.0.0.1:8000';


async function evaluateRouteWithBackend() {

  var payload = {
    route_id: 'route-4',
    environmental_data: {
      temperature_c: 39,
      feels_like_c: 44,
      humidity: 72,
      wind_speed_kmh: 8
    }
  };


  try {

    var response = await fetch(
      API_BASE_URL + '/api/evaluate',
      {
        method: 'POST',

        headers: {
          'Content-Type': 'application/json'
        },

        body: JSON.stringify(payload)
      }
    );


    if (!response.ok) {
      throw new Error(
        'Backend returned HTTP ' + response.status
      );
    }


    var result = await response.json();

    console.log('ThermooGuard backend response:', result);

    return result;

  } catch (error) {

    console.error(
      'Unable to connect to ThermooGuard backend:',
      error
    );

    return null;
  }
}

/* =========================================================
   TAB NAVIGATION
   ========================================================= */

document.querySelectorAll('.tab').forEach(function (tab) {

  tab.addEventListener('click', function () {

    document
      .querySelectorAll('.tab')
      .forEach(function (t) {
        t.classList.remove('active');
      });

    document
      .querySelectorAll('.view')
      .forEach(function (v) {
        v.classList.remove('active');
      });

    tab.classList.add('active');

    document
      .getElementById(tab.dataset.view)
      .classList.add('active');

  });

});


/* =========================================================
   THERMAL SWEEP
   ========================================================= */

var sweepSteps = [
  {
    t: '09:14:02',
    text: 'Scanning Zone 7 (Sector: Concrete Valley)...'
  },

  {
    t: '09:14:04',
    text: 'Heat pocket detected — 49°C surface temp (threshold: 41°C)',
    auto: true
  },

  {
    t: '09:14:05',
    text: 'Cross-referencing active worker routes in radius...'
  },

  {
    t: '09:14:06',
    text: '3 workers found on Route 4, approaching Zone 7',
    auto: true
  },

  {
    t: '09:14:07',
    text: 'Computing alternate shaded path via FortyGuard heatmap...'
  },

  {
    t: '09:14:09',
    text: 'Alert dispatched to City Manager (auto)',
    auto: true
  },

  {
    t: '09:14:10',
    text: 'Rerouted 3 workers to shaded path — 10°C cooler, +4 min walk',
    auto: true
  },

  {
    t: '09:14:10',
    text: 'Route pushed to worker devices. No manual approval required.',
    auto: true
  }
];


async function runSweep() {

  var btn = document.getElementById('sweepBtn');
  var box = document.getElementById('logBox');
  var scanBox = document.getElementById('logScanBox');

  btn.disabled = true;

  box.innerHTML = '';

  scanBox.classList.add('scanning');


  /* =======================================================
     CONNECT TO BACKEND
     ======================================================= */

  var backendResult = await evaluateRouteWithBackend();


  /* =======================================================
     SHOW BACKEND RESULT
     ======================================================= */

  if (backendResult) {

    var backendLine = document.createElement('div');

    backendLine.className = 'log-line auto';

    backendLine.innerHTML =
      '<span class="ts">LIVE</span> — ' +
      'Brain decision: ' +
      backendResult.risk_level.toUpperCase() +
      ' (' +
      backendResult.score +
      '/100)';

    box.appendChild(backendLine);


    var reasonLine = document.createElement('div');

    reasonLine.className = 'log-line';

    reasonLine.innerHTML =
      '<span class="ts">LIVE</span> — ' +
      backendResult.reason;

    box.appendChild(reasonLine);


    box.scrollTop = box.scrollHeight;
  }


  /* =======================================================
     EXISTING THERMAL SWEEP
     ======================================================= */

  sweepSteps.forEach(function (step, i) {

    setTimeout(function () {

      var line = document.createElement('div');

      line.className =
        'log-line' +
        (step.auto ? ' auto' : '');

      line.innerHTML =
        '<span class="ts">' +
        step.t +
        '</span> — ' +
        step.text;

      box.appendChild(line);

      box.scrollTop = box.scrollHeight;


      if (i === sweepSteps.length - 1) {

        var cursor = document.createElement('span');

        cursor.className = 'cursor';

        line.appendChild(cursor);

        btn.disabled = false;

        scanBox.classList.remove('scanning');

      }

    }, i * 550);

  });
}


/* =========================================================
   PROACTIVE WORKER MESSAGE
   ========================================================= */

function pushMessage() {

  var win = document.getElementById('chatWindow');
  var btn = document.getElementById('pushBtn');

  btn.disabled = true;


  var msg = document.createElement('div');

  msg.className =
    'msg agent proactive';

  msg.innerHTML =
    '<div class="msg-tag">' +
    'Heat Guardian · sent automatically' +
    '</div>' +
    '⚠ Heat pocket detected on your route ' +
    '(49°C, Zone 7). Rerouting you now to a shaded path ' +
    '— 10°C cooler. No action needed.';


  win.appendChild(msg);


  setTimeout(function () {
    btn.disabled = false;
  }, 300);
}


/* =========================================================
   THERMAL MAP INFORMATION
   ========================================================= */

function showMapInfo(which) {

  var popup = document.getElementById('mapPopup');


  var info = {

    heat: {
      cls: 'danger',
      title: 'Zone 7 — Concrete Valley',
      desc:
        '49°C surface temp, above the 41°C safety threshold. ' +
        'Agent flagged this zone and rerouted all active workers automatically.'
    },

    shade: {
      cls: 'safe',
      title: 'Shaded Path — Agent Pick',
      desc:
        '10°C cooler than the direct route. Tree-lined, chosen automatically ' +
        'by the agent as the safe alternative.'
    },

    start: {
      cls: '',
      title: 'Route Start Point',
      desc:
        "Worker check-in location for this morning's shift on Route 4."
    },

    site: {
      cls: '',
      title: 'Site B — Destination',
      desc:
        'Delivery / work endpoint. Both routes shown lead here.'
    }

  };


  var d = info[which];

  popup.className =
    'map-popup show ' +
    d.cls;

  popup.innerHTML =
    '<div class="p-title">' +
    d.title +
    '</div>' +

    '<div class="p-desc">' +
    d.desc +
    '</div>';
}


/* =========================================================
   ROUTE TOGGLE
   ========================================================= */

function showRoute(which) {

  document.getElementById('routeOrig').style.display =
    which === 'orig'
      ? 'block'
      : 'none';


  document.getElementById('routeReroute').style.display =
    which === 'reroute'
      ? 'block'
      : 'none';


  document
    .getElementById('btnOrig')
    .classList
    .toggle(
      'active',
      which === 'orig'
    );


  document
    .getElementById('btnReroute')
    .classList
    .toggle(
      'active',
      which === 'reroute'
    );


  document.getElementById('mapPitch').innerHTML =
    which === 'orig'

      ? 'Dashed orange route <b>crosses directly through the 49°C heat pocket</b> — flagged unsafe by the agent.'

      : 'Agent-picked route <b>avoids Zone 7 entirely</b> — 10°C cooler, only 4 minutes longer, chosen with zero human input.';
}