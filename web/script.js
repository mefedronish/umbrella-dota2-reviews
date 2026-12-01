const btnGuest = document.getElementById("btn-guest");
const btnAdmin = document.getElementById("btn-admin");
const guestSection = document.getElementById("guest-section");
const adminSection = document.getElementById("admin-section");

const reviewForm = document.getElementById("review-form");
const authorInput = document.getElementById("author");
const dateInput = document.getElementById("date");
const categoryInput = document.getElementById("category");
const ratingInput = document.getElementById("rating");
const commentInput = document.getElementById("comment");
const formMessage = document.getElementById("form-message");

const loginBox = document.getElementById("login-box");
const adminPanel = document.getElementById("admin-panel");
const loginForm = document.getElementById("login-form");
const adminPassInput = document.getElementById("admin-pass");
const loginMessage = document.getElementById("login-message");
const btnLogout = document.getElementById("btn-logout");

const filterCategory = document.getElementById("filter-category");
const filterRating = document.getElementById("filter-rating");
const filterCritical = document.getElementById("filter-critical");
const reviewsBody = document.getElementById("reviews-body");

let adminToken = "";

// Подставляем сегодняшнюю дату в поле по умолчанию
function setToday() {
  dateInput.value = new Date().toISOString().slice(0, 10);
}

function showMessage(el, text, isError) {
  el.textContent = text;
  el.className = isError ? "message error" : "message success";
}

btnGuest.onclick = () => {
  btnGuest.classList.add("active");
  btnAdmin.classList.remove("active");
  guestSection.classList.remove("hidden");
  adminSection.classList.add("hidden");
};

btnAdmin.onclick = () => {
  btnAdmin.classList.add("active");
  btnGuest.classList.remove("active");
  adminSection.classList.remove("hidden");
  guestSection.classList.add("hidden");
};

reviewForm.onsubmit = async (e) => {
  e.preventDefault();
  formMessage.className = "message hidden";

  // Простая проверка полей на стороне браузера
  if (!authorInput.value.trim()) {
    showMessage(formMessage, "Укажите никнейм или ФИО.", true);
    return;
  }
  if (!categoryInput.value) {
    showMessage(formMessage, "Выберите категорию из списка.", true);
    return;
  }
  if (!/^[1-5]$/.test(ratingInput.value.trim())) {
    showMessage(formMessage, "Оценка должна быть целым числом от 1 до 5.", true);
    return;
  }
  if (commentInput.value.trim().length < 5) {
    showMessage(formMessage, "Напишите текст отзыва (минимум 5 символов).", true);
    return;
  }

  const payload = {
    author: authorInput.value,
    date: dateInput.value,
    category: categoryInput.value,
    rating: ratingInput.value,
    comment: commentInput.value,
  };

  const resp = await fetch("/api/reviews", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await resp.json();

  if (!resp.ok) {
    showMessage(formMessage, data.error || "Ошибка при отправке", true);
    return;
  }

  showMessage(formMessage, "Спасибо! Ваш отзыв сохранен.", false);
  reviewForm.reset();
  setToday();
};

loginForm.onsubmit = async (e) => {
  e.preventDefault();
  loginMessage.className = "message hidden";

  const resp = await fetch("/api/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ password: adminPassInput.value }),
  });
  const data = await resp.json();

  if (!resp.ok) {
    showMessage(loginMessage, data.error || "Неверный пароль", true);
    return;
  }

  adminToken = data.token;
  adminPassInput.value = "";
  loginBox.classList.add("hidden");
  adminPanel.classList.remove("hidden");
  loadAdminData();
};

btnLogout.onclick = () => {
  adminToken = "";
  reviewsBody.innerHTML = "";
  adminPanel.classList.add("hidden");
  loginBox.classList.remove("hidden");
};

async function loadAdminData() {
  const params = new URLSearchParams();
  if (filterCategory.value) params.set("category", filterCategory.value);
  if (filterRating.value) params.set("rating", filterRating.value);
  if (filterCritical.checked) params.set("critical", "1");

  const resp = await fetch(`/api/admin?${params.toString()}`, {
    headers: { "X-Admin-Token": adminToken },
  });
  if (!resp.ok) return;

  const data = await resp.json();
  document.getElementById("stat-total").textContent = data.total;
  document.getElementById("stat-avg").textContent = Number(data.average).toFixed(2);
  document.getElementById("stat-crit").textContent = data.critical_count;

  const catList = document.getElementById("cat-stats");
  catList.innerHTML = "";
  for (const [cat, info] of Object.entries(data.categories)) {
    const li = document.createElement("li");
    li.textContent = `${cat}: ${Number(info.average).toFixed(2)} (отзывов: ${info.count})`;
    catList.appendChild(li);
  }

  reviewsBody.innerHTML = "";
  for (const r of data.reviews) {
    const tr = document.createElement("tr");
    if (r.rating <= 2) tr.className = "critical";

    for (const val of [r.id, r.date, r.author, r.category, `${r.rating} / 5`, r.comment]) {
      const td = document.createElement("td");
      td.textContent = val;
      tr.appendChild(td);
    }
    reviewsBody.appendChild(tr);
  }
}

filterCategory.onchange = loadAdminData;
filterRating.onchange = loadAdminData;
filterCritical.onchange = loadAdminData;

setToday();
