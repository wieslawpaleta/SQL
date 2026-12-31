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
        signup_dt