# Простий словник перекладів інтерфейсу (українська / англійська)

TEXTS = {
    "uk": {
        "site_title": "Особистий кабінет",
        "nav_home": "Головна",
        "nav_settings": "Налаштування",
        "nav_stats": "Статистика",
        "nav_history": "Історія",
        "nav_rules": "Правила",
        "ask_name": "Привіт! Ви тут уперше. Як вас звати?",
        "name_label": "Ваше ім'я",
        "save": "Зберегти",
        "name_saved_hint": "Ім'я збережеться в cookie на 7 днів.",
        "greeting": "Вітаємо, {name}! Радий знову вас бачити!",
        "forget_name": "Видалити cookie з ім'ям",
        "name_empty": "Введіть ім'я.",
        "name_long": "Ім'я задовге (максимум 30 символів).",
        "your_visits": "Ви відкривали сайт {count} раз(ів).",
        "theme": "Тема оформлення",
        "theme_light": "Світла",
        "theme_dark": "Темна",
        "language": "Мова інтерфейсу",
        "name": "Ім'я",
        "no_name": "не вказано",
        "total_visits": "Загальна кількість відвідувань",
        "current_theme": "Поточна тема",
        "current_lang": "Поточна мова",
        "last_visit": "Останнє відвідування",
        "first_visit": "це перше відвідування",
        "stats_note": "Усі дані беруться з cookies вашого браузера.",
        "history_title": "Історія відвідувань",
        "history_note": "Останні 10 переглянутих сторінок (cookie visit_history, 30 днів).",
        "history_empty": "Історія поки порожня.",
        "time": "Час",
        "page": "Сторінка",
        "rules_title": "Правила користування сайтом",
        "rules_text": [
            "Сайт зберігає ваше ім'я, тему, мову і статистику відвідувань у cookies.",
            "Дані зберігаються тільки у вашому браузері.",
            "Не більше 10 запитів за хвилину, інакше сайт попросить зачекати.",
        ],
        "accept": "Приймаю правила",
        "rules_accepted": "Ви вже прийняли правила.",
        "limit_title": "Забагато запитів",
        "limit_text": "Можна не більше 10 запитів за хвилину. Зачекайте {sec} с і оновіть сторінку.",
    },
    "en": {
        "site_title": "Personal account",
        "nav_home": "Home",
        "nav_settings": "Settings",
        "nav_stats": "Statistics",
        "nav_history": "History",
        "nav_rules": "Rules",
        "ask_name": "Hi! This is your first visit. What is your name?",
        "name_label": "Your name",
        "save": "Save",
        "name_saved_hint": "The name will be saved in a cookie for 7 days.",
        "greeting": "Welcome, {name}! Glad to see you again!",
        "forget_name": "Delete name cookie",
        "name_empty": "Enter your name.",
        "name_long": "The name is too long (30 characters max).",
        "your_visits": "You have opened the site {count} time(s).",
        "theme": "Theme",
        "theme_light": "Light",
        "theme_dark": "Dark",
        "language": "Interface language",
        "name": "Name",
        "no_name": "not set",
        "total_visits": "Total visits",
        "current_theme": "Current theme",
        "current_lang": "Current language",
        "last_visit": "Last visit",
        "first_visit": "this is the first visit",
        "stats_note": "All data is taken from your browser cookies.",
        "history_title": "Visit history",
        "history_note": "Last 10 viewed pages (cookie visit_history, 30 days).",
        "history_empty": "History is empty yet.",
        "time": "Time",
        "page": "Page",
        "rules_title": "Site rules",
        "rules_text": [
            "The site stores your name, theme, language and visit statistics in cookies.",
            "The data is stored only in your browser.",
            "No more than 10 requests per minute, otherwise the site will ask you to wait.",
        ],
        "accept": "I accept the rules",
        "rules_accepted": "You have already accepted the rules.",
        "limit_title": "Too many requests",
        "limit_text": "No more than 10 requests per minute. Wait {sec} s and reload the page.",
    },
}

LANGS = {"uk": "Українська", "en": "English"}


def get_lang(request):
    lang = request.COOKIES.get("lang", "uk")
    if lang not in TEXTS:
        lang = "uk"
    return lang


def get_texts(request):
    return TEXTS[get_lang(request)]
