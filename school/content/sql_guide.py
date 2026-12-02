"""Модуль SQL: теория и задачи в том же формате, что и Django-уроки."""

from .helpers import code, h, lesson, note, ol, p, table, task, ul

LEVELS = [
    {
        "level": {
            "slug": "sql-basics-track",
            "title": "SQL: основы",
            "subtitle": "Таблицы, SELECT, фильтры и сортировка",
            "description": "Учимся читать данные из реляционной базы и не бояться SQL-запросов.",
            "order": 5,
            "track": "SQL",
            "accent": "#b45309",
        },
        "lessons": [
            lesson(
                slug="sql-basics",
                title="Что такое SQL",
                summary="Реляционные таблицы, строки, колонки и первый SELECT.",
                minutes=8,
                theory=[
                    h("Язык запросов к данным"),
                    p(
                        "SQL — язык для работы с реляционными базами данных. Данные хранятся в "
                        "таблицах: колонки описывают поля, строки — записи. SQL-запрос говорит, "
                        "**что** нужно получить, а не как перебирать файлы вручную."
                    ),
                    table(
                        ["id", "name", "email"],
                        [
                            ["1", "Аня", "anya@example.com"],
                            ["2", "Борис", "boris@example.com"],
                        ],
                        title="Таблица users",
                    ),
                    code(
                        "SELECT id, name, email\nFROM users;",
                        lang="sql",
                        title="Первый запрос",
                    ),
                    note(
                        "SQL нечувствителен к регистру ключевых слов, но данные в строках обычно "
                        "регистрозависимы. `SELECT` и `select` — одно и то же.",
                    ),
                    h("Из чего состоит таблица"),
                    ul(
                        "**Колонки** задают поля и типы: число, текст, дата.",
                        "**Строки** — конкретные записи.",
                        "**Первичный ключ** (`PRIMARY KEY`) уникально идентифицирует строку.",
                        "**Внешний ключ** (`FOREIGN KEY`) ссылается на строку другой таблицы.",
                    ),
                    p(
                        "В этом гайде примеры рассчитаны на SQLite: он используется в учебных "
                        "Django-проектах. Большая часть синтаксиса совпадает с PostgreSQL и MySQL."
                    ),
                ],
                tasks=[
                    task(
                        "Первый SELECT",
                        "Выведите все колонки и все строки таблицы `products`.",
                        "",
                        [],
                        hint="Используйте звёздочку после SELECT.",
                        difficulty=1,
                    ),
                    task(
                        "Только имена",
                        "Получите колонки `name` и `price` из таблицы `products`.",
                        "",
                        [],
                        difficulty=1,
                    ),
                    task(
                        "Что такое первичный ключ",
                        "Зачем таблице нужен первичный ключ и чем он отличается от обычной колонки?",
                        "",
                        [],
                        difficulty=2,
                    ),
                ],
            ),
            lesson(
                slug="select-where",
                title="SELECT и WHERE",
                summary="Выбор колонок, условия, LIKE, IN и BETWEEN.",
                minutes=10,
                theory=[
                    h("Выборка нужных строк"),
                    p(
                        "`WHERE` оставляет только строки, для которых условие истинно. Условия "
                        "объединяют через `AND`, `OR` и `NOT`. Скобки помогают задать порядок."
                    ),
                    code(
                        """SELECT name, price
FROM products
WHERE price > 1000 AND category = 'books'
ORDER BY price DESC;""",
                        lang="sql",
                        title="Условие и сортировка",
                    ),
                    h("Операторы сравнения"),
                    table(
                        ["Оператор", "Смысл"],
                        [
                            ["`=`", "равно"],
                            ["`<>` или `!=`", "не равно"],
                            ["`>`, `<`, `>=`, `<=`", "сравнение"],
                            ["`LIKE`", "шаблон текста"],
                            ["`IN`", "значение входит в список"],
                            ["`BETWEEN`", "значение в диапазоне"],
                        ],
                        title="Частые операторы",
                    ),
                    code(
                        """SELECT *
FROM users
WHERE email LIKE '%@example.com'
  AND country IN ('RU', 'KZ');

SELECT *
FROM orders
WHERE created_at BETWEEN '2026-01-01' AND '2026-01-31';""",
                        lang="sql",
                        title="LIKE, IN и BETWEEN",
                    ),
                    note(
                        "В `LIKE` знак `%` заменяет любое число символов, а `_` — ровно один. "
                        "Шаблон `'Ан%'` найдёт имена, начинающиеся с «Ан».",
                    ),
                ],
                tasks=[
                    task(
                        "Дорогие товары",
                        "Выведите название и цену товаров дороже 5000.",
                        "",
                        [],
                        difficulty=1,
                    ),
                    task(
                        "Поиск по шаблону",
                        "Найдите пользователей, чей email заканчивается на `@mail.ru`.",
                        "",
                        [],
                        hint="Используйте LIKE и знак процента.",
                        difficulty=2,
                    ),
                    task(
                        "Несколько категорий",
                        "Получите товары из категорий `books` и `games`.",
                        "",
                        [],
                        difficulty=2,
                    ),
                ],
            ),
            lesson(
                slug="order-limit",
                title="Сортировка и лимит",
                summary="ORDER BY, LIMIT/OFFSET, DISTINCT и псевдонимы.",
                minutes=8,
                theory=[
                    h("Порядок строк"),
                    p(
                        "Без `ORDER BY` база не гарантирует порядок. Сортировка задаётся явно: "
                        "`ASC` — по возрастанию, `DESC` — по убыванию. Можно указать несколько колонок."
                    ),
                    code(
                        """SELECT name, price
FROM products
ORDER BY category ASC, price DESC;""",
                        lang="sql",
                        title="Две колонки сортировки",
                    ),
                    h("LIMIT и OFFSET"),
                    p(
                        "`LIMIT` ограничивает число строк, `OFFSET` пропускает первые строки. "
                        "Вместе они делают постраничную выдачу."
                    ),
                    code(
                        """SELECT *
FROM products
ORDER BY price DESC
LIMIT 10 OFFSET 20;""",
                        lang="sql",
                        title="Страница результатов",
                    ),
                    h("Уникальные значения"),
                    p(
                        "`DISTINCT` убирает дубликаты. Его применяют ко всему набору выбранных "
                        "колонок: `SELECT DISTINCT category FROM products`."
                    ),
                    code(
                        """SELECT DISTINCT category
FROM products
ORDER BY category;""",
                        lang="sql",
                        title="Категории без повторов",
                    ),
                    note(
                        "Псевдоним `AS` делает результат читаемее: "
                        "`SELECT price * 2 AS price_with_tax FROM products`. "
                        "В `ORDER BY` можно ссылаться на псевдоним.",
                    ),
                ],
                tasks=[
                    task(
                        "Самые дорогие",
                        "Выведите 5 самых дорогих товаров: название и цену.",
                        "",
                        [],
                        difficulty=1,
                    ),
                    task(
                        "Вторая страница",
                        "Покажите товары с 11-го по 20-й при сортировке по названию.",
                        "",
                        [],
                        difficulty=2,
                    ),
                    task(
                        "Уникальные категории",
                        "Получите список категорий без повторений.",
                        "",
                        [],
                        difficulty=1,
                    ),
                ],
            ),
            lesson(
                slug="nulls",
                title="NULL и значения по умолчанию",
                summary="IS NULL, COALESCE и почему NULL не равен NULL.",
                minutes=9,
                theory=[
                    h("NULL — это «неизвестно»"),
                    p(
                        "`NULL` означает отсутствие значения, а не ноль и не пустую строку. "
                        "Сравнение `NULL = NULL` не даёт истину: результат тоже неизвестен. "
                        "Для проверки используют `IS NULL` и `IS NOT NULL`."
                    ),
                    code(
                        """SELECT *
FROM users
WHERE phone IS NULL;

SELECT *
FROM users
WHERE phone IS NOT NULL;""",
                        lang="sql",
                        title="Проверка на NULL",
                    ),
                    h("Подстановка значения"),
                    p(
                        "`COALESCE(value, fallback)` возвращает первое не-NULL значение. "
                        "В SQLite также есть `IFNULL(value, fallback)`."
                    ),
                    code(
                        """SELECT
  name,
  COALESCE(phone, 'не указан') AS phone
FROM users;""",
                        lang="sql",
                        title="COALESCE",
                    ),
                    note(
                        "Агрегаты вроде `COUNT(phone)` не считают NULL, а `COUNT(*)` считает все "
                        "строки. Это частая причина расхождений в отчётах.",
                    ),
                    p(
                        "При создании таблицы можно задать `DEFAULT`, чтобы колонка получала "
                        "значение, если его не передали при вставке."
                    ),
                    code(
                        "status TEXT NOT NULL DEFAULT 'new'",
                        lang="sql",
                        title="Значение по умолчанию",
                    ),
                ],
                tasks=[
                    task(
                        "Без телефона",
                        "Найдите пользователей, у которых `phone` равен NULL.",
                        "",
                        [],
                        difficulty=1,
                    ),
                    task(
                        "Подставить текст",
                        "Выведите имя и телефон, заменяя NULL на строку `'нет'`.",
                        "",
                        [],
                        difficulty=2,
                    ),
                    task(
                        "COUNT и NULL",
                        "Почему `COUNT(phone)` может быть меньше `COUNT(*)`?",
                        "",
                        [],
                        difficulty=2,
                    ),
                ],
            ),
        ],
    },
    {
        "level": {
            "slug": "sql-queries-track",
            "title": "SQL: запросы и данные",
            "subtitle": "Агрегаты, JOIN, подзапросы и изменения",
            "description": "Собираем отчёты, связываем таблицы и меняем данные без страха.",
            "order": 6,
            "track": "SQL",
            "accent": "#b45309",
        },
        "lessons": [
            lesson(
                slug="aggregates",
                title="Агрегаты и GROUP BY",
                summary="COUNT, SUM, AVG, группировка и HAVING.",
                minutes=11,
                theory=[
                    h("Считаем строки и суммы"),
                    p(
                        "Агрегатные функции сворачивают много строк в одно значение: "
                        "`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`. Без группировки они дают одну строку "
                        "на весь результат."
                    ),
                    code(
                        """SELECT
  COUNT(*) AS total,
  SUM(price) AS revenue,
  AVG(price) AS average_price
FROM orders;""",
                        lang="sql",
                        title="Общая статистика",
                    ),
                    h("GROUP BY"),
                    p(
                        "`GROUP BY` делит строки на группы. Агрегат считается внутри каждой группы. "
                        "В SELECT можно выводить только колонки группировки и агрегаты."
                    ),
                    code(
                        """SELECT
  category,
  COUNT(*) AS products_count,
  AVG(price) AS average_price
FROM products
GROUP BY category;""",
                        lang="sql",
                        title="Статистика по категориям",
                    ),
                    h("HAVING"),
                    p(
                        "`WHERE` фильтрует строки до группировки, `HAVING` — уже готовые группы."
                    ),
                    code(
                        """SELECT category, COUNT(*) AS total
FROM products
WHERE price > 0
GROUP BY category
HAVING COUNT(*) >= 3;""",
                        lang="sql",
                        title="Только крупные категории",
                    ),
                    note(
                        "Порядок выполнения запроса: `FROM` → `WHERE` → `GROUP BY` → `HAVING` "
                        "→ `SELECT` → `ORDER BY` → `LIMIT`. Поэтому псевдоним из SELECT не всегда "
                        "доступен в WHERE.",
                    ),
                ],
                tasks=[
                    task(
                        "Количество товаров",
                        "Посчитайте общее число строк в таблице `products`.",
                        "",
                        [],
                        difficulty=1,
                    ),
                    task(
                        "Средняя цена",
                        "Выведите среднюю цену товаров по каждой категории.",
                        "",
                        [],
                        difficulty=2,
                    ),
                    task(
                        "Категории с условием",
                        "Оставьте только категории, где больше 5 товаров.",
                        "",
                        [],
                        difficulty=2,
                    ),
                ],
            ),
            lesson(
                slug="joins",
                title="JOIN",
                summary="INNER и LEFT JOIN, ON, алиасы и связи многие-ко-многим.",
                minutes=12,
                theory=[
                    h("Данные в нескольких таблицах"),
                    p(
                        "Внешний ключ хранит ссылку на строку другой таблицы. Чтобы получить "
                        "данные сразу из двух таблиц, используют `JOIN` и условие `ON`."
                    ),
                    code(
                        """SELECT
  orders.id,
  users.name,
  orders.total
FROM orders
JOIN users ON users.id = orders.user_id;""",
                        lang="sql",
                        title="INNER JOIN",
                    ),
                    p(
                        "`INNER JOIN` оставляет только совпавшие пары. `LEFT JOIN` сохраняет все "
                        "строки левой таблицы, а справа подставляет NULL, если пары нет."
                    ),
                    code(
                        """SELECT
  users.name,
  orders.id AS order_id
FROM users
LEFT JOIN orders ON orders.user_id = users.id;""",
                        lang="sql",
                        title="LEFT JOIN",
                    ),
                    note(
                        "Условие в `ON` и условие в `WHERE` — не одно и то же для LEFT JOIN. "
                        "Фильтр по правой таблице в WHERE может превратить LEFT JOIN в INNER JOIN.",
                    ),
                    h("Многие-ко-многим"),
                    p(
                        "Для связи многие-ко-многим создают промежуточную таблицу. "
                        "Например, `post_tags(post_id, tag_id)`, а затем два JOIN."
                    ),
                    code(
                        """SELECT posts.title, tags.name
FROM posts
JOIN post_tags ON post_tags.post_id = posts.id
JOIN tags ON tags.id = post_tags.tag_id;""",
                        lang="sql",
                        title="Статьи и теги",
                    ),
                ],
                tasks=[
                    task(
                        "Заказы с именами",
                        "Выведите id заказа и имя пользователя через JOIN.",
                        "",
                        [],
                        difficulty=2,
                    ),
                    task(
                        "Пользователи без заказов",
                        "Найдите пользователей, у которых нет ни одного заказа.",
                        "",
                        [],
                        hint="LEFT JOIN и IS NULL по правой таблице.",
                        difficulty=3,
                    ),
                    task(
                        "Статьи с тегами",
                        "Соберите пары «статья — тег» через промежуточную таблицу.",
                        "",
                        [],
                        difficulty=2,
                    ),
                ],
            ),
            lesson(
                slug="subqueries",
                title="Подзапросы и CTE",
                summary="Подзапрос в SELECT, IN, EXISTS и WITH.",
                minutes=11,
                theory=[
                    h("Запрос внутри запроса"),
                    p(
                        "Подзапрос возвращает значение или набор строк, который использует внешний "
                        "запрос. Скалярный подзапрос возвращает ровно одно значение."
                    ),
                    code(
                        """SELECT name, price
FROM products
WHERE price > (
  SELECT AVG(price) FROM products
);""",
                        lang="sql",
                        title="Дороже среднего",
                    ),
                    h("IN и EXISTS"),
                    p(
                        "`IN` проверяет вхождение в набор. `EXISTS` проверяет, вернул ли подзапрос "
                        "хотя бы одну строку; часто его используют с коррелированным подзапросом."
                    ),
                    code(
                        """SELECT name
FROM users
WHERE id IN (
  SELECT user_id FROM orders WHERE total > 10000
);

SELECT name
FROM users u
WHERE EXISTS (
  SELECT 1 FROM orders o WHERE o.user_id = u.id
);""",
                        lang="sql",
                        title="IN и EXISTS",
                    ),
                    h("CTE через WITH"),
                    p(
                        "Общее табличное выражение (`WITH`) выносит подзапрос в именованный блок. "
                        "Так запрос проще читать и разбивать на шаги."
                    ),
                    code(
                        """WITH expensive AS (
  SELECT * FROM products WHERE price > 5000
)
SELECT category, COUNT(*) AS total
FROM expensive
GROUP BY category;""",
                        lang="sql",
                        title="WITH",
                    ),
                    note(
                        "Подзапросы не обязаны быть быстрее JOIN. Смотрите на план запроса и "
                        "измеряйте на реальных данных, а не угадывайте.",
                    ),
                ],
                tasks=[
                    task(
                        "Дороже среднего",
                        "Выведите товары, цена которых выше средней по таблице.",
                        "",
                        [],
                        difficulty=2,
                    ),
                    task(
                        "Пользователи с заказами",
                        "Найдите имена пользователей, у которых есть хотя бы один заказ.",
                        "",
                        [],
                        difficulty=2,
                    ),
                    task(
                        "CTE для отчёта",
                        "Сначала выберите дорогие товары через WITH, затем посчитайте их по категориям.",
                        "",
                        [],
                        difficulty=3,
                    ),
                ],
            ),
            lesson(
                slug="changes",
                title="INSERT, UPDATE, DELETE",
                summary="Изменение данных, DDL и транзакции.",
                minutes=12,
                theory=[
                    h("Добавление строк"),
                    p(
                        "`INSERT INTO` добавляет запись. Колонки и значения перечисляют в одном "
                        "порядке. Если колонка не указана, сработает значение по умолчанию."
                    ),
                    code(
                        """INSERT INTO users (name, email)
VALUES ('Аня', 'anya@example.com');""",
                        lang="sql",
                        title="INSERT",
                    ),
                    h("Обновление и удаление"),
                    p(
                        "`UPDATE` меняет существующие строки, `DELETE` удаляет. Всегда проверяйте "
                        "`WHERE`: без него изменение затронет всю таблицу."
                    ),
                    code(
                        """UPDATE products
SET price = price * 1.1
WHERE category = 'books';

DELETE FROM sessions
WHERE created_at < '2026-01-01';""",
                        lang="sql",
                        title="UPDATE и DELETE",
                    ),
                    note(
                        "Перед массовым UPDATE или DELETE выполните такой же SELECT с тем же WHERE "
                        "и убедитесь, что затрагиваются нужные строки. Для важных операций "
                        "используйте транзакцию.",
                        tone="warn",
                    ),
                    h("Таблицы и ограничения"),
                    p(
                        "DDL создаёт структуру: `CREATE TABLE`, `ALTER TABLE`, `DROP TABLE`. "
                        "Ограничения защищают данные: `PRIMARY KEY`, `NOT NULL`, `UNIQUE`, "
                        "`CHECK`, `FOREIGN KEY`."
                    ),
                    code(
                        """CREATE TABLE products (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  price NUMERIC NOT NULL CHECK (price >= 0),
  category TEXT
);""",
                        lang="sql",
                        title="CREATE TABLE",
                    ),
                    h("Транзакции"),
                    p(
                        "`BEGIN` начинает транзакцию, `COMMIT` фиксирует изменения, `ROLLBACK` "
                        "отменяет. Если посередине произошла ошибка, база не должна остаться "
                        "в полусобранном состоянии."
                    ),
                    code(
                        """BEGIN;
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;
COMMIT;""",
                        lang="sql",
                        title="Перевод между счетами",
                    ),
                ],
                tasks=[
                    task(
                        "Новый пользователь",
                        "Добавьте пользователя с именем `Ира` и email `ira@example.com`.",
                        "",
                        [],
                        difficulty=1,
                    ),
                    task(
                        "Поднять цены",
                        "Увеличьте цену всех товаров категории `books` на 10%.",
                        "",
                        [],
                        difficulty=2,
                    ),
                    task(
                        "Безопасное удаление",
                        "Как проверить, какие строки будут удалены, перед выполнением DELETE?",
                        "",
                        [],
                        difficulty=2,
                    ),
                ],
            ),
        ],
    },
]
