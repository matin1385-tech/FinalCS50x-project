document.addEventListener('DOMContentLoaded', () => {

  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';');
      for (let cookie of cookies) {
        cookie = cookie.trim();
        if (cookie.startsWith(name + '=')) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }

  // ---------- LIKE ----------
  document.querySelectorAll('.like-form').forEach(form => {
    form.addEventListener('submit', e => {
      e.preventDefault();
      const postId = form.dataset.postid;
      fetch(`/like-json/${postId}/`, {
        method: 'POST',
        headers: {'X-CSRFToken': getCookie('csrftoken')}
      })
      .then(res => res.json())
      .then(data => {
        const btn = form.querySelector('button');
        btn.innerText = `Like (${data.likes_count})`;
        if (data.liked) {
          btn.classList.add('liked');
        } else {
          btn.classList.remove('liked');
        }
      });
    });
  });

  // ---------- FOLLOW ----------
  document.querySelectorAll('.follow-form').forEach(form => {
    form.addEventListener('submit', e => {
      e.preventDefault();
      const username = form.dataset.username;
      fetch(`/follow-json/${username}/`, {
        method: 'POST',
        headers: {'X-CSRFToken': getCookie('csrftoken')}
      })
      .then(res => res.json())
      .then(data => {
        const btn = form.querySelector('button');
        if (data.following) {
          btn.innerText = 'Unfollow';
          btn.classList.replace('btn-success','btn-warning');
        } else {
          btn.innerText = 'Follow';
          btn.classList.replace('btn-warning','btn-success');
        }
      });
    });
  });

  // ---------- COMMENT ----------
  document.querySelectorAll('.comment-form').forEach(form => {
    form.addEventListener('submit', e => {
      e.preventDefault();
      const postId = form.dataset.postid;
      const input = form.querySelector('input[name="content"]');
      const content = input.value.trim();
      if (!content) return;

      fetch(`/comment-json/${postId}/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
          'X-CSRFToken': getCookie('csrftoken')
        },
        body: `content=${encodeURIComponent(content)}`
      })
      .then(res => res.json())
      .then(data => {
        if (!data.error) {
          const list = form.previousElementSibling;
          const li = document.createElement('li');
          li.innerHTML = `<strong>${data.author}</strong>: ${data.content}`;
          list.appendChild(li);
          input.value = '';
        }
      });
    });
  });

  // ---------- MESSAGE ----------
  const messageForm = document.querySelector('#message-form');
  if (messageForm) {
    messageForm.addEventListener('submit', e => {
      e.preventDefault();
      const username = messageForm.dataset.username;
      const textarea = messageForm.querySelector('textarea');
      const content = textarea.value.trim();
      if (!content) return;

      fetch(`/send-message-json/${username}/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
          'X-CSRFToken': getCookie('csrftoken')
        },
        body: `content=${encodeURIComponent(content)}`
      })
      .then(res => res.json())
      .then(data => {
        if (!data.error) {
          const chatBox = document.querySelector('.chat-box');
          const div = document.createElement('div');
          div.innerHTML = `<strong>${data.sender}</strong>: ${data.content} <small>${data.timestamp}</small>`;
          chatBox.appendChild(div);
          textarea.value = '';
          chatBox.scrollTop = chatBox.scrollHeight;
        }
      });
    });
  }

});