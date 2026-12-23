// Conceptual illustration. Positions are drawn for clarity, not simulated trajectories.
const canvas = document.querySelector("#cell");
const ctx = canvas.getContext("2d");
const play = document.querySelector("#play");
const statusLabel = document.querySelector("#stage");
const duration = 10000;
const tau = Math.PI * 2;
const molecules = Array.from({length: 95}, (_, i) => {
  const angle = i * 2.39996;
  const r = Math.sqrt((i + 0.5) / 95);
  const offset = (i * 31 % 95) / 95;
  return {
    x: 420 + 342*r*Math.cos(angle), y: 150 + 116*r*Math.sin(angle),
    endX: 475 + 70*Math.sqrt(offset)*Math.cos(3*angle),
    endY: 150 + 61*Math.sqrt(offset)*Math.sin(3*angle), angle
  };
});
let elapsed = 0;
let previous = null;
let frame = null;
function draw() {
  const t = elapsed / duration;
  const progress = Math.min(1, Math.max(0, (t - 0.12) / 0.53));
  const smooth = progress*progress*(3-2*progress);
  ctx.clearRect(0, 0, 840, 300);
  ctx.fillStyle = "#e4f3fd";
  ctx.strokeStyle = "#6394af";
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.ellipse(420,150,370,133,0,0,tau); ctx.fill(); ctx.stroke();
  const halo = ctx.createRadialGradient(475,150,8,475,150,84);
  halo.addColorStop(0, "rgba(91,182,188," + 0.4*smooth + ")");
  halo.addColorStop(1,"rgba(91,182,188,0)");
  ctx.fillStyle = halo; ctx.fillRect(390,65,170,170);
  molecules.forEach((m,i) => {
    let blend = i%4 === 0 ? 0 : smooth;
    // A subset leaves and re-enters the dense phase after the droplet forms.
    if (i%9 === 1 && t>0.65) blend *= 1 - Math.sin((t-0.65)/0.35*Math.PI)**2;
    const x=m.x+(m.endX-m.x)*blend+3*Math.sin(24*t+m.angle);
    const y=m.y+(m.endY-m.y)*blend+3*Math.cos(21*t+m.angle);
    ctx.fillStyle = i%3 === 0 ? "#357c9f" : "#086e73";
    ctx.beginPath(); ctx.arc(x,y,3.4,0,tau); ctx.fill();
  });
  const label = t<0.12 ? "Dispersed proteins" : t<0.65 ? "A dense region forms" : "Proteins exchange with the surrounding fluid";
  if (statusLabel.textContent!==label) statusLabel.textContent=label;
}
function stop() {
  cancelAnimationFrame(frame);
  previous=null; frame=null;
  play.textContent=elapsed>=duration ? "Replay animation" : elapsed ? "Resume animation" : "Play animation";
}
function advance(now) {
  if (previous!==null) elapsed=Math.min(duration,elapsed+now-previous);
  previous=now; draw();
  if(elapsed>=duration) stop(); else frame=requestAnimationFrame(advance);
}
play.addEventListener("click",()=>{
  if(frame!==null){stop(); return;}
  if(elapsed>=duration) elapsed=0;
  play.textContent="Pause animation"; frame=requestAnimationFrame(advance);
});
document.querySelector("#reset").addEventListener("click",()=>{elapsed=0;stop();draw();});
document.addEventListener("visibilitychange",()=>{if(document.hidden)stop();});
draw();
