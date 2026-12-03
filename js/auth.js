(() => {
  'use strict';
  // Doi ma PIN tai day. Day chi la khoa giao dien, khong phai bao mat server.
  const PIN = '165432';
  const key = 'manhwa-unlocked:' + new URL('./', location.href).pathname;
  const root = document.documentElement;
  const gate = document.getElementById('pin-gate');
  const form = document.getElementById('pin-form');
  const input = document.getElementById('pin-input');
  const message = document.getElementById('pin-error');
  let started = false;
  function unlocked() { try { return sessionStorage.getItem(key) === PIN; } catch { return false; } }
  function start() {
    if (started) return;
    started = true;
    gate.hidden = true;
    root.classList.remove('locked');
    const script = document.createElement('script');
    script.src = gate.dataset.app;
    script.onerror = () => { document.getElementById('message').textContent = 'Không tải được mã nguồn. Hãy tải lại trang.'; };
    document.body.append(script);
  }
  form.addEventListener('submit', event => {
    event.preventDefault();
    if (input.value !== PIN) {
      message.textContent = 'Mã bảo mật không đúng. Vui lòng thử lại.';
      input.setAttribute('aria-invalid', 'true');
      input.select();
      return;
    }
    try { sessionStorage.setItem(key, PIN); } catch {
      message.textContent = 'Trình duyệt đang chặn sessionStorage. Hãy cho phép lưu dữ liệu phiên.';
      return;
    }
    input.value = '';
    start();
  });
  input.addEventListener('input', () => { message.textContent = ''; input.removeAttribute('aria-invalid'); });
  document.getElementById('pin-toggle').addEventListener('click', event => {
    const show = input.type === 'password';
    input.type = show ? 'text' : 'password';
    event.currentTarget.textContent = show ? 'Ẩn' : 'Hiện';
    event.currentTarget.setAttribute('aria-pressed', String(show));
  });
  document.getElementById('lock-site').addEventListener('click', () => {
    try { sessionStorage.removeItem(key); } catch {}
    root.classList.add('locked');
    location.reload();
  });
  addEventListener('pageshow', event => {
    if (event.persisted && !unlocked()) { root.classList.add('locked'); location.reload(); }
  });
  if (unlocked()) start(); else input.focus();
})();
