const form = document.getElementById('registration-form');
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const button = form.querySelector('button');
  const status = document.getElementById('registration-status');
  button.disabled = true;
  status.textContent = 'Submitting…';
  const data = Object.fromEntries(new FormData(form));
  data.consent = form.elements.consent.checked;
  try {
    const response = await fetch('/efepr-dev/api/registrations', {
      method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || 'Submission failed.');
    status.textContent = 'Test registration received. This does not reserve a place. No email has been sent.';
    form.reset();
  } catch (error) {
    status.textContent = error.message || 'Unable to submit. Please try again.';
  } finally { button.disabled = false; }
});
