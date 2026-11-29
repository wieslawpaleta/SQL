<!-- Заголовок проекта для главной страницы репозитория GitHub (Tytuł projektu na stronę główną repozytorium GitHub) -->
# Jira Delivery & Workload Analytics (Jira + MS SQL Server 2025 + Power BI)

<!-- Краткое описание сути проекта (Krótki opis celu projektu) -->
End-to-end data engineering and analytics pipeline tracking software delivery progress, workload distribution, and task estimation accuracy from **Jira** through **MS SQL Server 2025** to an interactive **Power BI** dashboard.

<!-- Раздел с архитектурой потока данных (Sekcja z architekturą przepływu danych) -->
## Architecture (Архитектура / Architektura)
1. **Extract (Jira Cloud):** Exported project issues (`Story`, `Bug`, `Task`) with statuses, priorities, assignees, sprint metadata, Story Points, and time estimates (in seconds) to CSV.
2. **Load — Raw Layer (`dbo.Raw_JiraIssues`):** Ingested raw CSV data into MS SQL Server 2025 using `NVARCHAR(MAX)` to prevent schema-on-read failures caused by localized date strings and missing values.
3. **Transform — Clean Layer (`dbo.Clean_JiraIssues`):**
   - Parsed localized Polish date formats (`/lis/` -> `/Nov/`) into `DATETIME2`.
   - Converted `OriginalEstimate` from seconds to hours (`DECIMAL(10,2)`).
   - Standardized missing assignees and sprints (`Nieprzypisany`, `Brak sprintu`).
   - Calculated time deltas (`DATEDIFF`) between issue creation and last update.
4. **Serve — Analytics View (`dbo.vw_PowerBI_JiraAnalytics`):** Built a semantic SQL view with completion flags (`IsCompleted`) and workload buckets (`EffortBucket`) for Power BI.
5. **Visualize (Power BI Desktop):** Created DAX KPIs (`Total Issues`, `Completed Issues`, `Completion Rate %`, `Total Estimate Hours`, `Avg Estimate Hours`) and interactive visuals.

<!-- Ключевые бизнес-инсайты из данных (Kluczowe wnioski biznesowe z danych) -->
## Key Insights (Выводы / Wnioski)
- **Delivery Progress:** 40.00% completion rate (4 of 10 tasks in `Gotowe` status).
- **Workload Bottleneck:** Out of 742.12 estimated hours, ~138 hours remain assigned to `Nieprzypisany` (Unassigned), highlighting backlog triage gaps.
- **Estimation Coverage:** Story Points are populated mainly for `Story` items, while `Bug` and `Task` items rely on hourly estimates.

<!-- Раздел с мерами DAX для репозитория GitHub (Sekcja z miarami DAX dla repozytorium GitHub) -->
## DAX Measures (Меры DAX / Miary DAX)

```dax
-- Считаем общее количество задач (Liczymy łączną liczbę zadań)
Total Issues = 
-- COUNTROWS считает число строк в таблице или представлении (COUNTROWS liczy liczbę wierszy w tabeli lub widoku)
COUNTROWS(vw_PowerBI_JiraAnalytics)

-- Считаем количество закрытых задач со статусом 'Gotowe' (Liczymy liczbę zamkniętych zadań ze statusem 'Gotowe')
Completed Issues = 
-- SUM складывает единицы и нули из колонки IsCompleted (SUM sumuje jedynki i zera z kolumny IsCompleted)
SUM(vw_PowerBI_JiraAnalytics[IsCompleted])

-- Считаем процент закрытых задач с безопасным делением на 0 (Liczymy procent zamkniętych zadań z bezpiecznym dzieleniem przez 0)
Completion Rate % = 
-- DIVIDE делит сумму единиц в IsCompleted на количество строк в представлении (DIVIDE dzieli sumę jedynek w IsCompleted przez liczbę wierszy w widoku)
DIVIDE(
    -- Суммируем значения IsCompleted, чтобы получить число закрытых задач (Sumujemy wartości IsCompleted, aby uzyskać liczbę zamkniętych zadań)
    SUM(vw_PowerBI_JiraAnalytics[IsCompleted]),
    -- Считаем все строки в представлении, чтобы получить общее число задач (Liczymy wszystkie wiersze w widoku, aby uzyskać łączną liczbę zadań)
    COUNTROWS(vw_PowerBI_JiraAnalytics),
    -- Возвращаем 0, если знаменатель равен 0 (Zwracamy 0, jeśli mianownik wynosi 0)
    0
)

-- Суммируем первоначальную оценку трудозатрат в часах (Sumujemy pierwotną estymację pracochłonności w godzinach)
Total Estimate Hours = 
-- SUM складывает значения из колонки OriginalEstimateHours (SUM sumuje wartości z kolumny OriginalEstimateHours)
SUM(vw_PowerBI_JiraAnalytics[OriginalEstimateHours])

-- Считаем среднюю оценку часов на одну задачу (Liczymy średnią estymację godzin na jedno zadanie)
Avg Estimate Hours = 
-- AVERAGE вычисляет среднее арифметическое по колонке OriginalEstimateHours, автоматически игнорируя пустые значения BLANK (AVERAGE oblicza średnią arytmetyczną z kolumny OriginalEstimateHours, automatycznie ignorując puste wartości BLANK)
AVERAGE(vw_PowerBI_JiraAnalytics[OriginalEstimateHours])
```
![Dashboard Preview](docs/dashboard.png)
