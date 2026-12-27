-- Создаём базу данных, если её ещё нет (如果数据库不存在则创建 / Rúguǒ shùjùkù bù cúnzài zé chuàngjiàn)
CREATE DATABASE IF NOT EXISTS scooter_analytics;

-- Переключаемся на созданную базу данных (切换到该数据库 / Qiēhuàn dào gāi shùjùkù)
USE scooter_analytics;

-- Удаляем таблицы, если запускаем скрипт заново (如果重复运行则先删除旧表 / Rúguǒ chóngfù yùnxíng zé xiān shānchú jiùbiǎo)
DROP TABLE IF EXISTS trips;
DROP TABLE IF EXISTS users;

-- Создаём таблицу пользователей (创建用户表 / Chuàngjiàn yònghù biǎo)
CREATE TABLE users (
    -- Уникальный ID пользователя (用户唯一编号 / Yònghù wéiyī biānhào)
    user_id INT PRIMARY KEY,
    -- Город пользователя (用户所在城市 / Yònghù suǒzài chéngshì)
    city VARCHAR(50) NOT NULL,
    -- Дата регистрации (注册日期 / Zhùcè rìqī)
    signup_date DATE NOT NULL
);

-- Создаём таблицу поездок (创建行程表 / Chuàngjiàn xíngchéng biǎo)
CREATE TABLE trips (
    -- Уникальный ID поездки с автоувеличением (自增行程编号 / Zìzēng xíngchéng biānhào)
    trip_id INT AUTO_INCREMENT PRIMARY KEY,
    -- Кто совершил поездку (关联用户编号 / Guānlián yònghù biānhào)
    user_id INT NOT NULL,
    -- Время начала поездки (行程开始时间 / Xíngchéng kāishǐ shíjiān)
    start_time DATETIME NOT NULL,
    -- Время окончания поездки (行程结束时间 / Xíngchéng jiéshù shíjiān)
    end_time DATETIME NOT NULL,
    -- Стоимость поездки (行程费用 / Xíngchéng fèiyòng)
    fare DECIMAL(10, 2) NOT NULL,
    -- Статус поездки: завершена или отменена (行程状态：完成或取消 / Xíngchéng zhuàngtài: wánchéng huò qǔxiāo)
    status VARCHAR(20) NOT NULL,
    -- Внешний ключ на таблицу пользователей (外键关联用户表 / Wàijiàn guānlián yònghù biǎo)
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- Добавляем пользователей (включая Gdansk без поездок для проверки LEFT JOIN) (插入用户数据，含无行程的 Gdansk / Chārù yònghù shùjù)
INSERT INTO users (user_id, city, signup_date) VALUES
(1, 'Warsaw', '2026-01-10'),
(2, 'Warsaw', '2026-01-15'),
(3, 'Krakow', '2026-01-20'),
(4, 'Gdansk', '2026-01-25');

-- Добавляем поездки (есть «грязные»: отмена, нулевая цена, ошибка времени и дубликат) (插入含异常与重复的测试行程 / Chārù hán yìcháng yǔ chóngfù de cèshì xíngchéng)
INSERT INTO trips (user_id, start_time, end_time, fare, status) VALUES
(1, '2026-02-05 08:00:00', '2026-02-05 08:20:00', 18.00, 'completed'),
(2, '2026-02-05 09:10:00', '2026-02-05 09:25:00', 12.00, 'completed'),
(1, '2026-02-06 17:00:00', '2026-02-06 17:20:00', 16.00, 'completed'),
(3, '2026-02-07 18:00:00', '2026-02-07 18:15:00',  9.00, 'completed'),
-- Грязная запись 1: отменена (脏数据 1：已取消 / Zāng shùjù 1: yǐ qǔxiāo)
(2, '2026-02-06 12:00:00', '2026-02-06 12:10:00', 10.00, 'cancelled'),
-- Грязная запись 2: нулевая цена (脏数据 2：0 元费用 / Zāng shùjù 2: líng yuán fèiyòng)
(3, '2026-02-06 14:00:00', '2026-02-06 14:15:00',  0.00, 'completed'),
-- Грязная запись 3: конец раньше начала (脏数据 3：结束时间早于开始 / Zāng shùjù 3: shíjiān dàoguà)
(1, '2026-02-07 10:00:00', '2026-02-07 09:50:00', 15.00, 'completed'),
-- Грязная запись 4: дубликат первой поездки (脏数据 4：重复记录 / Zāng shùjù 4: chóngfù jìlù)
(1, '2026-02-05 08:00:00', '2026-02-05 08:20:00', 18.00, 'completed');
