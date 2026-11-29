-- Переключаемся на базу данных JiraPortfolioDB (Przełączamy się na bazę danych JiraPortfolioDB)
USE JiraPortfolioDB;
-- Завершаем пакет команд перед созданием представления (Kończymy partię poleceń przed utworzeniem widoku)
GO

-- Создаем или обновляем представление vw_PowerBI_JiraAnalytics для Power BI (Tworzymy lub aktualizujemy widok vw_PowerBI_JiraAnalytics dla Power BI)
CREATE OR ALTER VIEW dbo.vw_PowerBI_JiraAnalytics
-- Начало тела запроса представления (Początek treści zapytania widoku)
AS
SELECT
    -- Уникальный ID задачи (Unikalne ID zgłoszenia)
    IssueId,
    -- Ключ задачи, например DP-1 (Klucz zgłoszenia, np. DP-1)
    IssueKey,
    -- Название задачи (Nazwa/podsumowanie zadania)
    Summary,
    -- Тип задачи: Story, Błąd w programie, Zadanie (Typ zgłoszenia: Story, Błąd w programie, Zadanie)
    IssueType,
    -- Текущий статус (Aktualny status)
    Status,
    -- Категория статуса (Kategoria statusu)
    StatusCategory,
    -- Числовой флаг: 1 если задача закрыта ('Gotowe'), иначе 0 — удобно для средних и процентов в Power BI (Flaga liczbowa: 1 jeśli zadanie jest 'Gotowe', w przeciwnym razie 0 — wygodne do średnich i procentów w Power BI)
    CASE
        WHEN Status = N'Gotowe' THEN 1
        ELSE 0
    END AS IsCompleted,
    -- Приоритет задачи (Priorytet zadania)
    Priority,
    -- Исполнитель (Osoba przypisana)
    Assignee,
    -- Спринт (Sprint)
    SprintName,
    -- Оценка в Story Points (Estymacja w Story Points)
    StoryPoints,
    -- Первоначальная оценка в часах (Pierwotne oszacowanie w godzinach)
    OriginalEstimateHours,
    -- Делим задачи на группы по трудозатратам на основе часов (Dzielimy zadania na grupy pracochłonności na podstawie godzin)
    CASE
        WHEN OriginalEstimateHours IS NULL THEN N'Brak estymacji'
        WHEN OriginalEstimateHours <= 4 THEN N'Małe (<= 4h)'
        WHEN OriginalEstimateHours <= 40 THEN N'Średnie (4h - 40h)'
        ELSE N'Duże (> 40h)'
    END AS EffortBucket,
    -- Дата создания (Data utworzenia)
    CreatedAt,
    -- Дата обновления (Data aktualizacji)
    UpdatedAt,
    -- Разница в часах между обновлением и созданием (Różnica w godzinach między aktualizacją a utworzeniem)
    HoursBetweenCreateAndUpdate
-- Берем данные из нашей очищенной таблицы (Pobieramy dane z naszej oczyszczonej tabeli)
FROM dbo.Clean_JiraIssues;
-- Завершаем пакет команд (Kończymy partię poleceń)
GO

-- Проверяем работу представления (Sprawdzamy działanie widoku)
SELECT *
-- Указываем имя представления (Podajemy nazwę widoku)
FROM dbo.vw_PowerBI_JiraAnalytics;