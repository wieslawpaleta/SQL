-- Создаем новую базу данных с именем JiraPortfolioDB (Tworzymy nową bazę danych o nazwie JiraPortfolioDB)
CREATE DATABASE JiraPortfolioDB;
-- Команда GO говорит серверу: "выполни то, что написано выше, перед тем как идти дальше" (Polecenie GO mówi serwerowi: "wykonaj to, co napisano wyżej, zanim pójdziesz dalej")
GO

-- Переключаемся на работу именно внутри нашей новой базы данных (Przełączamy się na pracę dokładnie wewnątrz naszej nowej bazy danych)
USE JiraPortfolioDB;
-- Снова фиксируем выполнение команды (Ponownie zatwierdzamy wykonanie polecenia)
GO

-- Объявляем тестовую переменную с текстом даты из CSV (Deklarujemy zmienną testową z tekstem daty z CSV)
DECLARE @RawDateText NVARCHAR(100) = N'21/Nov/26 4:45 PM';

-- TRY_CAST пытается превратить текст в DATETIME2, а если формат не подойдет — вернет NULL вместо ошибки (TRY_CAST próbuje zamienić tekst na DATETIME2, a jeśli format nie pasuje — zwróci NULL zamiast błędu)
SELECT TRY_CAST(@RawDateText AS DATETIME2) AS ConvertedDate;

-- Переключаемся на базу данных JiraPortfolioDB (Przełączamy się na bazę danych JiraPortfolioDB)
USE JiraPortfolioDB;
-- Завершаем пакет команд перед следующим шагом (Kończymy partię poleceń przed następnym krokiem)
GO

-- Удаляем таблицу Clean_JiraIssues, если она уже была создана, чтобы пересобрать её с новыми колонками (Usuwamy tabelę Clean_JiraIssues, jeśli już istniała, aby przebudować ją z nowymi kolumnami)
DROP TABLE IF EXISTS dbo.Clean_JiraIssues;
-- Подтверждаем удаление (Zatwierdzamy usunięcie)
GO

-- Создаем расширенную очищенную таблицу Clean_JiraIssues (Tworzymy rozszerzoną, oczyszczoną tabelę Clean_JiraIssues)
SELECT
    -- Переводим ID задачи из текста в целое число INT (Zamieniamy ID zgłoszenia z tekstu na liczbę całkowitą INT)
    TRY_CAST(TRIM(Id_zgłoszenia) AS INT) AS IssueId,
    -- Убираем пробелы по краям ключа задачи, например 'DP-1' (Usuwamy spacje na brzegach klucza zgłoszenia, np. 'DP-1')
    TRIM(Klucz_zgłoszenia) AS IssueKey,
    -- Очищаем название задачи от лишних пробелов (Czyścimy nazwę/podsumowanie zadania ze zbędnych spacji)
    TRIM(Podsumowanie) AS Summary,
    -- Очищаем тип задачи (Czyścimy typ zgłoszenia)
    TRIM(Typ_zgłoszenia) AS IssueType,
    -- Очищаем статус (Czyścimy status)
    TRIM(Status) AS Status,
    -- Очищаем категорию статуса (Czyścimy kategorię statusu)
    TRIM(Kategoria_statusu) AS StatusCategory,
    -- Очищаем приоритет (Czyścimy priorytet)
    TRIM(Priorytet) AS Priority,
    -- Если исполнитель пустой или 'NULL', пишем 'Nieprzypisany' (Jeśli osoba przypisana jest pusta lub 'NULL', wpisujemy 'Nieprzypisany')
    CASE
        WHEN Osoba_przypisana IS NULL OR TRIM(Osoba_przypisana) = '' OR TRIM(Osoba_przypisana) = 'NULL'
            THEN N'Nieprzypisany'
        ELSE TRIM(Osoba_przypisana)
    END AS Assignee,
    -- Очищаем название спринта или ставим 'Brak sprintu', если пусто (Czyścimy nazwę sprintu lub ustawiamy 'Brak sprintu', gdy pusto)
    CASE
        WHEN Sprint IS NULL OR TRIM(Sprint) = '' OR TRIM(Sprint) = 'NULL'
            THEN N'Brak sprintu'
        ELSE TRIM(Sprint)
    END AS SprintName,
    -- Превращаем Story Points из текста в дробное число DECIMAL(5,1) (Zamieniamy Story Points z tekstu na liczbę dziesiętną DECIMAL(5,1))
    TRY_CAST(NULLIF(TRIM(Pole_niestandardowe_Story_Points), '') AS DECIMAL(5,1)) AS StoryPoints,
    -- Переводим первоначальную оценку из секунд в часы (3600 секунд = 1 час) и округляем до 2 знаков (Przeliczamy pierwotne oszacowanie z sekund na godziny (3600 s = 1 h) i zaokrąglamy do 2 miejsc)
    CAST(TRY_CAST(NULLIF(TRIM(Pierwotne_oszacowanie), '') AS FLOAT) / 3600.0 AS DECIMAL(10,2)) AS OriginalEstimateHours,
    -- Меняем 'lis' на 'Nov' и преобразуем дату создания в тип DATETIME2 (Podmieniamy 'lis' na 'Nov' i zamieniamy datę utworzenia na typ DATETIME2)
    TRY_CAST(REPLACE(TRIM(Utworzono), N'/lis/', N'/Nov/') AS DATETIME2) AS CreatedAt,
    -- Меняем 'lis' на 'Nov' и преобразуем дату обновления в тип DATETIME2 (Podmieniamy 'lis' na 'Nov' i zamieniamy datę aktualizacji na typ DATETIME2)
    TRY_CAST(REPLACE(TRIM(Zaktualizowano), N'/lis/', N'/Nov/') AS DATETIME2) AS UpdatedAt,
    -- Считаем разницу в часах между обновлением и созданием задачи (Liczymy różnicę w godzinach między aktualizacją a utworzeniem zadania)
    DATEDIFF(
        HOUR,
        TRY_CAST(REPLACE(TRIM(Utworzono), N'/lis/', N'/Nov/') AS DATETIME2),
        TRY_CAST(REPLACE(TRIM(Zaktualizowano), N'/lis/', N'/Nov/') AS DATETIME2)
    ) AS HoursBetweenCreateAndUpdate,
    -- Техническая метка времени загрузки строки в таблицу (Techniczny znacznik czasu załadowania wiersza do tabeli)
    SYSDATETIME() AS LoadedAt
-- Сохраняем результат в новую таблицу dbo.Clean_JiraIssues (Zapisujemy wynik do nowej tabeli dbo.Clean_JiraIssues)
INTO dbo.Clean_JiraIssues
-- Источник данных — сырая таблица (Źródło danych — tabela surowa)
FROM dbo.Raw_JiraIssues;
-- Завершаем пакет команд (Kończymy partię poleceń)
GO

-- Смотрим результат очистки (Oglądamy wynik czyszczenia)
SELECT *
-- Указываем таблицу Clean_JiraIssues (Wskazujemy tabelę Clean_JiraIssues)
FROM dbo.Clean_JiraIssues;

