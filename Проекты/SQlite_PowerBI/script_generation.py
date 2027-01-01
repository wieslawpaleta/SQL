import random  # Подключаем модуль случайных чисел (导入随机数模块 / dàorù suíjīshù mókuài — нужен для имитации поведения игроков)
import sqlite3  # Подключаем встроенный драйвер SQLite (导入内置 SQLite 驱动 / dàorù nèizhì SQLite qūdòng — для работы с базой .db)
from datetime import datetime, timedelta  # Работа с датами и интервалами (日期与时间差模块 / rìqī yǔ shíjiānchà mókuài — для сдвига дней D1/D7)
from pathlib import Path  # Удобная работа с путями к файлам (路径处理模块 / lùjìng chǔlǐ mókuài — кроссплатформенные пути)

DB_PATH = Path("game_telemetry.db")  # Имя файла базы данных SQLite (数据库文件名 / shùjùkù wénjiànmíng — создастся в текущей папке)
NUM_PLAYERS = 10_000  # Количество игроков для генерации (生成玩家总数 / shēngchéng wánjiā zǒngshù — подчёркивание просто для читаемости)
SEED = 42  # Фиксируем зерно генератора (固定随机种子 / gùdìng suíjī zhǒngzǐ — чтобы при перезапуске данные были воспроизводимыми)


def init_schema(conn: sqlite3.Connection) -> None:  # Функция создания таблиц (建表函数 / jiànbiǎo hánshù — conn это открытое соединение с БД)
    cursor = conn.cursor()  # Создаём курсор (创建游标 / chuàngjiàn yóubiāo — объект, через который отправляем SQL-команды)
    cursor.execute("PRAGMA foreign_keys = ON;")  # Включаем контроль внешних ключей (启用外键检查 / qǐyòng wàijiàn jiǎnchá)
    cursor.execute("DROP TABLE IF EXISTS purchases;")  # Удаляем старую таблицу покупок (删旧订单表 / shān jiù dìngdān biǎo — для чистого перезапуска)
    cursor.execute("DROP TABLE IF EXISTS sessions;")  # Удаляем старую таблицу сессий (删旧会话表 / shān jiù huìhuà biǎo)
    cursor.execute("DROP TABLE IF EXISTS players;")  # Удаляем старую таблицу игроков (删旧玩家表 / shān jiù wánjiā biǎo)

    cursor.execute("""
        CREATE TABLE players (
            player_id INTEGER PRIMARY KEY,  -- ID игрока (玩家编号 / wánjiā biānhào)
            country TEXT NOT NULL,  -- Страна (国家 / guójiā)
            signup_date TEXT NOT NULL,  -- Дата регистрации (注册日期 / zhùcè rìqī)
            acquisition_channel TEXT NOT NULL  -- Канал привлечения (获客渠道 / huòkè qúdào)
        );
    """)  # Выполняем DDL-запрос создания players (执行建表语句 / zhíxíng jiànbiǎo yǔjù)

    cursor.execute("""
        CREATE TABLE sessions (
            session_id INTEGER PRIMARY KEY,  -- ID сессии (会话编号 / huìhuà biānhào)
            player_id INTEGER NOT NULL,  -- Ссылка на игрока (关联玩家编号 / guānlián wánjiā biānhào)
            session_start TEXT NOT NULL,  -- Старт сессии (会话开始时间 / huìhuà kāishǐ shíjiān)
            duration_min INTEGER NOT NULL,  -- Длительность в минутах (时长分钟数 / shícháng fēnzhōngshù)
            completed_match INTEGER NOT NULL,  -- Завершён ли матч (是否完成对局 / shìfǒu wánchéng duìjú)
            FOREIGN KEY (player_id) REFERENCES players(player_id)  -- Связь с players (外键关联 / wàijiàn guānlián)
        );
    """)  # Создаём таблицу сессий (创建会话表 / chuàngjiàn huìhuà biǎo)

    cursor.execute("""
        CREATE TABLE purchases (
            purchase_id INTEGER PRIMARY KEY,  -- ID покупки (订单编号 / dìngdān biānhào)
            player_id INTEGER NOT NULL,  -- Покупатель (购买者编号 / gòumǎizhě biānhào)
            purchase_date TEXT NOT NULL,  -- Дата покупки (购买日期 / gòumǎi rìqī)
            amount_usd REAL NOT NULL,  -- Сумма в USD (美元金额 / měiyuán jíné)
            item_type TEXT NOT NULL,  -- Тип товара (道具类型 / dàojù lèixíng)
            FOREIGN KEY (player_id) REFERENCES players(player_id)  -- Связь с players (外键关联 / wàijiàn guānlián)
        );
    """)  # Создаём таблицу покупок (创建订单表 / chuàngjiàn dìngdān biǎo)
    conn.commit()  # Фиксируем изменения на диске (提交事务 / tíjiāo shìwù — без commit данные не сохранятся)


def generate_data() -> tuple[list[tuple], list[tuple], list[tuple]]:  # Возвращает 3 списка кортежей (返回三张表数据 / fǎnhuí sān zhāng biǎo shùjù)
    rng = random.Random(SEED)  # Изолированный генератор случайных чисел (独立随机数器 / dúlì suíjīshùqì)

    countries = ["US", "DE", "CN", "PL", "BR", "JP"]  # Список стран (国家列表 / guójiā lièbiǎo)
    country_weights = [0.28, 0.14, 0.22, 0.08, 0.13, 0.15]  # Веса стран (国家权重 / guójiā quánzhòng — сумма около 1.0)

    channels = ["Paid_Ads", "Organic", "Referral", "Influencer"]  # Каналы (渠道列表 / qúdào lièbiǎo)
    channel_weights = [0.45, 0.30, 0.15, 0.10]  # Веса каналов (渠道权重 / qúdào quánzhòng)

    end_date = datetime(2026, 12, 30)  # Конец окна наблюдений (观测截止日期 / guāncè jiézhǐ rìqī)
    window_days = 60  # Окно регистраций в днях (注册时间跨度 / zhùcè shíjiān kuàdù)

    players_rows = []  # Буфер строк для players (玩家数据缓冲区 / wánjiā shùjù huǎnchōngqū)
    sessions_rows = []  # Буфер строк для sessions (会话数据缓冲区 / huìhuà shùjù huǎnchōngqū)
    purchases_rows = []  # Буфер строк для purchases (订单数据缓冲区 / dìngdān shùjù huǎnchōngqū)

    session_id = 1  # Счётчик сессий (会话自增编号 / huìhuà zìzēng biānhào)
    purchase_id = 1  # Счётчик покупок (订单自增编号 / dìngdān zìzēng biānhào)

    for player_id in range(1, NUM_PLAYERS + 1):  # Цикл по всем 10 000 игрокам (遍历全部玩家 / biànlì quánbù wánjiā)
        country = rng.choices(countries, weights=country_weights, k=1)[0]  # Выбираем страну с учётом веса (按权重抽国家 / àn quánzhòng chōu guójiā)
        channel = rng.choices(channels, weights=channel_weights, k=1)[0]  # Выбираем канал (按权重抽渠道 / àn quánzhòng chōu qúdào)

        offset_days = rng.randint(0, window_days - 1)  # Случайный сдвиг регистрации (随机注册偏移 / suíjī zhùcè piānyí)
        signup_dt = end_date - timedelta(days=offset_days)  # Дата регистрации (注册日期 / zhùcè rìqī)
        signup_str = signup_dt.strftime("%Y-%m-%d")  # Форматируем в строку YYYY-MM-DD (转字符串 / zhuǎn zìfúchuàn)

        players_rows.append((player_id, country, signup_str, channel))  # Добавляем игрока (追加玩家记录 / zhuījiā wánjiā jìlù)

        # Базовая склонность к возврату зависит от канала (渠道留存倾向 / qúdào liúcún qīngxiàng)
        channel_boost = {"Organic": 0.08, "Referral": 0.06, "Influencer": 0.04, "Paid_Ads": 0.0}[channel]  # Словарь-lookup (字典映射 / zìdiǎn yìngshè)

        max_age = (end_date.date() - signup_dt.date()).days  # Сколько дней прошло до конца окна (距今天数 / jùjīn tiānshù)

        # D0: первая сессия в день регистрации (首日必有会话 / shǒurì bì yǒu huìhuà)
        active_offsets = [0]  # Список дней активности относительно signup_date (活跃天数列表 / huóyuè tiānshù lièbiǎo)

        # Имитируем возвраты на D1, D7 и случайные дни (模拟留存与回流 / mónǐ liúcún yǔ huíliú)
        if max_age >= 1 and rng.random() < (0.36 + channel_boost):  # Вероятность D1 ~36–44% (D1 留存概率 / D1 liúcún gàilǜ)
            active_offsets.append(1)  # Добавляем день D1 (加入 D1 / jiārù D1)
        if max_age >= 7 and rng.random() < (0.14 + channel_boost * 0.5):  # Вероятность D7 ~14–18% (D7 留存概率 / D7 liúcún gàilǜ)
            active_offsets.append(7)  # Добавляем день D7 (加入 D7 / jiārù D7)

        for d in range(2, min(max_age + 1, 30)):  # Дополнительные дни активности (额外活跃日 / éwài huóyuè rì)
            if d != 7 and rng.random() < 0.05:  # Небольшой шум активности (随机活跃噪声 / suíjī huóyuè zàoshēng)
                active_offsets.append(d)  # Добавляем день (加入天数 / jiārù tiānshù)

        for d in sorted(set(active_offsets)):  # Убираем дубликаты дней и сортируем (去重并排序 / qùchòng bìng páixù)
            sess_count = rng.randint(1, 2)  # 1–2 сессии за день (每日会话数 / měirì huìhuàshù)
            for _ in range(sess_count):  # Генерируем сессии (生成会话 / shēngchéng huìhuà)
                start_dt = signup_dt + timedelta(days=d, hours=rng.randint(0, 23), minutes=rng.randint(0, 59))  # Время старта (开始时间 / kāishǐ shíjiān)
                duration = max(3, int(rng.gauss(28, 14)))  # Длительность по нормальному закону (正态分布时长 / zhèngtài fēnbù shícháng)
                completed = 1 if rng.random() < 0.72 else 0  # Успешный матч ~72% (完赛概率 / wánsài gàilǜ)
                sessions_rows.append((session_id, player_id, start_dt.strftime("%Y-%m-%d %H:%M:%S"), duration, completed))  # Сохраняем сессию (存入会话 / cúnrù huìhuà)
                session_id += 1  # Увеличиваем ID (递增编号 / dìzēng biānhào)

        # Монетизация: ~6% игроков платят, среди них есть редкие «киты» (内购模拟 / nèigòu mónǐ)
        if rng.random() < 0.06:  # Конверсия в платящего ~6% (付费转化率 / fùfèi zhuǎnhuàlǜ)
            num_purchases = rng.choices([1, 2, 3, 5], weights=[0.65, 0.22, 0.10, 0.03], k=1)[0]  # Число покупок (订单数 / dìngdānshù)
            is_whale = rng.random() < 0.05  # Флаг «кита» (是否大 R / shìfǒu dà R)
            for _ in range(num_purchases):  # Генерируем заказы (生成订单 / shēngchéng dìngdān)
                p_day = rng.randint(0, max_age)  # День покупки после регистрации (购买偏移天数 / gòumǎi piānyí tiānshù)
                p_date = (signup_dt + timedelta(days=p_day)).strftime("%Y-%m-%d")  # Строка даты (日期字符串 / rìqī zìfúchuàn)
                if is_whale:  # Крупные пакеты (大额礼包 / dà'é lǐbāo)
                    item_type, amount = rng.choice([("gems", 99.99), ("bundle", 199.99)])  # Дорогой товар (高价道具 / gāojià dàojù)
                else:  # Обычные покупки (常规内购 / chángguī nèigòu)
                    item_type, amount = rng.choice([("battle_pass", 9.99), ("skin", 4.99), ("gems", 19.99)])  # Базовый прайс (基础定价 / jīchǔ dìngjià)
                purchases_rows.append((purchase_id, player_id, p_date, amount, item_type))  # Сохраняем покупку (存入订单 / cúnrù dìngdān)
                purchase_id += 1  # Увеличиваем ID (递增编号 / dìzēng biānhào)

    return players_rows, sessions_rows, purchases_rows  # Возвращаем готовые списки (返回数据 / fǎnhuí shùjù)


def main() -> None:  # Точка входа программы (主函数 / zhǔhánshù)
    players_rows, sessions_rows, purchases_rows = generate_data()  # Генерируем таблицы в памяти (内存生成数据 / nèicún shēngchéng shùjù)

    with sqlite3.connect(DB_PATH) as conn:  # Контекстный менеджер сам закроет соединение (上下文自动关连接 / shàngxiàwén zìdòng guān liánjiē)
        init_schema(conn)  # Создаём таблицы (初始化表结构 / chūshǐhuà biǎojiégòu)
        cur = conn.cursor()  # Берём курсор (获取游标 / huòqǔ yóubiāo)

        cur.executemany(  # Пакетная вставка в players (批量插入玩家 / pīliàng chārù wánjiā — намного быстрее цикла execute)
            "INSERT INTO players (player_id, country, signup_date, acquisition_channel) VALUES (?, ?, ?, ?);",
            players_rows,  # Передаём список кортежей (传入数据列表 / chuánrù shùjù lièbiǎo)
        )
        cur.executemany(  # Пакетная вставка в sessions (批量插入会话 / pīliàng chārù huìhuà)
            "INSERT INTO sessions (session_id, player_id, session_start, duration_min, completed_match) VALUES (?, ?, ?, ?, ?);",
            sessions_rows,
        )
        cur.executemany(  # Пакетная вставка в purchases (批量插入订单 / pīliàng chārù dìngdān)
            "INSERT INTO purchases (purchase_id, player_id, purchase_date, amount_usd, item_type) VALUES (?, ?, ?, ?, ?);",
            purchases_rows,
        )
        conn.commit()  # Сохраняем транзакцию (提交事务 / tíjiāo shìwù)

    print(f"Готово! Игроков: {len(players_rows)}, сессий: {len(sessions_rows)}, покупок: {len(purchases_rows)}")  # Отчёт в консоль (打印统计 / dǎyìn tǒngjì)


if __name__ == "__main__":  # Запускаем только при прямом вызове файла (仅直接运行时执行 / jǐn zhíjiē yùnxíng shí zhíxíng)
    main()  # Вызываем main() (调用主函数 / diàoyòng zhǔhánshù)
