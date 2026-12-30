'use strict';
// Demonstration data only. Replace with data from the Python backend.
const data = {
  users: 12,
  watch: [],
    
  alerts: [
    {id:'A-001', record:'W001', date:'2026-12-12', time:'15:24', camera:'CAM-01', score:92.5, status:'Pending', ack:false},
    {id:'A-002', record:'W003', date:'2026-12-12', time:'13:15', camera:'CAM-01', score:84.1, status:'Verified', ack:true},
    {id:'A-003', record:'W002', date:'2026-12-11', time:'19:32', camera:'CAM-01', score:73.8, status:'Rejected', ack:true}
  ],
  logs: [
    ['L-001','demo_user','Logged in','2026-12-12','15:20','Success'],
    ['L-002','demo_user','Added watchlist record','2026-12-12','14:45','Success'],
    ['L-003','demo_user','Viewed alert history','2026-12-12','13:30','Info']
  ]
};

const $ = s => document.querySelector(s);
const $$ = s => document.querySelectorAll(s);
const esc = v => String(v).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const badge = s => `<span class="badge ${s}">${s}</span>`;
const icon = '<svg><use href="#i-person"/></svg>';
const button = (label, act, id, cls='') => `<button type="button" class="btn small ${cls}" data-act="${act}" data-id="${id}">${label}</button>`;
const photo = (r, cls) => r && r.photo ? `<img class="${cls}" src="${r.photo}" alt="Photo of ${esc(r.name)}">` : `<svg class="${cls}" role="img" aria-label="No photo"><use href="#i-person"/></svg>`;
const person = id => data.watch.find(r => r.id === id);
const nameOf = id => person(id)?.name || 'Record deleted';

// Connect JavaScript with the Python backend.
let backend = null;

if (typeof QWebChannel !== 'undefined' && typeof qt !== 'undefined') {
  new QWebChannel(qt.webChannelTransport, channel => {
    backend = channel.objects.backend;
    console.log('Python backend connected successfully.');
  });
}

function emit(name, detail = {}) {
  document.dispatchEvent(new CustomEvent('app:' + name, {detail}));
}

let user = 'demo_user', monitoring = false, editing = null, current = 'A-001', newPhoto = '', nextId = 4, timer;

const pages = [['dashboard','Dashboard'],['live','Live Monitoring'],['register-record','Watchlist Registration'],['watchlist','Watchlist Management'],['history','Alert History'],['activity','Activity Log'],['settings','Settings']];
$('#nav').innerHTML = pages.map(([id, label]) => `<button data-go="${id}">${label}</button>`).join('') + '<button id="logout">Logout</button>';

function toast(message) {
  $('#toast').textContent = message;
  $('#toast').classList.add('show');
  clearTimeout(timer);
  timer = setTimeout(() => $('#toast').classList.remove('show'), 3000);
}

function log(text) {
  const now = new Date(), pad = n => String(n).padStart(2, '0');
  data.logs.unshift([`L-${String(data.logs.length + 1).padStart(3,'0')}`, user, text,
    `${now.getFullYear()}-${pad(now.getMonth()+1)}-${pad(now.getDate())}`, `${pad(now.getHours())}:${pad(now.getMinutes())}`, 'Success']);
}
function loadWatchlist(callback) {
  if (!backend) {
    console.error('Backend is not connected.');
    toast('Backend is not connected.');
    return;
  }

  backend.getWatchlist(response => {
    try {
      const records = JSON.parse(response);

      data.watch = records.map(r => ({
        id: r.id,
        name: r.full_name,
        details: r.description || '',
        photo: r.reference_image_path || ''
      }));

      render();

      if (callback) callback();

    } catch (error) {
      console.error('Watchlist loading failed:', error);
      toast('Unable to load watchlist.');
    }
  });
}
function go(id) {
  const auth = id === 'login' || id === 'register';
  $('#shell').hidden = $('#userChip').hidden = auth;
  $$('.screen').forEach(s => s.hidden = s.id !== id);
  $$('.error').forEach(e => e.textContent = '');
  $$('#nav [data-go]').forEach(b => {
    const active = b.dataset.go === (id === 'verify' ? 'history' : id);
    active ? b.setAttribute('aria-current','page') : b.removeAttribute('aria-current');
  });

  if (id === 'register-record') fillRecord();
  if (id === 'watchlist') loadWatchlist();

  render();
}

function rows(target, html, cols) {
  $(target).innerHTML = html || `<tr><td colspan="${cols}">No matching records. Try another search or filter.</td></tr>`;
}

function render() {
  const pending = data.alerts.filter(a => a.status === 'Pending').length;
  $('#stats').innerHTML = [['Total Users',data.users],['Watchlist Records',data.watch.length],['Potential Matches',pending],['Active Cameras',0]]
    .map(([k,v]) => `<div class="card stat">${k}<strong>${v}</strong></div>`).join('');
  $('#recent').innerHTML = data.alerts.slice(0,3).map(a => `<div class="row"><span>${a.id}: potential match<br><small class="muted">${a.date}, ${a.time}</small></span>${button('Open alert','alert',a.id)}</div>`).join('');
  $$('.monState').forEach(e => e.textContent = monitoring ? 'Requested (demo)' : 'Stopped');
  $('.status').classList.toggle('on', monitoring);
  $('#start').disabled = monitoring;
  $('#stop').disabled = !monitoring;
  function loadWatchlist(callback) {
  if (!backend) {
    console.error('Backend is not connected.');
    toast('Backend is not connected.');
    return;
  }

  backend.getWatchlist(response => {
    const records = JSON.parse(response);

    data.watch = records.map(r => ({
      id: r.id,
      name: r.full_name,
      details: r.description || '',
      photo: r.reference_image_path || ''
    }));

    render();

    if (callback) callback();
  });
}
  const q = $('#watchSearch').value.toLowerCase();
  rows('#watchRows', data.watch.filter(r => (r.id + ' ' + r.name).toLowerCase().includes(q)).map(r =>
    `<tr><td>${r.id}<td>${esc(r.name)}<td>${photo(r,'thumb')}<td>${button('View','view',r.id)}${button('Edit','edit',r.id)}${button('Delete','delete',r.id,'primary')}</tr>`).join(''), 4);

  const aq = $('#alertSearch').value.toLowerCase(), day = $('#alertDate').value;
  rows('#alertRows', data.alerts.filter(a => (!day || a.date === day) && [a.id,a.record,a.camera,a.status].join(' ').toLowerCase().includes(aq)).map(a =>
    `<tr><td>${a.id}<td>${a.record}<td>${a.date}, ${a.time}<td>${a.camera}<td>${badge(a.status)}<td>${button('View','verify',a.id)}</tr>`).join(''), 6);

  const lq = $('#logSearch').value.toLowerCase();
  rows('#logRows', data.logs.filter(l => l.join(' ').toLowerCase().includes(lq)).map(l =>
    `<tr>${l.slice(0,5).map(c => `<td>${esc(c)}`).join('')}<td>${badge(l[5])}</tr>`).join(''), 6);
}

// Reusable dialog for details, confirmations and alerts.
function modal(title, body, ok, onOk, cls = '') {
  const m = $('#modal');
  m.className = cls;
  m.innerHTML = `<h2>${title}</h2>${body}<div class="actions">${ok ? `<button class="btn primary" id="ok">${ok}</button>` : ''}<button class="btn" id="close">Close</button></div>`;
  $('#close').onclick = () => m.close();
  if (ok) $('#ok').onclick = () => { m.close(); onOk(); };
  m.showModal();
}

const facts = list => list.map(([k,v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join('');

function openAlert(id) {
  const a = data.alerts.find(x => x.id === id);
  const audio = !$('[name=audio]').checked ? 'Audio alerts disabled' : a.ack ? 'Alert acknowledged' : 'Audible alert pending backend';
  modal('Potential Match Alert', `<div class="preview">${icon}</div><p class="note">Captured face placeholder</p><dl class="facts">${facts([['Alert ID',a.id],['Matched record',a.record],["Person's name",nameOf(a.record)],['Similarity score',a.score + '%'],['Camera ID',a.camera],['Date and time',`${a.date}, ${a.time}`],['Audio status',audio]])}</dl><p class="note">A similarity score does not prove identity or criminality.</p>`,
    a.ack ? '' : 'Acknowledge', () => { a.ack = true; log('Acknowledged alert ' + a.id); emit('acknowledge', {id:a.id}); render(); toast('Alert acknowledged. Verification is still separate.'); }, 'alert');
}

function openVerify(id) {
  current = id;
  const a = data.alerts.find(x => x.id === id);
  $('#refPhoto').innerHTML = photo(person(a.record), '');
  $('#matchFacts').innerHTML = facts([['Alert ID',a.id],['Record ID',a.record],['Name',nameOf(a.record)],['Similarity score',a.score + '%'],['Detection',`${a.camera}, ${a.date} ${a.time}`],['Status',a.status]]);
  $('#remarks').value = a.remarks || '';
  $('#remarks').disabled = a.status !== 'Pending';
  $$('[data-decide]').forEach(b => b.disabled = a.status !== 'Pending');
  go('verify');
}

function decide(status) {
  const remarks = $('#remarks').value.trim();
  if (status === 'Rejected' && !remarks) { $('#verifyError').textContent = 'Add a remark explaining the rejection.'; return; }
  modal(status === 'Verified' ? 'Verify this match?' : 'Reject this match?', `<p>Alert ${current} will be marked ${status} in this demo.</p>`, 'Confirm', () => {
    Object.assign(data.alerts.find(a => a.id === current), {status, remarks});
    log(`${status} alert ${current}`);
    emit('decision', {id:current, status, remarks});
    openVerify(current);
    toast('Alert marked ' + status);
  });
}

function fillRecord() {
  const f = $('#recordForm');
  const r = editing && person(editing);

  f.reset();

  newPhoto = r ? r.photo : '';

  f.elements.id.value = r ? r.id : '';
  f.elements.name.value = r ? r.name : '';
  f.elements.details.value = r ? r.details : '';

  $('#recordTitle').textContent =
    r ? 'Edit Watchlist Record' : 'Watchlist Registration';

  $('#preview').innerHTML = photo(r, '');
}
$('#photo').onchange = e => {
  const file = e.target.files[0], form = $('#recordForm'), error = form.querySelector('.error');
  if (!file) return;
  if (!file.type.startsWith('image/') || file.size > 5 * 1024 * 1024) { e.target.value = ''; error.textContent = 'Choose an image file under 5 MB.'; return; }
  const reader = new FileReader();
  reader.onload = () => { newPhoto = reader.result; error.textContent = ''; $('#preview').innerHTML = `<img src="${newPhoto}" alt="Selected photo preview">`; };
  reader.readAsDataURL(file);
};

function onSubmit(selector, handler) {
  $(selector).addEventListener('submit', e => { e.preventDefault(); handler(e.target, Object.fromEntries(new FormData(e.target))); });
}
const fail = (form, message) => form.querySelector('.error').textContent = message;

// Login using the SQLite database.
onSubmit('#loginForm', (f, v) => {

  if (!v.userId.trim() || !v.password) {
    return fail(f, 'Enter your User ID and password.');
  }

  if (!backend) {
    return fail(f, 'Backend is not ready. Please try again.');
  }

  const submitButton = f.querySelector('[type="submit"]');
  if (submitButton) submitButton.disabled = true;

  backend.loginUser(v.userId.trim(), v.password, response => {

    if (submitButton) submitButton.disabled = false;

    const result = JSON.parse(response);

    if (!result.success) {
      return fail(f, result.message);
    }

    user = result.user_id;
    $('#userChip').textContent = result.full_name;

    f.reset();
    log('Logged in successfully');

    go($('[name=startDashboard]').checked ? 'dashboard' : 'live');

    toast('Login successful.');
  });
});


// Register using the SQLite database.
onSubmit('#registerForm', (f, v) => {

  const fullName = v.fullName || v.name || '';

  if (!fullName.trim() || !v.email.trim() ||
      !v.userId.trim() || !v.password || !v.confirm) {
    return fail(f, 'Fill in every field.');
  }

  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.email)) {
    return fail(f, 'Enter a valid email address.');
  }

  if (v.password !== v.confirm) {
    return fail(f, 'Passwords do not match.');
  }

  if (!backend) {
    return fail(f, 'Backend is not ready. Please try again.');
  }

  const submitButton = f.querySelector('[type="submit"]');
  if (submitButton) submitButton.disabled = true;

  backend.registerUser(
    fullName.trim(),
    v.email.trim(),
    v.userId.trim(),
    v.password,
    response => {

      if (submitButton) submitButton.disabled = false;

      const result = JSON.parse(response);

      if (!result.success) {
        return fail(f, result.message);
      }

      f.reset();
      go('login');
      toast('Registration successful. Please log in.');
    }
  );
});

onSubmit('#recordForm', (f, v) => {

  if (!v.name.trim() || !v.details.trim())
    return fail(f, 'Enter the name and additional details.');

  if (!newPhoto)
    return fail(f, 'Select a photo.');

  if (!v.consent)
    return fail(f, 'Confirm consent before saving.');

  if (!backend)
    return fail(f, 'Backend is not connected.');

  const submitButton = f.querySelector('[type="submit"]');
  if (submitButton) submitButton.disabled = true;

  const finish = () => {
    if (submitButton) submitButton.disabled = false;
  };

  if (editing) {

    backend.updateWatchlistRecord(
      editing,
      v.name.trim(),
      newPhoto,
      v.details.trim(),
      success => {

        finish();

        if (!success)
          return fail(f, 'Unable to update record.');

        log('Updated watchlist record ' + editing);
        editing = null;

        loadWatchlist(() => {
          go('watchlist');
          toast('Watchlist record updated successfully.');
        });
      }
    );

  } else {

    backend.addWatchlistRecord(
      v.name.trim(),
      newPhoto,
      v.details.trim(),
      response => {

        finish();

        const result = JSON.parse(response);

        if (!result.success)
          return fail(f, result.message);

        log('Added watchlist record ' + result.id);

        loadWatchlist(() => {
          go('watchlist');
          toast('Watchlist record added successfully.');
        });
      }
    );
  }
});

onSubmit('#settingsForm', (f, v) => { emit('save-settings', v); log('Saved settings'); render(); toast('Settings applied for this session.'); });

document.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b) return;
  const {go:target, act, id, decide:status, win} = b.dataset;
  if (target) { editing = null; if (target === 'history') log('Viewed alert history'); go(target); }
  if (act === 'alert') openAlert(id);
  if (act === 'verify') openVerify(id);
  if (act === 'view') { const r = person(id); modal('Watchlist Record', `<div class="preview">${photo(r,'')}</div><dl class="facts">${facts([['Record ID',r.id],['Name',r.name],['Details',r.details]])}</dl>`); }
  if (act === 'edit') { go('register-record'); editing = id; fillRecord(); }
  if (act === 'delete') {
  modal(
    'Delete record?',
    `<p>${id}: ${esc(nameOf(id))} will be permanently removed.</p>`,
    'Delete',
    () => {
      backend.deleteWatchlistRecord(id, success => {

        if (!success) {
          toast('Unable to delete record.');
          return;
        }

        log('Deleted watchlist record ' + id);

        loadWatchlist(() => {
          toast('Watchlist record deleted.');
        });
      });
    }
  );
}
  if (status) decide(status);
  if (win) emit('window', {action:win});
  if (b.classList.contains('eye')) {
    const input = b.previousElementSibling, show = input.type === 'password';
    input.type = show ? 'text' : 'password';
    b.textContent = show ? 'Hide' : 'Show';
  }
  if (b.id === 'start' || b.id === 'stop') {
    monitoring = b.id === 'start';
    emit('monitoring', {active:monitoring}); log(`${monitoring ? 'Started' : 'Stopped'} monitoring (demo)`); render();
    toast(monitoring ? 'Start requested. No camera is connected.' : 'Monitoring stopped.');
  }
  if (b.id === 'logout') {
    const out = () => { monitoring = false; go('login'); };
    $('[name=confirmLogout]').checked ? modal('Log out?', '<p>You will return to the login screen.</p>', 'Logout', out) : out();
  }
});

['#watchSearch','#alertSearch','#alertDate','#logSearch'].forEach(s => $(s).addEventListener('input', render));
$('#threshold').oninput = e => $('#thresholdOut').textContent = e.target.value + '%';
go('login');