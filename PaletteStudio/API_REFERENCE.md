# Основные API-маршруты

- POST `/api/auth/register` — регистрация
- POST `/api/auth/login` — вход
- GET `/api/auth/me` — текущий пользователь
- POST `/api/palettes/extract` — извлечение цветов из изображения (multipart)
- POST `/api/palettes` — сохранить палитру
- GET `/api/palettes` — список своих палитр
- PATCH `/api/palettes/{id}` — переименовать
- DELETE `/api/palettes/{id}` — удалить
- POST `/api/wcag/check` — проверить контраст
- POST `/api/tokens` — получить design tokens
- POST `/api/export?format_name=css` — экспорт токенов
- GET `/api/analytics` — агрегаты по CSV
- GET `/api/analytics/charts` — построить и вернуть пути графиков
