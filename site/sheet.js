// The sheet comes off, and goes back on.
const lift = document.getElementById('lift'), stand = document.getElementById('stand');
lift.onclick = () => {
  const off = stand.classList.toggle('bare');
  lift.setAttribute('aria-pressed', off);
  lift.textContent = off ? 'Put it back' : 'Lift the sheet';
};
