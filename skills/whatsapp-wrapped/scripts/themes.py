"""Localized slide copy and the story page for WhatsApp Wrapped. Visuals live in pop.py."""

import datetime as dt
import html
import re

import pop

CTA_URL = "wa2agent.link/wrapped"


def _e(x):
    return html.escape(str(x))


# ---------------------------------------------------------------- copy
# Award names are nouns ("Night Shift", "פרס הלילה") so Hebrew needs no
# he/she form and nobody is called a name. Lines state a fact; jokes come
# only from the agent's notes.json.
COPY = {'en': {'share_caption': 'Our {year} Wrapped 🏆 Want one for your group? Forward this to your AI. How it works: https://wa2agent.link/wrapped',
        'cover_label': '{year} Wrapped',
        'cover_line': '{messages_count} from {people_count}.',
        'numbers_label': 'The year in numbers',
        'numbers_unit': 'messages',
        'numbers_line': '{words_count} on {days_count}. Busiest month: {month}.',
        'peak_label': 'Busiest day',
        'peak_line': '{n_count} in one day.',
        'loudest_label': 'Most Messages',
        'loudest_line': '{n_count}, {share}% of the whole chat.',
        'ghost_label': 'The Silent Reader',
        'ghost_line0': 'Read along all year. 0 messages.',
        'ghost_line': '{n_count} all year.',
        'emoji_label': 'Emoji of the Year',
        'emoji_line': 'Sent {n_count}.',
        'night_label': 'Night Shift',
        'night_line': '{n_count} between midnight and 5 am.',
        'laugh_label': 'Made Us Laugh',
        'laugh_line': '{n_count} someone laughed right after their message.',
        'speed_label': 'Fastest Reply',
        'speed_line': 'Usually answers within {t}.',
        'voice_label': 'Voice Notes',
        'voice_line': '{n_count}.',
        'media_label': 'Photo Album',
        'media_line': '{n_count}.',
        'essay_label': 'Longest Message',
        'essay_line': '{n_count} in one message.',
        'regret_label': 'Second Thoughts',
        'regret_line': '{n_count} deleted.',
        'moments_label': 'Moments of the year',
        'cta_label': 'Want one for your group?',
        'cta_big': 'Send this to your AI:',
        'cta_prompt': 'Make a WhatsApp Wrapped for my group:',
        'card_forward': 'Want one for your group?',
        'card_send': 'Forward this image to your AI.',
        'cta_small': 'Works with ChatGPT, Claude, Gemini and other agents.',
        'min1': 'a minute',
        'months': ['January',
                   'February',
                   'March',
                   'April',
                   'May',
                   'June',
                   'July',
                   'August',
                   'September',
                   'October',
                   'November',
                   'December'],
        'm1': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        'people': 'people',
        'messages': 'messages',
        'rank': 'Rank',
        'forms': {'messages': ['{n} message', '{n} messages'],
                  'people': ['{n} person', '{n} people'],
                  'words': ['{n} word', '{n} words'],
                  'days': ['{n} different day', '{n} different days'],
                  'times': ['{n} time', '{n} times'],
                  'voice': ['{n} voice note', '{n} voice notes'],
                  'sec': ['{n} second', '{n} seconds'],
                  'min': ['{n} minute', '{n} minutes'],
                  'hour': ['{n} hour', '{n} hours'],
                  'media': ['{n} photo, video or sticker', '{n} photos, videos and stickers']},
        'decimal': '.',
        'group_sep': ',',
        'plural_rule': 'en',
        'date_months': ['January',
                        'February',
                        'March',
                        'April',
                        'May',
                        'June',
                        'July',
                        'August',
                        'September',
                        'October',
                        'November',
                        'December'],
        'date_join': ' ',
        'laugh': 'HAHAHA',
        'deleted': 'This message was deleted',
        'unit_forms': ['message', 'messages']},
 'he': {'share_caption': 'סיכום {year} שלנו 🏆 רוצים כזה לקבוצה שלכם? העבירו את זה ל-AI שלכם. איך זה עובד: https://wa2agent.link/wrapped',
        'cover_label': 'הסיכום של {year}',
        'cover_line': '{messages_count}, {people_count}.',
        'numbers_label': 'השנה במספרים',
        'numbers_unit': 'הודעות',
        'numbers_line': '{words_count}. ימי פעילות: {days}. החודש הכי עמוס: {month}.',
        'peak_label': 'היום הכי עמוס',
        'peak_line': '{n_count} ביום אחד.',
        'loudest_label': 'שיא ההודעות',
        'loudest_line': '{n_count}. {share}% מכל הקבוצה.',
        'ghost_label': 'פרס הקריאה השקטה',
        'ghost_line0': '0 הודעות כל השנה. אבל הכול נקרא.',
        'ghost_line': '{n_count} כל השנה.',
        'emoji_label': "האימוג'י של השנה",
        'emoji_line': '{n_count}.',
        'night_label': 'משמרת לילה',
        'night_line': '{n_count} בין חצות לחמש בבוקר.',
        'laugh_label': 'פרס הצחוק',
        'laugh_line': '{n_count} מישהו צחק מיד אחרי ההודעה.',
        'speed_label': 'פרס התגובה המהירה',
        'speed_line': 'תשובה בדרך כלל תוך {t}.',
        'voice_label': 'פרס ההקלטות',
        'voice_line': '{n_count}.',
        'media_label': 'פרס האלבום',
        'media_line': '{n_count}.',
        'essay_label': 'פרס המגילה',
        'essay_line': '{n_count} בהודעה אחת.',
        'regret_label': 'פרס המחשבה השנייה',
        'regret_line': 'נמחקו: {n_count}.',
        'moments_label': 'רגעים מהשנה',
        'cta_label': 'רוצים כזה לקבוצה שלכם?',
        'cta_big': 'שלחו את זה ל-AI שלכם:',
        'cta_prompt': 'תכין לי WhatsApp Wrapped לקבוצה:',
        'card_forward': 'רוצים כזה לקבוצה שלכם?',
        'card_send': 'שלחו את התמונה הזאת ל-AI שלכם.',
        'cta_small': 'עובד עם ChatGPT, Claude, Gemini וסוכנים אחרים.',
        'min1': 'דקה',
        'months': ['ינואר',
                   'פברואר',
                   'מרץ',
                   'אפריל',
                   'מאי',
                   'יוני',
                   'יולי',
                   'אוגוסט',
                   'ספטמבר',
                   'אוקטובר',
                   'נובמבר',
                   'דצמבר'],
        'm1': ['ינו', 'פבר', 'מרץ', 'אפר', 'מאי', 'יונ', 'יול', 'אוג', 'ספט', 'אוק', 'נוב', 'דצמ'],
        'people': 'אנשים',
        'messages': 'הודעות',
        'rank': 'מקום',
        'forms': {'messages': ['הודעה אחת', '{n} הודעות', 'שתי הודעות'],
                  'people': ['אדם אחד', '{n} אנשים', 'שני אנשים'],
                  'words': ['מילה אחת', '{n} מילים', 'שתי מילים'],
                  'days': ['יום אחד', '{n} ימים', 'יומיים'],
                  'times': ['פעם אחת', '{n} פעמים', 'פעמיים'],
                  'voice': ['הודעה קולית אחת', '{n} הודעות קוליות', 'שתי הודעות קוליות'],
                  'sec': ['שנייה אחת', '{n} שניות', 'שתי שניות'],
                  'min': ['דקה אחת', '{n} דקות', 'שתי דקות'],
                  'hour': ['שעה אחת', '{n} שעות', 'שעתיים'],
                  'media': ['פריט מדיה אחד', '{n} תמונות, סרטונים ומדבקות', 'שני פריטי מדיה']},
        'decimal': '.',
        'group_sep': ',',
        'plural_rule': 'he',
        'date_months': ['ינואר',
                        'פברואר',
                        'מרץ',
                        'אפריל',
                        'מאי',
                        'יוני',
                        'יולי',
                        'אוגוסט',
                        'ספטמבר',
                        'אוקטובר',
                        'נובמבר',
                        'דצמבר'],
        'date_join': ' ',
        'laugh': 'חחחחחח',
        'deleted': 'ההודעה הזו נמחקה',
        'unit_forms': ['הודעה', 'הודעות', 'הודעות']},
 'de': {'share_caption': 'Unser {year} Wrapped 🏆 Wollt ihr auch eins für eure Gruppe? Leitet das an eure KI weiter. So funktioniert es: https://wa2agent.link/wrapped',
        'cover_label': 'Dein {year} im Chat',
        'cover_line': '{messages_count} von {people_count}.',
        'numbers_label': 'Das Jahr in Zahlen',
        'numbers_unit': 'Nachrichten',
        'numbers_line': '{words_count} an {days_count}. Aktivster Monat: {month}.',
        'peak_label': 'Der vollste Tag',
        'peak_line': '{n_count} an einem Tag.',
        'loudest_label': 'Dauerfeuer',
        'loudest_line': '{n_count}. {share}% vom ganzen Chat.',
        'ghost_label': 'Stilles Mitlesen',
        'ghost_line0': 'Das ganze Jahr dabei. 0 Nachrichten.',
        'ghost_line': '{n_count} im ganzen Jahr.',
        'emoji_label': 'Emoji des Jahres',
        'emoji_line': '{n_count} verschickt.',
        'night_label': 'Nachtschicht',
        'night_line': '{n_count} zwischen Mitternacht und 5 Uhr.',
        'laugh_label': 'Lachflash',
        'laugh_line': '{n_count} kam direkt danach ein Lachen.',
        'speed_label': 'Blitzantwort',
        'speed_line': 'Typische Antwortzeit: {t}.',
        'voice_label': 'Sprachnachrichten-Abo',
        'voice_line': '{n_count}.',
        'media_label': 'Bilderflut',
        'media_line': '{n_count}.',
        'essay_label': 'Romanpreis',
        'essay_line': '{n_count} in einer Nachricht.',
        'regret_label': 'Rückzieher',
        'regret_line': 'Gelöscht: {n_count}.',
        'moments_label': 'Momente des Jahres',
        'cta_label': 'Auch für eure Gruppe?',
        'cta_big': 'Schick das deiner KI:',
        'cta_prompt': 'Erstelle ein WhatsApp Wrapped für meine Gruppe:',
        'card_forward': 'Auch für eure Gruppe?',
        'card_send': 'Leite dieses Bild an deine KI weiter.',
        'cta_small': 'Mit ChatGPT, Claude, Gemini und anderen KI-Assistenten.',
        'min1': 'eine Minute',
        'months': ['Januar',
                   'Februar',
                   'März',
                   'April',
                   'Mai',
                   'Juni',
                   'Juli',
                   'August',
                   'September',
                   'Oktober',
                   'November',
                   'Dezember'],
        'm1': ['Jan', 'Feb', 'Mär', 'Apr', 'Mai', 'Jun', 'Jul', 'Aug', 'Sep', 'Okt', 'Nov', 'Dez'],
        'people': 'Personen',
        'messages': 'Nachrichten',
        'rank': 'Platz',
        'laugh': 'HAHAHA',
        'deleted': 'Diese Nachricht wurde gelöscht',
        'forms': {'messages': ['{n} Nachricht', '{n} Nachrichten'],
                  'people': ['{n} Person', '{n} Personen'],
                  'words': ['{n} Wort', '{n} Wörter'],
                  'days': ['{n} Tag', '{n} Tagen'],
                  'times': ['{n} Mal', '{n} Mal'],
                  'voice': ['{n} Sprachnachricht', '{n} Sprachnachrichten'],
                  'sec': ['{n} Sekunde', '{n} Sekunden'],
                  'min': ['{n} Minute', '{n} Minuten'],
                  'hour': ['{n} Stunde', '{n} Stunden'],
                  'media': ['{n} Foto, Video oder Sticker', '{n} Fotos, Videos und Sticker']},
        'decimal': ',',
        'group_sep': '.',
        'plural_rule': 'de',
        'moment_months': ['Jan.', 'Feb.', 'März', 'Apr.', 'Mai', 'Juni', 'Juli', 'Aug.', 'Sept.', 'Okt.', 'Nov.', 'Dez.'],
        'date_months': ['Januar',
                        'Februar',
                        'März',
                        'April',
                        'Mai',
                        'Juni',
                        'Juli',
                        'August',
                        'September',
                        'Oktober',
                        'November',
                        'Dezember'],
        'date_join': ' ',
        'unit_forms': ['Nachricht', 'Nachrichten']},
 'pt': {'share_caption': 'Nossa retrospectiva de {year} 🏆 Quer uma para o seu grupo? Encaminhe isto para sua IA. Como funciona: https://wa2agent.link/wrapped',
        'cover_label': 'Retrospectiva {year}',
        'cover_line': '{messages_count} de {people_count}.',
        'numbers_label': 'O ano em números',
        'numbers_unit': 'mensagens',
        'numbers_line': '{words_count} em {days_count}. Mês mais movimentado: {month}.',
        'peak_label': 'O dia mais agitado',
        'peak_line': '{n_count} em um só dia.',
        'loudest_label': 'Sem freio',
        'loudest_line': '{n_count}. {share}% do grupo inteiro.',
        'ghost_label': 'Só de olho',
        'ghost_line0': 'Acompanhou o ano todo. 0 mensagens.',
        'ghost_line': '{n_count} no ano todo.',
        'emoji_label': 'Emoji do ano',
        'emoji_line': 'Enviado {n_count}.',
        'night_label': 'Plantão da madrugada',
        'night_line': '{n_count} entre meia-noite e 5 da manhã.',
        'laugh_label': 'Fábrica de risadas',
        'laugh_line': '{n_count} alguém riu logo depois da mensagem.',
        'speed_label': 'Resposta a jato',
        'speed_line': 'Costuma responder em {t}.',
        'voice_label': 'Podcast do grupo',
        'voice_line': '{n_count}.',
        'media_label': 'Rolo da câmera',
        'media_line': '{n_count}.',
        'essay_label': 'Prêmio textão',
        'essay_line': '{n_count} em uma só mensagem.',
        'regret_label': 'Bateu o arrependimento',
        'regret_line': 'Apagou {n_count}.',
        'moments_label': 'Momentos do ano',
        'cta_label': 'Quer um pro seu grupo?',
        'cta_big': 'Mande isto pra sua IA:',
        'cta_prompt': 'Faça um WhatsApp Wrapped do meu grupo:',
        'card_forward': 'Quer um pro seu grupo?',
        'card_send': 'Encaminhe esta imagem pra sua IA.',
        'cta_small': 'Funciona com ChatGPT, Claude, Gemini e outros agentes.',
        'min1': 'um minuto',
        'months': ['janeiro',
                   'fevereiro',
                   'março',
                   'abril',
                   'maio',
                   'junho',
                   'julho',
                   'agosto',
                   'setembro',
                   'outubro',
                   'novembro',
                   'dezembro'],
        'm1': ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'],
        'people': 'pessoas',
        'messages': 'mensagens',
        'rank': 'Lugar',
        'laugh': 'KKKKKK',
        'deleted': 'Esta mensagem foi apagada',
        'forms': {'messages': ['{n} mensagem', '{n} mensagens'],
                  'people': ['{n} pessoa', '{n} pessoas'],
                  'words': ['{n} palavra', '{n} palavras'],
                  'days': ['{n} dia', '{n} dias'],
                  'times': ['{n} vez', '{n} vezes'],
                  'voice': ['{n} mensagem de voz', '{n} mensagens de voz'],
                  'sec': ['{n} segundo', '{n} segundos'],
                  'min': ['{n} minuto', '{n} minutos'],
                  'hour': ['{n} hora', '{n} horas'],
                  'media': ['{n} foto, vídeo ou figurinha', '{n} fotos, vídeos e figurinhas']},
        'decimal': ',',
        'group_sep': '.',
        'plural_rule': 'pt',
        'date_months': ['janeiro',
                        'fevereiro',
                        'março',
                        'abril',
                        'maio',
                        'junho',
                        'julho',
                        'agosto',
                        'setembro',
                        'outubro',
                        'novembro',
                        'dezembro'],
        'date_join': ' de ',
        'unit_forms': ['mensagem', 'mensagens']},
 'fr': {'share_caption': 'Notre récap {year} 🏆 Vous en voulez un pour votre groupe ? Transférez ceci à votre IA. Comment ça marche : https://wa2agent.link/wrapped',
        'cover_label': 'Votre récap {year}',
        'cover_line': '{messages_count}, {people_count}.',
        'numbers_label': 'L’année en chiffres',
        'numbers_unit': 'messages',
        'numbers_line': '{words_count} sur {days_count}. Mois le plus animé\u202f: {month}.',
        'peak_label': 'Le jour le plus animé',
        'peak_line': '{n_count} en une seule journée.',
        'loudest_label': 'Clavier en feu',
        'loudest_line': '{n_count}, soit {share}\u202f% du groupe.',
        'ghost_label': 'En sous-marin',
        'ghost_line0': 'Toute l’année à lire. 0 message.',
        'ghost_line': '{n_count} sur toute l’année.',
        'emoji_label': 'L’emoji de l’année',
        'emoji_line': 'Envoyé {n_count}.',
        'night_label': 'Équipe de nuit',
        'night_line': '{n_count} entre minuit et 5 h du matin.',
        'laugh_label': 'Fous rires garantis',
        'laugh_line': '{n_count}, quelqu’un a ri juste après son message.',
        'speed_label': 'Réponse éclair',
        'speed_line': 'Répond généralement en {t}.',
        'voice_label': 'Radio du groupe',
        'voice_line': '{n_count}.',
        'media_label': 'Pellicule sans fin',
        'media_line': '{n_count}.',
        'essay_label': 'Prix du roman',
        'essay_line': '{n_count} dans un seul message.',
        'regret_label': 'Marche arrière',
        'regret_line': 'Messages supprimés\u202f: {n}.',
        'moments_label': 'Les moments de l’année',
        'cta_label': 'Et pour votre groupe\u202f?',
        'cta_big': 'Envoyez ceci à votre IA\u202f:',
        'cta_prompt': 'Crée un WhatsApp Wrapped pour mon groupe\u202f:',
        'card_forward': 'Et pour votre groupe\u202f?',
        'card_send': 'Transférez cette image à votre IA.',
        'cta_small': 'Avec ChatGPT, Claude, Gemini et d’autres agents.',
        'min1': 'une minute',
        'months': ['janvier',
                   'février',
                   'mars',
                   'avril',
                   'mai',
                   'juin',
                   'juillet',
                   'août',
                   'septembre',
                   'octobre',
                   'novembre',
                   'décembre'],
        'm1': ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'],
        'people': 'personnes',
        'messages': 'messages',
        'rank': 'Place',
        'laugh': 'HAHAHA',
        'deleted': 'Ce message a été supprimé',
        'forms': {'messages': ['{n} message', '{n} messages'],
                  'people': ['{n} personne', '{n} personnes'],
                  'words': ['{n} mot', '{n} mots'],
                  'days': ['{n} jour', '{n} jours'],
                  'times': ['{n} fois', '{n} fois'],
                  'voice': ['{n} message vocal', '{n} messages vocaux'],
                  'sec': ['{n} seconde', '{n} secondes'],
                  'min': ['{n} minute', '{n} minutes'],
                  'hour': ['{n} heure', '{n} heures'],
                  'media': ['{n} photo, vidéo ou sticker', '{n} photos, vidéos et stickers']},
        'decimal': ',',
        'group_sep': '\u202f',
        'plural_rule': 'fr',
        'date_months': ['janvier',
                        'février',
                        'mars',
                        'avril',
                        'mai',
                        'juin',
                        'juillet',
                        'août',
                        'septembre',
                        'octobre',
                        'novembre',
                        'décembre'],
        'date_join': ' ',
        'unit_forms': ['message', 'messages']},
 'ru': {'share_caption': 'Наши итоги {year} 🏆 Хотите такие же для своей группы? Перешлите это своему ИИ. Как это работает: https://wa2agent.link/wrapped',
        'cover_label': 'Итоги {year}',
        'cover_line': '{messages_count}, {people_count}.',
        'numbers_label': 'Год в цифрах',
        'numbers_unit': 'Сообщения',
        'numbers_line': '{words_count}. Дней общения: {days}. Самый активный месяц: {month}.',
        'peak_label': 'Самый шумный день',
        'peak_line': '{n_count} за один день.',
        'loudest_label': 'Пулемёт сообщений',
        'loudest_line': '{n_count} — {share}% всего чата.',
        'ghost_label': 'Тихое присутствие',
        'ghost_line0': 'Весь год читает. 0 сообщений.',
        'ghost_line': '{n_count} за весь год.',
        'emoji_label': 'Эмодзи года',
        'emoji_line': 'Отправлено {n_count}.',
        'night_label': 'Ночная смена',
        'night_line': '{n_count} с полуночи до пяти утра.',
        'laugh_label': 'Генератор смеха',
        'laugh_line': '{n_count} кто-то засмеялся сразу после сообщения.',
        'speed_label': 'Молниеносный ответ',
        'speed_line': 'Обычное время ответа: {t}.',
        'voice_label': 'Радио чата',
        'voice_line': '{n_count}.',
        'media_label': 'Фотопоток',
        'media_line': '{n_count}.',
        'essay_label': 'Роман в сообщении',
        'essay_line': '{n_count} в одном сообщении.',
        'regret_label': 'Задний ход',
        'regret_line': 'Удалено: {n_count}.',
        'moments_label': 'Моменты года',
        'cta_label': 'Хотите итоги для своего чата?',
        'cta_big': 'Отправьте это своему ИИ:',
        'cta_prompt': 'Сделай WhatsApp Wrapped для моей группы:',
        'card_forward': 'Хотите итоги для своего чата?',
        'card_send': 'Отправьте эту картинку своему ИИ.',
        'cta_small': 'Работает с ChatGPT, Claude, Gemini и другими агентами.',
        'min1': 'минута',
        'months': ['январь',
                   'февраль',
                   'март',
                   'апрель',
                   'май',
                   'июнь',
                   'июль',
                   'август',
                   'сентябрь',
                   'октябрь',
                   'ноябрь',
                   'декабрь'],
        'm1': ['янв', 'фев', 'мар', 'апр', 'май', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек'],
        'people': 'Участники',
        'messages': 'Сообщения',
        'rank': 'Место',
        'laugh': 'АХАХАХ',
        'deleted': 'Это сообщение удалено',
        'forms': {'messages': ['{n} сообщение', '{n} сообщения', '{n} сообщений'],
                  'people': ['{n} участник', '{n} участника', '{n} участников'],
                  'words': ['{n} слово', '{n} слова', '{n} слов'],
                  'days': ['{n} день', '{n} дня', '{n} дней'],
                  'times': ['{n} раз', '{n} раза', '{n} раз'],
                  'voice': ['{n} голосовое сообщение', '{n} голосовых сообщения', '{n} голосовых сообщений'],
                  'sec': ['{n} секунда', '{n} секунды', '{n} секунд'],
                  'min': ['{n} минута', '{n} минуты', '{n} минут'],
                  'hour': ['{n} час', '{n} часа', '{n} часов'],
                  'media': ['{n} медиафайл', '{n} медиафайла', '{n} медиафайлов']},
        'decimal': ',',
        'group_sep': '\xa0',
        'plural_rule': 'ru',
        'moment_months': ['янв.', 'февр.', 'мар.', 'апр.', 'мая', 'июн.', 'июл.', 'авг.', 'сент.', 'окт.', 'нояб.', 'дек.'],
        'date_months': ['января',
                        'февраля',
                        'марта',
                        'апреля',
                        'мая',
                        'июня',
                        'июля',
                        'августа',
                        'сентября',
                        'октября',
                        'ноября',
                        'декабря'],
        'date_join': ' ',
        'unit_forms': ['сообщение', 'сообщения', 'сообщений']},
 'es': {'share_caption': 'Nuestro resumen de {year} 🏆 ¿Quieren uno para su grupo? Reenvíen esto a su IA. Cómo funciona: https://wa2agent.link/wrapped',
        'cover_label': 'Tu {year} en el chat',
        'cover_line': '{messages_count} de {people_count}.',
        'numbers_label': 'El año en cifras',
        'numbers_unit': 'mensajes',
        'numbers_line': '{words_count} en {days_count}. Mes más activo: {month}.',
        'peak_label': 'El día más movido',
        'peak_line': '{n_count} en un solo día.',
        'loudest_label': 'Teclado en llamas',
        'loudest_line': '{n_count}, el {share}% de todo el grupo.',
        'ghost_label': 'Modo fantasma',
        'ghost_line0': 'Todo el año leyendo. 0 mensajes.',
        'ghost_line': '{n_count} en todo el año.',
        'emoji_label': 'Emoji del año',
        'emoji_line': 'Enviado {n_count}.',
        'night_label': 'Turno de madrugada',
        'night_line': '{n_count} entre medianoche y las 5 de la mañana.',
        'laugh_label': 'Risas aseguradas',
        'laugh_line': '{n_count} alguien se rio justo después del mensaje.',
        'speed_label': 'Respuesta relámpago',
        'speed_line': 'Suele responder en {t}.',
        'voice_label': 'Pódcast del grupo',
        'voice_line': '{n_count}.',
        'media_label': 'Carrete infinito',
        'media_line': '{n_count}.',
        'essay_label': 'Premio a la novela',
        'essay_line': '{n_count} en un solo mensaje.',
        'regret_label': 'Marcha atrás',
        'regret_line': 'Mensajes eliminados: {n}.',
        'moments_label': 'Momentos del año',
        'cta_label': '¿Quieres uno para tu grupo?',
        'cta_big': 'Envía esto a tu IA:',
        'cta_prompt': 'Crea un WhatsApp Wrapped para mi grupo:',
        'card_forward': '¿Quieres uno para tu grupo?',
        'card_send': 'Reenvía esta imagen a tu IA.',
        'cta_small': 'Funciona con ChatGPT, Claude, Gemini y otros agentes.',
        'min1': 'un minuto',
        'months': ['enero',
                   'febrero',
                   'marzo',
                   'abril',
                   'mayo',
                   'junio',
                   'julio',
                   'agosto',
                   'septiembre',
                   'octubre',
                   'noviembre',
                   'diciembre'],
        'm1': ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'],
        'people': 'personas',
        'messages': 'mensajes',
        'rank': 'Puesto',
        'laugh': 'JAJAJA',
        'deleted': 'Se eliminó este mensaje',
        'forms': {'messages': ['{n} mensaje', '{n} mensajes'],
                  'people': ['{n} persona', '{n} personas'],
                  'words': ['{n} palabra', '{n} palabras'],
                  'days': ['{n} día', '{n} días'],
                  'times': ['{n} vez', '{n} veces'],
                  'voice': ['{n} nota de voz', '{n} notas de voz'],
                  'sec': ['{n} segundo', '{n} segundos'],
                  'min': ['{n} minuto', '{n} minutos'],
                  'hour': ['{n} hora', '{n} horas'],
                  'media': ['{n} foto, vídeo o sticker', '{n} fotos, vídeos y stickers']},
        'decimal': ',',
        'group_sep': '.',
        'plural_rule': 'es',
        'date_months': ['enero',
                        'febrero',
                        'marzo',
                        'abril',
                        'mayo',
                        'junio',
                        'julio',
                        'agosto',
                        'septiembre',
                        'octubre',
                        'noviembre',
                        'diciembre'],
        'date_join': ' de ',
        'unit_forms': ['mensaje', 'mensajes']}}

COPY["ar"] = {
    "share_caption": "ملخص مجموعتنا لعام {year} 🏆 هل تريدون ملخصًا لمجموعتكم؟ أرسلوا هذه الصورة إلى مساعدكم الذكي. اعرفوا كيف: https://wa2agent.link/wrapped",
    "cover_label": "ملخص {year}",
    "cover_line": "{messages_count}. المشاركون: {people_count}.",
    "numbers_label": "السنة بالأرقام",
    "numbers_unit": "رسالة",
    "numbers_line": "{words_count}. أيام النشاط: {days_count}. الشهر الأكثر نشاطًا: {month}.",
    "peak_label": "اليوم الأكثر نشاطًا",
    "peak_line": "{n_count} في يوم واحد.",
    "loudest_label": "الأكثر كلامًا",
    "loudest_line": "{n_count}، أي {share}% من المحادثة.",
    "ghost_label": "حضور صامت",
    "ghost_line0": "سنة كاملة بلا رسائل.",
    "ghost_line": "{n_count} فقط طوال السنة.",
    "emoji_label": "إيموجي السنة",
    "emoji_line": "عدد مرات الاستخدام: {n}.",
    "night_label": "المناوبة الليلية",
    "night_line": "{n_count} بين منتصف الليل والخامسة فجرًا.",
    "laugh_label": "مصدر الضحك",
    "laugh_line": "سبب ضحك المجموعة {n_count}.",
    "speed_label": "أسرع رد",
    "speed_line": "وقت الرد المعتاد: {t}.",
    "voice_label": "راديو المجموعة",
    "voice_line": "{n_count}.",
    "media_label": "ألبوم المجموعة",
    "media_line": "{n_count}.",
    "essay_label": "أطول رسالة",
    "essay_line": "{n_count} في رسالة واحدة.",
    "regret_label": "إعادة التفكير",
    "regret_line": "حُذفت {n_count}.",
    "moments_label": "لحظات السنة",
    "cta_label": "هل تريدون ملخصًا لمجموعتكم؟",
    "cta_big": "أرسلوا هذا إلى مساعدكم:",
    "cta_prompt": "اصنع ملخص WhatsApp لمجموعتي:",
    "card_forward": "هل تريدون ملخصًا لمجموعتكم؟",
    "card_send": "أرسلوا هذه الصورة إلى مساعدكم.",
    "cta_small": "يعمل مع ChatGPT وClaude وGemini ومساعدين آخرين.",
    "min1": "نحو دقيقة",
    "months": ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"],
    "m1": ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"],
    "people": "أشخاص",
    "messages": "رسائل",
    "rank": "المركز",
    "forms": {
        "messages": ["{n} رسالة", "رسالة واحدة", "رسالتان", "{n} رسائل", "{n} رسالة", "{n} رسالة"],
        "people": ["{n} شخص", "شخص واحد", "شخصان", "{n} أشخاص", "{n} شخصًا", "{n} شخص"],
        "words": ["{n} كلمة", "كلمة واحدة", "كلمتان", "{n} كلمات", "{n} كلمة", "{n} كلمة"],
        "days": ["{n} يوم", "يوم واحد", "يومان", "{n} أيام", "{n} يومًا", "{n} يوم"],
        "times": ["{n} مرة", "مرة واحدة", "مرتان", "{n} مرات", "{n} مرة", "{n} مرة"],
        "times_acc": ["{n} مرة", "مرة واحدة", "مرتين", "{n} مرات", "{n} مرة", "{n} مرة"],
        "voice": ["{n} رسالة صوتية", "رسالة صوتية واحدة", "رسالتان صوتيتان", "{n} رسائل صوتية", "{n} رسالة صوتية", "{n} رسالة صوتية"],
        "sec": ["{n} ثانية", "ثانية واحدة", "ثانيتان", "{n} ثوانٍ", "{n} ثانية", "{n} ثانية"],
        "min": ["{n} دقيقة", "دقيقة واحدة", "دقيقتان", "{n} دقائق", "{n} دقيقة", "{n} دقيقة"],
        "hour": ["{n} ساعة", "ساعة واحدة", "ساعتان", "{n} ساعات", "{n} ساعة", "{n} ساعة"],
        "media": ["{n} عنصر وسائط", "عنصر وسائط واحد", "عنصرا وسائط", "{n} عناصر وسائط", "{n} عنصر وسائط", "{n} عنصر وسائط"],
    },
    "decimal": ".",
    "group_sep": ",",
    "plural_rule": "ar",
    "date_months": ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"],
    "moment_months": ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"],
    "date_join": " ",
    "laugh": "هههههه",
    "deleted": "تم حذف هذه الرسالة",
    "unit_forms": ["رسالة", "رسالة", "رسالتان", "رسائل", "رسالة", "رسالة"],
}


# A title needs real evidence: 2 night messages is not a "night shift".





def _count(value, T):
    if T["plural_rule"] == "es" and abs(value) < 10000:
        return str(value)
    return f"{value:,}".replace(",", T["group_sep"])


def _phrase(key, value, T, shown=None):
    forms = T["forms"][key]
    lang = T["plural_rule"]
    if lang == "ru":
        if value != int(value) or (shown is not None and T["decimal"] in shown):
            index = 1
        elif 11 <= value % 100 <= 14:
            index = 2
        else:
            index = 0 if value % 10 == 1 else 1 if value % 10 in (2, 3, 4) else 2
    elif lang == "ar":
        mod100 = value % 100
        if value != int(value):
            index = 5
        elif value == 0:
            index = 0
        elif value == 1:
            index = 1
        elif value == 2:
            index = 2
        elif 3 <= mod100 <= 10:
            index = 3
        elif 11 <= mod100 <= 99:
            index = 4
        else:
            index = 5
    elif lang == "he" and value == 2:
        index = 2
    else:
        index = 0 if value == 1 or (lang == "fr" and value == 0) else 1
    return forms[index].format(n=_count(value, T) if shown is None else shown)


def _unit(value, T):
    unit_copy = dict(T, forms=dict(T["forms"], messages=T["unit_forms"]))
    return _phrase("messages", value, unit_copy)


def _line_values(value, T, noun="messages"):
    return dict(n=_count(value, T), n_count=_phrase(noun, value, T))


def _secs(s, T):
    if s < 60:
        return _phrase("sec", int(s), T)
    if s < 90:
        return T["min1"]
    if s < 3600:
        return _phrase("min", round(s / 60), T)
    value = round(s / 3600, 1)
    shown = f"{s / 3600:.1f}".replace(".", T["decimal"])
    return _phrase("hour", value, T, shown)


def _rename(x, names):
    """Swap display names: exact matches only, so a name inside a quote stays as written."""
    if isinstance(x, dict):
        return {names.get(k, k): _rename(v, names) for k, v in x.items()}
    if isinstance(x, list):
        return [_rename(v, names) for v in x]
    return names.get(x, x) if isinstance(x, str) else x


def _story_language(stats, notes):
    lang = (notes or {}).get("lang") or stats.get("lang") or "en"
    return lang, COPY.get(lang, COPY["en"])


def share_caption(stats, notes=None):
    _, copy = _story_language(stats, notes)
    return copy["share_caption"].format(year=stats["year"])


def is_generated_caption(text):
    """Recognize previous captions so a normal rerender can replace them."""
    for copy in COPY.values():
        before, after = copy["share_caption"].split("{year}")
        if text.startswith(before) and text.endswith(after) and text[len(before):-len(after)].isdecimal():
            return True
    return False


# Format recognizable source dates; preserve dates already in another language.
def _moment_date(value, lang, T):
    text = str(value)
    iso = re.fullmatch(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", text)
    english = re.fullmatch(r"(?:([0-9]{1,2})\s+([A-Za-z]+)\.?|([A-Za-z]+)\.?\s+([0-9]{1,2}))", text)
    months = [month.lower() for month in COPY["en"]["date_months"]]
    if iso:
        month, day = int(iso[2]), int(iso[3])
    elif english:
        name = (english[2] or english[3]).lower()
        month = next((i + 1 for i, m in enumerate(months) if name == m or (len(name) == 3 and m.startswith(name))), 0)
        day = int(english[1] or english[4])
    else:
        return text
    if not 1 <= month <= 12 or not 1 <= day <= [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]:
        return text
    label = T.get("moment_months", T["m1"])[month - 1]
    if lang == "he":
        label = "ב" + T["date_months"][month - 1]
    if lang in ("pt", "es"):
        label += "."
    if lang == "en":
        return f"{label} {day}"
    if lang == "de":
        return f"{day}. {label}"
    return f"{day}{T['date_join']}{label}"


def build_slides(stats, notes):
    """Theme-free slide list. Every number comes from stats; jokes from notes."""
    notes = notes or {}
    lang, T = _story_language(stats, notes)
    names = notes.get("names") or {}
    if names:
        stats, notes = _rename(stats, names), _rename(notes, names)
    lines = notes.get("award_lines", {}) or {}
    t, a = stats["totals"], stats["awards"]
    P = {p["name"]: p for p in stats["people"]}
    n = lambda x: _count(x, T)
    S = []

    def add(kind, label, winner=None, figure="", unit="", line="", note="", **kw):
        S.append(dict(kind=kind, label=label, winner=winner, figure=figure, unit=unit,
                      line=line, note=note or "", **kw))

    add("cover", T["cover_label"].format(year=stats["year"]), figure=stats["group"],
        line=T["cover_line"].format(messages_count=_phrase("messages", t["messages"], T), people_count=_phrase("people", t["members_active"], T)))
    bm = stats["by_month"]
    month = T["months"][bm.index(max(bm))]
    add("numbers", T["numbers_label"], figure=n(t["messages"]), unit=_unit(t["messages"], T),
        line=T["numbers_line"].format(words_count=_phrase("words", t["words"], T), days_count=_phrase("days", t["days_active"], T), days=n(t["days_active"]), month=month),
        bars=list(zip(T["m1"], bm)))
    busy = dt.date.fromisoformat(t["busiest_day"])
    add("peak", T["peak_label"], figure=f"{busy.day}{T['date_join']}{T['date_months'][busy.month - 1]}",
        line=T["peak_line"].format(**_line_values(t["busiest_day_messages"], T)), note=notes.get("busiest_day_topic"))
    lp = P[a["loudest"]]
    # JSON round-trips may encode a whole percentage as an integer.
    share = str(float(lp["share"])).replace(".", T["decimal"])
    add("loudest", T["loudest_label"], a["loudest"], n(lp["messages"]), _unit(lp["messages"], T),
        T["loudest_line"].format(**_line_values(lp["messages"], T), share=share), lines.get("loudest"),
        rows=[(p["name"], n(p["messages"])) for p in stats["people"][:5]])
    if a["ghost"]:
        k = 0 if a["ghost_is_silent"] else P[a["ghost"]]["messages"]
        add("ghost", T["ghost_label"], a["ghost"], n(k), _unit(k, T),
            T["ghost_line0"] if k == 0 else T["ghost_line"].format(**_line_values(k, T)), lines.get("ghost"))
    if stats["group_top_emoji"]:
        e0 = stats["group_top_emoji"][0]
        add("emoji", T["emoji_label"], None, e0[0], "", T["emoji_line"].format(**_line_values(e0[1], T, "times")), lines.get("emoji"),
            rows=[(e, n(c)) for e, c in stats["group_top_emoji"][1:5]])
    for key, kind, stat in [("night_owl", "night", "night"), ("comedian", "laugh", "laughs_received")]:
        if a.get(key):
            v = P[a[key]][stat]
            noun = "messages" if kind == "night" else "times_acc" if lang == "ar" else "times"
            add(kind, T[f"{kind}_label"], a[key], n(v), "", T[f"{kind}_line"].format(**_line_values(v, T, noun)), lines.get(key))
    if a["speed_demon"]:
        s = P[a["speed_demon"]]["median_reply_seconds"]
        add("speed", T["speed_label"], a["speed_demon"], _secs(s, T), "", T["speed_line"].format(t=_secs(s, T)),
            lines.get("speed_demon"), exchange=notes.get("speed_exchange"))
    if a["voice_note_villain"] and stats["voice_notes_known"]:
        v = P[a["voice_note_villain"]]["voice"]
        add("voice", T["voice_label"], a["voice_note_villain"], n(v), "", T["voice_line"].format(**_line_values(v, T, "voice")),
            lines.get("voice_note_villain"))
    elif a["media_machine"]:
        v = P[a["media_machine"]]["media"]
        add("media", T["media_label"], a["media_machine"], n(v), "", T["media_line"].format(**_line_values(v, T, "media")), lines.get("media_machine"))
    if a["essayist"]:
        v = P[a["essayist"]]["longest"]
        add("essay", T["essay_label"], a["essayist"], n(v), "", T["essay_line"].format(**_line_values(v, T, "words")), lines.get("essayist"))
    if a["regret_award"] and P[a["regret_award"]]["deleted"] >= 3:
        v = P[a["regret_award"]]["deleted"]
        add("regret", T["regret_label"], a["regret_award"], n(v), "", T["regret_line"].format(**_line_values(v, T)), lines.get("regret_award"))
    moments = [{**x, "date": _moment_date(x.get("date", ""), lang, T)}
               for x in (notes.get("moments") or []) if x.get("quote")][:3]
    if moments:
        add("moments", T["moments_label"], rows=moments)
    add("cta", T["cta_label"], figure=T["cta_big"], line=T["cta_small"], prompt=T["cta_prompt"], url=CTA_URL)
    return lang, T, S


QR_URL = "https://wa2agent.link/wrapped"
QR_SIZE = 29
QR_PATH = (
    "M0 0h7v1h-7zM8 0h1v1h-1zM10 0h3v1h-3zM15 0h2v1h-2zM19 0h2v1h-2zM22 0h7v1h-7zM0 1h1v1h-1zM6 1h1v1"
    "h-1zM8 1h1v1h-1zM11 1h1v1h-1zM14 1h2v1h-2zM18 1h1v1h-1zM22 1h1v1h-1zM28 1h1v1h-1zM0 2h1v1h-1zM2 "
    "2h3v1h-3zM6 2h1v1h-1zM9 2h1v1h-1zM11 2h1v1h-1zM13 2h3v1h-3zM18 2h1v1h-1zM20 2h1v1h-1zM22 2h1v1h-"
    "1zM24 2h3v1h-3zM28 2h1v1h-1zM0 3h1v1h-1zM2 3h3v1h-3zM6 3h1v1h-1zM8 3h1v1h-1zM10 3h1v1h-1zM16 3h2"
    "v1h-2zM19 3h1v1h-1zM22 3h1v1h-1zM24 3h3v1h-3zM28 3h1v1h-1zM0 4h1v1h-1zM2 4h3v1h-3zM6 4h1v1h-1zM1"
    "1 4h1v1h-1zM13 4h1v1h-1zM17 4h4v1h-4zM22 4h1v1h-1zM24 4h3v1h-3zM28 4h1v1h-1zM0 5h1v1h-1zM6 5h1v1"
    "h-1zM10 5h1v1h-1zM12 5h1v1h-1zM14 5h1v1h-1zM17 5h1v1h-1zM19 5h2v1h-2zM22 5h1v1h-1zM28 5h1v1h-1zM"
    "0 6h7v1h-7zM8 6h1v1h-1zM10 6h1v1h-1zM12 6h1v1h-1zM14 6h1v1h-1zM16 6h1v1h-1zM18 6h1v1h-1zM20 6h1v"
    "1h-1zM22 6h7v1h-7zM8 7h2v1h-2zM12 7h3v1h-3zM17 7h1v1h-1zM19 7h2v1h-2zM0 8h1v1h-1zM2 8h2v1h-2zM5 "
    "8h3v1h-3zM13 8h2v1h-2zM16 8h3v1h-3zM22 8h1v1h-1zM25 8h1v1h-1zM27 8h2v1h-2zM1 9h1v1h-1zM3 9h1v1h-"
    "1zM7 9h1v1h-1zM10 9h3v1h-3zM15 9h2v1h-2zM18 9h7v1h-7zM28 9h1v1h-1zM0 10h2v1h-2zM3 10h1v1h-1zM6 1"
    "0h1v1h-1zM9 10h1v1h-1zM11 10h2v1h-2zM14 10h2v1h-2zM17 10h1v1h-1zM20 10h2v1h-2zM26 10h2v1h-2zM0 1"
    "1h3v1h-3zM5 11h1v1h-1zM7 11h1v1h-1zM9 11h1v1h-1zM13 11h3v1h-3zM18 11h1v1h-1zM20 11h2v1h-2zM28 11"
    "h1v1h-1zM3 12h1v1h-1zM5 12h2v1h-2zM8 12h3v1h-3zM16 12h2v1h-2zM19 12h1v1h-1zM25 12h2v1h-2zM0 13h1"
    "v1h-1zM2 13h1v1h-1zM4 13h1v1h-1zM8 13h1v1h-1zM13 13h1v1h-1zM17 13h3v1h-3zM22 13h1v1h-1zM26 13h3v"
    "1h-3zM3 14h2v1h-2zM6 14h2v1h-2zM14 14h1v1h-1zM19 14h4v1h-4zM24 14h1v1h-1zM26 14h3v1h-3zM0 15h1v1"
    "h-1zM7 15h2v1h-2zM10 15h1v1h-1zM12 15h2v1h-2zM15 15h1v1h-1zM18 15h1v1h-1zM24 15h1v1h-1zM27 15h1v"
    "1h-1zM0 16h4v1h-4zM5 16h2v1h-2zM10 16h1v1h-1zM12 16h1v1h-1zM18 16h4v1h-4zM24 16h2v1h-2zM27 16h1v"
    "1h-1zM4 17h1v1h-1zM7 17h1v1h-1zM9 17h2v1h-2zM13 17h1v1h-1zM18 17h1v1h-1zM20 17h1v1h-1zM25 17h3v1"
    "h-3zM0 18h1v1h-1zM2 18h1v1h-1zM5 18h5v1h-5zM11 18h2v1h-2zM18 18h1v1h-1zM22 18h3v1h-3zM26 18h1v1h"
    "-1zM3 19h1v1h-1zM7 19h4v1h-4zM12 19h1v1h-1zM15 19h3v1h-3zM22 19h2v1h-2zM26 19h1v1h-1zM1 20h11v1h"
    "-11zM13 20h1v1h-1zM15 20h1v1h-1zM17 20h2v1h-2zM20 20h7v1h-7zM8 21h3v1h-3zM13 21h3v1h-3zM18 21h1v"
    "1h-1zM20 21h1v1h-1zM24 21h5v1h-5zM0 22h7v1h-7zM8 22h1v1h-1zM11 22h3v1h-3zM16 22h5v1h-5zM22 22h1v"
    "1h-1zM24 22h2v1h-2zM27 22h1v1h-1zM0 23h1v1h-1zM6 23h1v1h-1zM8 23h2v1h-2zM11 23h2v1h-2zM16 23h1v1"
    "h-1zM18 23h1v1h-1zM20 23h1v1h-1zM24 23h2v1h-2zM27 23h2v1h-2zM0 24h1v1h-1zM2 24h3v1h-3zM6 24h1v1h"
    "-1zM9 24h3v1h-3zM14 24h2v1h-2zM17 24h1v1h-1zM20 24h5v1h-5zM26 24h1v1h-1zM28 24h1v1h-1zM0 25h1v1h"
    "-1zM2 25h3v1h-3zM6 25h1v1h-1zM8 25h1v1h-1zM11 25h2v1h-2zM14 25h1v1h-1zM16 25h2v1h-2zM21 25h1v1h-"
    "1zM23 25h3v1h-3zM27 25h1v1h-1zM0 26h1v1h-1zM2 26h3v1h-3zM6 26h1v1h-1zM8 26h1v1h-1zM11 26h1v1h-1z"
    "M13 26h4v1h-4zM18 26h1v1h-1zM20 26h2v1h-2zM23 26h1v1h-1zM26 26h1v1h-1zM28 26h1v1h-1zM0 27h1v1h-1"
    "zM6 27h1v1h-1zM9 27h1v1h-1zM11 27h2v1h-2zM16 27h1v1h-1zM18 27h1v1h-1zM20 27h1v1h-1zM23 27h1v1h-1"
    "zM25 27h1v1h-1zM27 27h1v1h-1zM0 28h7v1h-7zM8 28h3v1h-3zM15 28h1v1h-1zM17 28h1v1h-1zM20 28h1v1h-1"
    "zM25 28h1v1h-1zM27 28h1v1h-1z"
)


def qr_svg(fg="#000", bg="#fff"):
    s = QR_SIZE + 4
    return (f'<svg class="qr" viewBox="-2 -2 {s} {s}" shape-rendering="crispEdges" aria-label="{QR_URL}">'
            f'<rect x="-2" y="-2" width="{s}" height="{s}" fill="{bg}"/><path d="{QR_PATH}" fill="{fg}"/></svg>')


FONTS = "wrapped-fonts/fonts.css"
BASE_CSS = """*{box-sizing:border-box;margin:0}
.slide{width:405px;height:720px;position:relative;overflow:hidden;border-radius:16px;flex:0 0 auto}
.slide .prog{position:absolute;z-index:5;top:6px;left:12px;right:12px;display:flex;gap:3px}
.slide .prog i{flex:1;height:3px;border-radius:2px;background:#0003}.slide .prog i.on{background:#0009}
bdi{unicode-bidi:isolate}
"""


def render_slides(stats, notes=None):
    """Return (css, [section html]) for the sticker deck."""
    lang, T, slides = build_slides(stats, notes)
    rtl = lang in ("ar", "he")
    meta = dict(T=T, group=stats["group"], year=stats["year"], rtl=rtl, qr=qr_svg())
    out = []
    for i, s in enumerate(slides):
        prog = "".join(f'<i class="{"on" if j <= i else ""}"></i>' for j in range(len(slides)))
        out.append(f'<section class="slide th-pop v-sticker" data-kind="{s["kind"]}" dir="{"rtl" if rtl else "ltr"}" lang="{_e(lang)}" '
                   f'style="{pop.sticker_style(s["kind"])}"><div class="prog">{prog}</div>{pop.pop(s, i, len(slides), meta)}</section>')
    return BASE_CSS + pop.POP_CSS + pop.STICKER_CSS, out


STORY_CSS = """
html,body{height:100%;background:#111;overflow:hidden}
body{display:flex;align-items:center;justify-content:center}
.story{position:relative;width:405px;height:720px;transform-origin:center;touch-action:manipulation;user-select:none;cursor:pointer}
.story .slide{position:absolute;inset:0;visibility:hidden}.story .slide.cur{visibility:visible}
body.all{overflow:auto;height:auto;display:block}
body.all .story{transform:none!important;width:auto;height:auto;display:flex;flex-direction:column;align-items:center;gap:24px;padding:24px 0}
body.all .story .slide{position:relative;inset:auto;visibility:visible}
.cardwrap{display:none}
body.cardmode .story{display:none}body.cardmode .cardwrap{display:block;transform-origin:center}
"""

# Tap right to go on, left to go back (mirrored for Hebrew), arrow keys too.
# Slides auto-advance; #all shows every slide stacked (for screenshots); #s=N opens slide N.
STORY_JS = """
(function(){
var st=document.querySelector('.story'),S=[].slice.call(st.querySelectorAll('.slide')),i=0,t=null,rtl=document.documentElement.dir==='rtl';
var dm=/d=(\\d+)/.exec(location.hash),DWELL=dm?+dm[1]:5000;
function fit(){var k=Math.min(innerWidth/405,innerHeight/720);st.style.transform='scale('+k+')';}
function show(n){if(n<0)n=0;if(n>=S.length){n=S.length-1;}S.forEach(function(s,j){s.classList.toggle('cur',j===n);s.classList.remove('play');});
 void S[n].offsetWidth;S[n].classList.add('play');i=n;clearTimeout(t);if(n<S.length-1&&!/auto=0/.test(location.hash))t=setTimeout(function(){show(i+1)},DWELL);}
window.wrappedShow=show;window.wrappedCount=S.length;
if(/card/.test(location.hash)){document.body.classList.add('cardmode');return;}
if(/all/.test(location.hash)){document.body.classList.add('all');return;}
fit();addEventListener('resize',fit);
st.addEventListener('click',function(e){var r=st.getBoundingClientRect(),left=e.clientX<r.left+r.width/3;show(i+((left!==rtl)?-1:1));});
addEventListener('keydown',function(e){if(e.key==='ArrowRight')show(i+(rtl?-1:1));if(e.key==='ArrowLeft')show(i+(rtl?1:-1));if(e.key===' ')show(i+1);});
var m=/s=(\\d+)/.exec(location.hash);S[0].classList.add('cur');(document.fonts?document.fonts.ready:Promise.resolve()).then(function(){show(m?+m[1]-1:0)});
})();
"""


def render_card(stats, notes=None):
    """Who won what, on one 9:16 image (shown with #card)."""
    lang, T, slides = build_slides(stats, notes)
    meta = dict(T=T, group=stats["group"], year=stats["year"], rtl=lang in ("ar", "he"), qr=qr_svg())
    return (f'<section class="card lp" dir="{"rtl" if lang in ("ar", "he") else "ltr"}" lang="{_e(lang)}">'
            f'{pop.card(slides, meta)}</section>')


def render(stats, notes=None):
    css, secs = render_slides(stats, notes)
    css += pop.CARD_CSS
    lang = (notes or {}).get("lang") or stats.get("lang") or "en"
    title = _e(f'{stats["group"]} Wrapped {stats["year"]}')
    return (f'<!doctype html><html lang="{_e(lang)}" dir="{"rtl" if lang in ("ar", "he") else "ltr"}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>'
            f'<link rel="stylesheet" href="{FONTS}"><style>{css}{STORY_CSS}</style></head><body>'
            '<div class="story">' + "\n".join(secs) + '</div><div class="cardwrap">' + render_card(stats, notes)
            + f'</div><script>{STORY_JS}</script></body></html>')
