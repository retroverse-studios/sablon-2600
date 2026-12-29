// The cartridge, in the page, with buttons for a finger or a mouse.
const $ = (id) => document.getElementById(id);
const screen = $('screen'), power = $('power'), sound = $('sound'), note = $('status');
const player = window.AstronPlayer && window.AstronPlayer.mount({ canvas: $('tv'), rom: 'sablon.bin', worker: 'player/worker.js', keys: screen });
if (!player) { power.disabled = true; note.textContent = 'The player did not load. Reload the page to try again.'; }
let on = true;
power.onclick = async () => {
  power.disabled = true;
  note.textContent = 'Loading';
  try {
    await player.start();
    player.sound(on);
    $('cover').hidden = true;
    for (const id of ['fire', 'left', 'down', 'up', 'right', 'reset']) $(id).disabled = false;
    screen.focus({ preventScroll: true });
  } catch (e) {
    power.disabled = false;
    note.textContent = `The emulator could not start: ${e.message}`;
  }
};
// Each button holds a key down for as long as it is held itself. The emulator reads keyCode.
const pads = { fire: [' ', 32], left: ['ArrowLeft', 37], down: ['ArrowDown', 40], up: ['ArrowUp', 38], right: ['ArrowRight', 39] };
for (const [id, [key, code]] of Object.entries(pads)) {
  const b = $(id);
  let down = false;
  const press = (yes) => {
    if (yes === down) return;
    down = yes;
    b.classList.toggle('down', yes);
    const e = new KeyboardEvent(yes ? 'keydown' : 'keyup', { key, bubbles: true, cancelable: true });
    Object.defineProperty(e, 'keyCode', { get: () => code });
    screen.dispatchEvent(e);
  };
  b.addEventListener('pointerdown', (e) => { e.preventDefault(); b.setPointerCapture(e.pointerId); press(true); });
  for (const t of ['pointerup', 'pointercancel', 'lostpointercapture', 'blur']) b.addEventListener(t, () => press(false));
  for (const [t, yes] of [['keydown', true], ['keyup', false]]) b.addEventListener(t, (e) => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); press(yes); } });
  b.addEventListener('contextmenu', (e) => e.preventDefault());
}
screen.addEventListener('keydown', (e) => { if (e.target === screen && [' ', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.key)) e.preventDefault(); });
// RESET goes back to the title. The console needs a moment to see it.
$('reset').onclick = () => { player.reset(true); setTimeout(() => player.reset(false), 120); screen.focus({ preventScroll: true }); };
sound.onclick = () => { on = !on; sound.textContent = on ? 'Sound on' : 'Sound off'; if (player) player.sound(on); };
addEventListener('resize', () => player && player.resize());
