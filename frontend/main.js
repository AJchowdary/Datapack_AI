const API = 'http://127.0.0.1:8000';

async function ingest(){
  const f = document.getElementById('file').files[0];
  const filename = document.getElementById('filename').value || (f ? f.name : '');
  const sheet = document.getElementById('sheet').value || '';

  if(!f || !filename){ alert('Choose a file and give it a filename'); return; }

  const fd = new FormData();
  fd.append('filename', filename);
  fd.append('f', f);
  if (sheet) fd.append('sheet', sheet);

  const res = await fetch(API + '/ingest', { method:'POST', body: fd });
  const js = await res.json();
  document.getElementById('ingest_out').textContent = JSON.stringify(js, null, 2);
}

async function ask(){
  const q = document.getElementById('q').value;
  const fmt = document.getElementById('fmt').value;
  const approveNow = document.getElementById('approve_now').checked;

  const body = { question: q, preferred_output: fmt, approve: approveNow };
  const res = await fetch(API + '/ask', {
    method:'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  });
  const js = await res.json();
  document.getElementById('ask_out').textContent = JSON.stringify(js, null, 2);

  if (js.pending_token && !approveNow){
    alert('Approval required. Copy the token from the response and POST to /approve.');
  }

  if (js.artifacts && js.artifacts.length){
    const a = js.artifacts[0];
    const bytes = new Uint8Array(a.bytes.match(/.{1,2}/g).map(b => parseInt(b,16)));
    const blob = new Blob([bytes], {type: 'application/octet-stream'});
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = a.filename;
    link.click();
  }
}
