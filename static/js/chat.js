/* Vanilla JS chat client for floating widget and standalone /chat page.
 * All chat text is inserted using textContent to prevent XSS.
 */
(function () {
  const panel = document.getElementById('chatPanel');
  if (!panel) return;

  const isStandalone = panel.dataset.standalone === 'true';
  const launcher = document.getElementById('chatLauncher');
  const closeBtn = document.getElementById('closeChatBtn');
  const clearBtn = document.getElementById('clearChatBtn');
  const reportBtn = document.getElementById('reportUnansweredBtn');
  const langEnBtn = document.getElementById('langEnBtn');
  const langTaBtn = document.getElementById('langTaBtn');
  const messagesEl = document.getElementById('chatMessages');
  const form = document.getElementById('chatForm');
  const input = document.getElementById('chatInput');
  const sendBtn = document.getElementById('chatSendBtn');

  let currentLang = 'en';
  let lastUserQuestion = '';
  let historyLoaded = false;
  let isSending = false;

  function formatTime(date = new Date()) {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }

  function setLanguage(lang) {
    currentLang = lang === 'ta' ? 'ta' : 'en';
    if (langEnBtn && langTaBtn) {
      if (currentLang === 'en') {
        langEnBtn.className = 'btn btn-sm btn-light text-primary';
        langTaBtn.className = 'btn btn-sm btn-outline-light';
      } else {
        langTaBtn.className = 'btn btn-sm btn-light text-primary';
        langEnBtn.className = 'btn btn-sm btn-outline-light';
      }
    }
    input.placeholder =
      currentLang === 'ta'
        ? 'உங்கள் கேள்வியை தட்டச்சு செய்க... (அதிகபட்சம் 500)'
        : 'Type your question... (max 500 chars)';
  }

  function appendMessage(role, text, timestamp, followUps) {
    const bubble = document.createElement('div');
    bubble.className = `chat-bubble ${role === 'user' ? 'user' : 'bot'}`;
    bubble.textContent = text;
    messagesEl.appendChild(bubble);

    const meta = document.createElement('div');
    meta.className = `chat-meta ${role === 'user' ? 'user' : ''}`;
    meta.textContent = timestamp || formatTime();
    messagesEl.appendChild(meta);

    if (role !== 'user' && Array.isArray(followUps) && followUps.length > 0) {
      const row = document.createElement('div');
      row.className = 'follow-up-row';
      followUps.forEach((fu) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'chat-chip';
        btn.textContent = fu;
        btn.addEventListener('click', () => sendQuestion(fu));
        row.appendChild(btn);
      });
      messagesEl.appendChild(row);
    }

    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function showWelcome() {
    const welcomeText =
      currentLang === 'ta'
        ? 'வணக்கம்! Sample College of Engineering உதவியாளர். சேர்க்கை, கட்டணம், பாடநெறிகள், விடுதி, பேருந்து அல்லது வேலைவாய்ப்பு பற்றி கேளுங்கள். (மாதிரி தரவு)'
        : 'Welcome to Sample College of Engineering! Ask me about admissions, courses, fees, scholarships, hostel, transport, or placements. (Sample Data)';
    appendMessage('bot', welcomeText, formatTime());
  }

  function addTypingIndicator() {
    const el = document.createElement('div');
    el.id = 'typingIndicator';
    el.className = 'chat-bubble bot typing-dots';
    el.setAttribute('aria-label', 'Typing');
    el.innerHTML = '<span></span><span></span><span></span>';
    messagesEl.appendChild(el);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function removeTypingIndicator() {
    const el = document.getElementById('typingIndicator');
    if (el) el.remove();
  }

  async function loadHistory() {
    if (historyLoaded) return;
    historyLoaded = true;
    try {
      const res = await fetch('/api/chat/history');
      if (!res.ok) throw new Error('Failed to load history');
      const data = await res.json();
      messagesEl.innerHTML = '';
      if (!data.messages || data.messages.length === 0) {
        showWelcome();
      } else {
        data.messages.forEach((m) => {
          const ts = (m.created_at || '').slice(11, 16) || formatTime();
          appendMessage(m.role === 'user' ? 'user' : 'bot', m.message, ts);
          if (m.role === 'user') lastUserQuestion = m.message;
        });
      }
    } catch {
      messagesEl.innerHTML = '';
      showWelcome();
    }
  }

  async function sendQuestion(text) {
    const question = (text || '').trim();
    if (!question || isSending) return;
    if (question.length > 500) {
      appendMessage('bot', 'Please keep your question under 500 characters.');
      return;
    }

    isSending = true;
    sendBtn.disabled = true;
    lastUserQuestion = question;
    appendMessage('user', question, formatTime());
    input.value = '';
    addTypingIndicator();

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: question, language: currentLang }),
      });
      const rawText = await res.text();
      let data = {};
      try {
        data = rawText ? JSON.parse(rawText) : {};
      } catch {
        data = {};
      }
      removeTypingIndicator();
      if (!res.ok) {
        appendMessage('bot', data.error || `Request failed (${res.status}). Please try again.`);
      } else {
        appendMessage('bot', data.answer, formatTime(), data.follow_ups || []);
      }
    } catch {
      removeTypingIndicator();
      appendMessage('bot', 'Network error. Please check your connection and try again.');
    } finally {
      isSending = false;
      sendBtn.disabled = false;
      input.focus();
    }
  }

  function openPanel() {
    panel.classList.remove('d-none');
    if (launcher) launcher.setAttribute('aria-expanded', 'true');
    loadHistory();
    input.focus();
  }

  function closePanel() {
    panel.classList.add('d-none');
    if (launcher) launcher.setAttribute('aria-expanded', 'false');
  }

  // Expose helpers for homepage cards
  window.openChatPanel = openPanel;
  window.askQuickQuestion = (q) => {
    if (!isStandalone) openPanel();
    sendQuestion(q);
  };

  if (launcher) {
    launcher.addEventListener('click', () => {
      if (panel.classList.contains('d-none')) openPanel();
      else closePanel();
    });
  }
  if (closeBtn) closeBtn.addEventListener('click', closePanel);
  if (langEnBtn) langEnBtn.addEventListener('click', () => setLanguage('en'));
  if (langTaBtn) langTaBtn.addEventListener('click', () => setLanguage('ta'));

  if (clearBtn) {
    clearBtn.addEventListener('click', async () => {
      try {
        await fetch('/api/chat/clear', { method: 'POST' });
        messagesEl.innerHTML = '';
        lastUserQuestion = '';
        showWelcome();
      } catch {
        appendMessage('bot', 'Could not clear chat. Please try again.');
      }
    });
  }

  if (reportBtn) {
    reportBtn.addEventListener('click', async () => {
      const q = lastUserQuestion || prompt('Enter the question that was not answered:');
      if (!q || !q.trim()) return;
      try {
        const res = await fetch('/api/chat/report', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ question: q.trim(), language: currentLang }),
        });
        const data = await res.json();
        appendMessage('bot', data.message || data.error || 'Reported.');
      } catch {
        appendMessage('bot', 'Could not report the question right now.');
      }
    });
  }

  document.querySelectorAll('.chat-chip[data-q]').forEach((chip) => {
    chip.addEventListener('click', () => sendQuestion(chip.dataset.q));
  });

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    sendQuestion(input.value);
  });

  // Enter sends message, Shift+Enter adds a newline
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendQuestion(input.value);
    }
  });

  if (isStandalone) {
    loadHistory();
  }
})();
