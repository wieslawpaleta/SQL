# Scooter Analytics — Trips & Revenue (MySQL + Power BI)

## 📌 О проекте / 项目简介 (Xiàngmù jiǎnjiè)
End-to-end портфолио-проект по аналитике сервиса аренды электросамокатов. Реализует полный цикл работы с данными: от проектирования реляционной схемы и очистки «грязных» записей в **MySQL** до построения интерактивного дашборда в **Power BI**.

这是一个端到端的电动滑板车租赁分析作品集项目。覆盖了从 **MySQL** 关系型表结构设计、脏数据清洗，到 **Power BI** 交互式看板搭建的完整数据链路。
*(Zhè shì yí gè duān-dào-duān de diàndòng huábǎnchē zūlìn fēnxī zuòpǐnjí xiàngmù. Fùgài le cóng MySQL guānxìxíng biǎo jiégòu shèjì, zāng shùjù qīngxǐ, dào Power BI jiāohùshì kànbǎn dājiàn de wánzhěng shùjù liànlù.)*

![Dashboard Overview](assets/dashboard_overview.png)

## 🏗 Архитектура данных / 数据架构 (Shùjù jiàgòu)
`Raw Tables (users, trips)` → `Cleaned Layer (v_clean_trips)` → `Data Mart (v_city_mart)` → `BI Layer (Power BI)`

* **Raw Layer**: исходные таблицы `users` и `trips` с первичными/внешними ключами (`PK`/`FK`).
  *(原始层：包含主键/外键的 `users` 和 `trips` 表。 / Yuánshǐ céng: bāohán zhǔjiàn/wàijiàn de users hé trips biǎo.)*
* **Data Quality & Idempotency**: удаление дубликатов и защита от повторной загрузки через составной `UNIQUE INDEX` (`uq_trips_business_key`) и `INSERT IGNORE`.
  *(数据质量与幂等性：去重并通过组合唯一索引 `UNIQUE INDEX` 与 `INSERT IGNORE` 防止重复写入。 / Shùjù zhìliàng yǔ mìděngxìng: qùchóng bìng tōngguò zǔhé wéiyī suǒyǐn fángzhǐ chóngfù xiěrù.)*
* **Cleaned View (`v_clean_trips`)**: фильтрация отмен и некорректных поездок, расчёт длительности (`TIMESTAMPDIFF`) и цены минуты.
  *(清洗视图：过滤取消及异常行程，计算时长与每分钟单价。 / Qīngxǐ shìtú: guòlǜ qǔxiāo jí yìcháng xíngchéng, jìsuàn shícháng yǔ měi fēnzhōng dānjià.)*
* **Data Mart (`v_city_mart`)**: агрегация по городам с сохранением городов без поездок через `LEFT JOIN` и `COALESCE`.
  *(数据集市：按城市聚合，使用 `LEFT JOIN` 与 `COALESCE` 保留无行程城市。 / Shùjù jíshì: àn chéngshì jùhé, shǐyòng LEFT JOIN yǔ COALESCE bǎoliú wú xíngchéng chéngshì.)*

## 📊 Ключевые метрики (DAX) / 核心指标 (Héxīn zhǐbiāo)
* **Total Revenue** — общая выручка (`55,00`) / 总营收
* **Total Trips** — количество чистых поездок (`4`) / 有效行程总数
* **Avg Fare** — средний чек (`13,75`) / 平均客单价
* **Avg Duration Min** — средняя длительность в минутах (`17,50`) / 平均骑行时长（分钟）

## 🛠 Стек технологий / 技术栈 (Jìshù zhàn)
* **Database & ETL**: MySQL, SQL (`VIEW`, `LEFT JOIN`, `COALESCE`, `TIMESTAMPDIFF`, `UNIQUE INDEX`, `INSERT IGNORE`)
* **BI & Visualization**: Power BI Desktop, Power Query, DAX

## 🚀 Как запустить / 如何运行 (Rúhé yùnxíng)
1. Выполните SQL-скрипты из папки `sql/` в MySQL Workbench (по порядку от `01` до `04`).
   *(在 MySQL Workbench 中按顺序运行 `sql/` 目录下的脚本 `01`–`04`。 / Zài MySQL Workbench zhōng àn shùnxù yùnxíng sql/ mùlù xià de jiǎoběn.)*
2. Откройте `powerbi/scooter_analytics.pbix` в Power BI Desktop.
   *(在 Power BI Desktop 中打开 `powerbi/scooter_analytics.pbix`。 / Zài Power BI Desktop zhōng dǎkāi wénjiàn.)*
3. При необходимости обновите учётные данные подключения к локальному MySQL (`127.0.0.1`, тип **Database**).
   *(如需，更新本地 MySQL 的 **Database** 登录凭证。 / Rúxū, gēngxīn běndì MySQL de Database dēnglù píngzhèng.)*
