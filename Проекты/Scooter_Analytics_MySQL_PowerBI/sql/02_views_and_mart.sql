USE scooter_analytics;

-- Создаём или обновляем представление чистых поездок (创建或更新清洗视图 / Chuàngjiàn huò gēngxīn qīngxǐ shìtú)
CREATE OR REPLACE VIEW v_clean_trips AS
SELECT
    t.trip_id,
    t.user_id,
    u.city,
    -- Дата поездки без времени (仅保留日期 / Jǐn bǎoliú rìqī)
    DATE(t.start_time) AS trip_date,
    -- Час начала поездки для графика часов пик (提取开始小时用于高峰分析 / Tíqǔ kāishǐ xiǎoshí)
    HOUR(t.start_time) AS start_hour,
    -- Длительность в минутах (计算骑行分钟数 / Jìsuàn qíxíng fēnzhōngshù)
    TIMESTAMPDIFF(MINUTE, t.start_time, t.end_time) AS duration_minutes,
    t.fare,
    -- Цена одной минуты поездки (计算每分钟单价 / Jìsuàn měi fēnzhōng dānjià)
    ROUND(t.fare / TIMESTAMPDIFF(MINUTE, t.start_time, t.end_time), 2) AS fare_per_minute
FROM trips t
-- Присоединяем город из таблицы пользователей (关联用户表获取城市 / Guānlián yònghù biǎo huòqǔ chéngshì)
JOIN users u ON t.user_id = u.user_id
-- Оставляем только завершённые поездки с ценой > 0 и нормальным временем (过滤异常数据 / Guòlǜ yìcháng shùjù)
WHERE t.status = 'completed'
  AND t.fare > 0
  AND t.end_time > t.start_time;

-- Создаём витрину по городам (сохраняем города без поездок через LEFT JOIN) (创建城市集市视图 / Chuàngjiàn chéngshì jíshì shìtú)
CREATE OR REPLACE VIEW v_city_mart AS
SELECT
    u.city,
    -- Количество уникальных пользователей в городе (该城市用户数 / Gāi chéngshì yònghùshù)
    COUNT(DISTINCT u.user_id) AS active_users,
    -- Количество поездок (если нет, подставляем 0) (行程数，空值转为 0 / Xíngchéngshù, kōngzhí zhuǎnwéi 0)
    COALESCE(COUNT(v.trip_id), 0) AS total_trips,
    -- Суммарная выручка (总营收，空值转为 0 / Zǒng yíngshōu, kōngzhí zhuǎnwéi 0)
    COALESCE(ROUND(SUM(v.fare), 2), 0.00) AS total_revenue,
    -- Средний чек (平均客单价 / Píngjūn kèdānjià)
    COALESCE(ROUND(AVG(v.fare), 2), 0.00) AS avg_fare,
    -- Средняя длительность (平均时长 / Píngjūn shícháng)
    COALESCE(ROUND(AVG(v.duration_minutes), 2), 0.00) AS avg_duration_min
FROM users u
-- LEFT JOIN сохраняет Gdansk, даже если у него 0 поездок (LEFT JOIN 保留无行程城市 / LEFT JOIN bǎoliú wú xíngchéng chéngshì)
LEFT JOIN v_clean_trips v ON u.user_id = v.user_id
GROUP BY u.city;
