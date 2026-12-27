USE scooter_analytics;

-- Временно отключаем безопасный режим MySQL для DELETE без PK (临时关闭安全更新模式 / Línshí guānbì ānquán gēngxīn móshì)
SET SQL_SAFE_UPDATES = 0;

-- Удаляем дубликаты, оставляя самую раннюю запись (min trip_id) (删除重复行程，保留最早记录 / Shānchú chóngfù xíngchéng)
DELETE t1
FROM trips t1
JOIN trips t2
  ON t1.user_id = t2.user_id
 AND t1.start_time = t2.start_time
 AND t1.end_time = t2.end_time
 AND t1.trip_id > t2.trip_id;

-- Возвращаем безопасный режим обратно (重新开启安全更新模式 / Chóngxīn kāiqǐ ānquán gēngxīn móshì)
SET SQL_SAFE_UPDATES = 1;

-- Создаём составной UNIQUE INDEX для защиты от дублей в будущем (创建组合唯一索引防止重复写入 / Chuàngjiàn zǔhé wéiyī suǒyǐn)
ALTER TABLE trips
ADD UNIQUE INDEX uq_trips_business_key (user_id, start_time, end_time);

-- Тест идемпотентной загрузки: повторная вставка просто игнорируется (测试幂等写入：重复记录会被忽略 / Cèshì mìděng xiěrù)
INSERT IGNORE INTO trips (user_id, start_time, end_time, fare, status)
VALUES (1, '2026-02-05 08:00:00', '2026-02-05 08:20:00', 18.00, 'completed');
