const API = "";
const tokenKey = "palette_token";
const getToken = () => localStorage.getItem(tokenKey);
const isLoggedIn = () => Boolean(getToken());

const colorNameCache = new Map();

// Заголовки запросов
function authHeaders(json = true) {
    const headers = {};
    if (json) headers["Content-Type"] = "application/json";
    if (getToken()) headers.Authorization = `Bearer ${getToken()}`;
    return headers;
}

// Универсальный запрос к API
async function api(path, options = {}) {
    const isForm = options.body instanceof FormData;
    const response = await fetch(API + path, {
        ...options,
        headers: {
            ...authHeaders(!isForm && options.body !== undefined),
            ...(options.headers || {})
        }
    });
    const data = await response.json().catch(() => ({}));

    if (response.status === 401) {
        localStorage.removeItem(tokenKey);
        updateNavigation();
    }
    if (!response.ok) throw new Error(
        data.detail || `Ошибка запроса (${response.status})`
    );
    return data;
}

// Получение названия цвета
async function getColorName(hex) {
    const normalizedHex = hex.replace("#", "").toUpperCase();
    if (colorNameCache.has(normalizedHex)) {
        return colorNameCache.get(normalizedHex);
    }

    const request = api(`/api/color-name/${normalizedHex}`)
        .then(data => data.name || "Название не найдено")
        .catch(() => {
            colorNameCache.delete(normalizedHex);
            return "Название временно недоступно";
        });

    colorNameCache.set(normalizedHex, request);
    return request;
}

// Обновление навигации
function updateNavigation() {
    const nav = document.querySelector(".navlinks");
    if (!nav) return;

    const logged = isLoggedIn();

    nav.innerHTML = `
        <a href="/">Главная</a>
        <a href="/generator.html">Генератор</a>
        <a href="/contrast.html">Контрастность</a>
        <a href="/history.html">Мои палитры</a>
        ${logged
            ? '<button class="nav-logout" onclick="logout()">Выйти</button>'
            : '<a class="nav-login" href="/login.html">Войти</a><a class="nav-register" href="/register.html">Регистрация</a>'
        }
    `;

    document.querySelectorAll("[data-auth-cta]").forEach(button => {
        button.textContent = logged
            ? button.dataset.loggedLabel || "Открыть генератор"
            : button.dataset.guestLabel || "Начать бесплатно";

        button.href = logged
            ? button.dataset.loggedHref || "/generator.html"
            : "/register.html";
    });
}

// Сообщения пользователю
function showMessage(text, id = "message") {
    const element = document.getElementById(id);
    if (element) element.textContent = text;
}

function logout() {
    localStorage.removeItem(tokenKey);
    location.href = "/";
}

function requireLogin() {
    if (!isLoggedIn()) location.href = "/login.html";
}

// Регистрация
async function register() {
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    try {
        const data = await api("/api/auth/register", {
            method: "POST",
            body: JSON.stringify({ email, password })
        });
        localStorage.setItem(tokenKey, data.access_token);
        location.href = "/";
    } catch (e) {showMessage(e.message);}
}

// Вход
async function login() {
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    try {
        const data = await api("/api/auth/login", {
            method: "POST",
            body: JSON.stringify({ email, password })
        });
        localStorage.setItem(tokenKey, data.access_token);
        location.href = "/";
    } catch (e) {showMessage(e.message);}
}

// Отображение цветов палитры
function renderColors(colors, target = "swatches") {
    const root = document.getElementById(target);
    const template = document.getElementById("colorTemplate");
    if (!root || !template) return;

    root.innerHTML = "";

    colors.forEach((color, index) => {
        const item = template.content.cloneNode(true);
        const input = item.querySelector("input");
        const label = item.querySelector(".color-hex");
        const name = item.querySelector(".color-name");

        input.value = color;
        input.setAttribute("aria-label", `Цвет ${index + 1}`);
        label.textContent = color.toUpperCase();

        input.addEventListener("input", () => {
            label.textContent = input.value.toUpperCase();
        });

        input.addEventListener("change", async () => {
            name.textContent = "Определяем название...";
            name.textContent = await getColorName(input.value);
        });

        getColorName(color).then(value => {
            name.textContent = value;
        });

        root.appendChild(item);
    });
}

// Извлечение палитры из изображения
async function extract() {
    const file = document.getElementById("image").files[0];
    if (!file) {
        showMessage("Сначала выбери изображение");
        return;
    }

    const form = new FormData();
    form.append("image", file);
    form.append("count", document.getElementById("count").value);

    try {
        const data = await api("/api/palettes/extract", {
            method: "POST",
            body: form
        });
        renderColors(data.colors);
        showMessage("Палитра создана. Цвета можно изменить перед сохранением.");
    } catch (e) {
        showMessage(e.message);
    }
}

// Получение текущих цветов
function currentColors() {
    return Array.from(
        document.querySelectorAll("#swatches input[type='color']"),
        input => input.value.toUpperCase()
    );
}

// Сохранение палитры
async function savePalette() {
    const colors = currentColors();
    if (!colors.length) {
        showMessage("Сначала создай палитру или добавь цвета.");
        return;
    }

    const name = document.getElementById("paletteName").value.trim()
        || "Моя палитра";

    try {
        const saved = await api("/api/palettes", {
            method: "POST",
            body: JSON.stringify({ name, colors })
        });
        showMessage(`Палитра «${saved.name}» сохранена в истории.`);
    } catch (e) {showMessage(e.message);}
}

// Синхронизация полей проверки контрастности
function syncContrastInputs() {
    const foreground = document.getElementById("fg");
    const background = document.getElementById("bg");
    if (!foreground || !background) return;

    const fgText = document.getElementById("fgValue");
    const bgText = document.getElementById("bgValue");
    const fgName = document.getElementById("fgName");
    const bgName = document.getElementById("bgName");
    const preview = document.getElementById("contrastPreview");

    const update = () => {
        if (fgText) fgText.textContent = foreground.value.toUpperCase();
        if (bgText) bgText.textContent = background.value.toUpperCase();
        if (preview) {
            preview.style.color = foreground.value;
            preview.style.backgroundColor = background.value;
        }
    };

    async function updateNames() {
        if (fgName) {
            fgName.textContent = "Определяем название...";
            fgName.textContent = await getColorName(foreground.value);
        }
        if (bgName) {
            bgName.textContent = "Определяем название...";
            bgName.textContent = await getColorName(background.value);
        }
    }

    foreground.addEventListener("input", update);
    background.addEventListener("input", update);
    foreground.addEventListener("change", updateNames);
    background.addEventListener("change", updateNames);

    update();
    updateNames();
}

// Проверка контрастности WCAG
async function checkContrast() {
    const foreground = document.getElementById("fg").value;
    const background = document.getElementById("bg").value;
    const resultRoot = document.getElementById("contrastResult");
    const template = document.getElementById("contrastResultTemplate");

    try {
        const data = await api("/api/wcag/check", {
            method: "POST",
            body: JSON.stringify({ foreground, background })
        });

        const ratio = Number(data.ratio);
        let title, description, status, statusClass;

        if (ratio >= 7) {
            title = "Отличная контрастность";
            description = "Текст хорошо читается. Сочетание подходит для обычного и крупного текста и соответствует уровню AAA.";
            status = "AAA";
            statusClass = "excellent";
        } else if (ratio >= 4.5) {
            title = "Хорошая контрастность";
            description = "Сочетание подходит для обычного и крупного текста на уровне AA. Для обычного текста уровень AAA не достигнут.";
            status = "AA";
            statusClass = "good";
        } else if (ratio >= 3) {
            title = "Частичное соответствие";
            description = "Сочетание подходит для крупного текста на уровне AA, но недостаточно контрастно для обычного текста.";
            status = "AA для крупного текста";
            statusClass = "partial";
        } else {
            title = "Недостаточная контрастность";
            description = "Текст может быть трудно прочитать. Рекомендуется изменить цвет текста или фона.";
            status = "Fail";
            statusClass = "poor";
        }

        if (!resultRoot || !template) return;

        const result = template.content.cloneNode(true);
        const card = result.querySelector(".contrast-result-card");

        card.classList.add(statusClass);
        card.querySelector('[data-field="title"]').textContent = title;
        card.querySelector('[data-field="status"]').textContent = status;
        card.querySelector('[data-field="ratio"]').textContent =
            `${ratio.toFixed(2)}:1`;
        card.querySelector('[data-field="description"]').textContent =
            description;
        card.querySelector('[data-field="foreground"]').textContent =
            foreground.toUpperCase();
        card.querySelector('[data-field="background"]').textContent =
            background.toUpperCase();

        ["aa_normal", "aa_large", "aaa_normal", "aaa_large"].forEach(key => {
            const element = card.querySelector(`[data-check="${key}"]`);
            const passed = Boolean(data[key]);
            element.textContent = passed ? "Pass" : "Fail";
            element.classList.add(passed ? "wcag-pass" : "wcag-fail");
        });

        resultRoot.replaceChildren(result);
        showMessage("");
    } catch (e) {
        if (resultRoot) resultRoot.innerHTML = "";
        showMessage(e.message);
    }
}

// Экспорт палитры в CSS или JSON
async function downloadPalette(paletteId, formatName) {
    try {
        const data = await api(
            `/api/palettes/${paletteId}/export/${formatName}`
        );

        const mimeType = formatName === "css"
            ? "text/css;charset=utf-8"
            : "application/json;charset=utf-8";

        const blob = new Blob([data.content], { type: mimeType });
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");

        link.href = url;
        link.download = data.filename || `palette-tokens.${formatName}`;
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);

        showMessage(`Экспорт ${formatName.toUpperCase()} успешно выполнен.`);
    } catch (e) {showMessage(`Не удалось экспортировать палитру: ${e.message}`);}
}

// Удаление палитры
async function deletePalette(id, name) {
    if (!confirm(`Удалить палитру «${name}»?`)) return;

    try {
        await api(`/api/palettes/${id}`, { method: "DELETE" });
        await loadHistory();
    } catch (e) {showMessage(e.message);}
}

// Отображение пустого состояния из шаблона
function showEmptyState(root, templateId) {
    const template = document.getElementById(templateId);
    if (template) root.appendChild(template.content.cloneNode(true));
}

// Отображение истории палитр
async function loadHistory() {
    const root = document.getElementById("history");
    const template = document.getElementById("paletteTemplate");
    if (!root || !template) return;

    if (!isLoggedIn()) {requireLogin();return;}

    try {
        const rows = await api("/api/palettes");
        root.innerHTML = "";

        if (!rows.length) {
            showEmptyState(root, "emptyHistoryTemplate");
            return;
        }

        rows.forEach(p => {
            const card = template.content.cloneNode(true);
            card.querySelector(".palette-title").textContent = p.name;
            const date = p.created_at.endsWith("Z")
                ? p.created_at
                : p.created_at + "Z";
            card.querySelector(".palette-date").textContent =
                new Date(date).toLocaleString("ru-RU");

            const bar = card.querySelector(".palette");

            p.colors.forEach(color => {
                const swatch = document.createElement("div");
                swatch.className = "swatch";
                swatch.style.backgroundColor = color;
                swatch.textContent = color;
                bar.appendChild(swatch);
            });

            card.querySelector(".css-button").addEventListener(
                "click", () => downloadPalette(p.id, "css")
            );
            card.querySelector(".json-button").addEventListener(
                "click", () => downloadPalette(p.id, "json")
            );
            card.querySelector(".delete-button").addEventListener(
                "click", () => deletePalette(p.id, p.name)
            );

            root.appendChild(card);
        });
    } catch (e) {showMessage(e.message);}
}

// Последние палитры на главной странице
async function loadDashboard() {
    const section = document.getElementById("recentPalettesSection");
    const target = document.getElementById("recentPalettes");
    const template = document.getElementById("recentPaletteTemplate");

    if (!section || !target) return;
    if (!isLoggedIn()) {section.hidden = true;return;}

    try {
        const rows = await api("/api/palettes");
        section.hidden = false;
        target.innerHTML = "";

        if (!rows.length) {
            showEmptyState(target, "emptyRecentTemplate");
            return;
        }

        if (!template) return;

        rows.slice(0, 3).forEach(p => {

            const card = template.content.cloneNode(true);
            card.querySelector(".recent-name").textContent = p.name;
            card.querySelector(".recent-count").textContent =
                `${p.colors.length} цветов`;

            const palette = card.querySelector(".mini-palette");

            p.colors.forEach(color => {
                const swatch = document.createElement("i");
                swatch.style.backgroundColor = color;
                palette.appendChild(swatch);
            });

            target.appendChild(card);
        });
    } catch (e) {section.hidden = true;showMessage(e.message);}
}

// Запуск нужных функций после загрузки страницы
document.addEventListener("DOMContentLoaded", () => {
    updateNavigation();
    syncContrastInputs();

    const currentPath = location.pathname;

    if (isLoggedIn() && ["/login.html", "/register.html"].includes(currentPath)) {
        location.replace("/");
        return;
    }

    if (currentPath === "/" || currentPath === "/index.html") {loadDashboard();}
    if (currentPath === "/history.html") {loadHistory();}
    if (currentPath === "/generator.html") {requireLogin();}
});