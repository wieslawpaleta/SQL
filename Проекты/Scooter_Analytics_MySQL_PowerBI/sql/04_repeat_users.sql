USE scooter_analytics;

-- Считаем число поездок, выручку и сегмент каждого пользователя (统计用户行程数、营收与复购标签 / Tǒngjì yònghù fùgòu)
SELECT
    user_id,
    city,
    COUNT(*) AS trips_count,
    ROUND(SUM(fare), 2) AS user_revenue,
    -- Если 2+ поездки — повторный пользователь (2 次及以上标记为复购用户 / 2 cì jí yǐshàng wéi fùgòu yònghù)
    CASE
        WHEN COUNT(*) >= 2 THEN 'repeat_user'
        ELSE 'one_time_user'
    END AS user_segment
FROM v_clean_trips
GROUP BY user_id, city
ORDER BY trips_count DESC, user_revenue DESC;
