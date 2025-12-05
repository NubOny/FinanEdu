// dashboard.js
function initProgressWidgets() {
  document.querySelectorAll('.progress-advanced').forEach(function(widget){
    const percent = Number(widget.dataset.percent || 0);
    // animate ring
    const ring = widget.querySelector('.ring');
    const radius = 50;
    const circumference = 2 * Math.PI * radius;
    if (ring) {
      ring.style.strokeDasharray = circumference;
      const offset = circumference - (percent/100) * circumference;
      // small delay for smoothness
      setTimeout(function(){ ring.style.strokeDashoffset = offset; }, 120);
    }
    // animate bar
    const bar = widget.querySelector('.progress-bar-inner');
    if (bar) {
      setTimeout(function(){ bar.style.width = percent + '%'; }, 120);
    }
    // set text center
    const text = widget.querySelector('.ring-text');
    if (text) {
      text.textContent = widget.closest('.perfil-card') ? widget.closest('.perfil-card').querySelector('.perfil-meta h2').textContent : text.textContent;
    }
  });
}

// Simple sparkline using canvas: id is canvas id, data is array of numbers
function initSparkline(canvasId, data) {
  const canvas = document.getElementById(canvasId);
  if (!canvas || !data) return;
  const ctx = canvas.getContext('2d');
  const w = canvas.width = canvas.clientWidth;
  const h = canvas.height = canvas.clientHeight;
  ctx.clearRect(0,0,w,h);
  if (data.length === 0) {
    // draw empty
    ctx.fillStyle = "#f4f7fb";
    ctx.fillRect(0,0,w,h);
    ctx.fillStyle = "#999";
    ctx.fillText("Sem dados", w/2 - 20, h/2);
    return;
  }
  const max = Math.max(...data);
  const min = Math.min(...data);
  const range = Math.max(1, max - min);
  const pad = 8;
  ctx.lineWidth = 2;
  ctx.beginPath();
  data.forEach(function(val, i){
    const x = pad + (i / (data.length - 1 || 1)) * (w - pad*2);
    const y = h - pad - ((val - min) / range) * (h - pad*2);
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  });
  ctx.strokeStyle = '#0b5';
  ctx.stroke();

  // fill gradient under curve
  ctx.lineTo(w - pad, h - pad);
  ctx.lineTo(pad, h - pad);
  ctx.closePath();
  const grad = ctx.createLinearGradient(0, 0, 0, h);
  grad.addColorStop(0, 'rgba(11,85,85,0.12)');
  grad.addColorStop(1, 'rgba(11,85,85,0.02)');
  ctx.fillStyle = grad;
  ctx.fill();
}
