document.querySelectorAll('input[type="password"]').forEach(input => {
  const wrapper = document.createElement('span');
  wrapper.className = 'password-input';
  input.parentNode.insertBefore(wrapper, input);
  wrapper.appendChild(input);

  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = 'password-toggle';
  toggle.textContent = 'Show';
  toggle.setAttribute('aria-label', 'Show password');
  toggle.setAttribute('aria-pressed', 'false');
  if (input.id) toggle.setAttribute('aria-controls', input.id);

  toggle.addEventListener('click', () => {
    const showPassword = input.type === 'password';
    input.type = showPassword ? 'text' : 'password';
    toggle.textContent = showPassword ? 'Hide' : 'Show';
    toggle.setAttribute('aria-label', showPassword ? 'Hide password' : 'Show password');
    toggle.setAttribute('aria-pressed', String(showPassword));
  });

  wrapper.appendChild(toggle);
});
