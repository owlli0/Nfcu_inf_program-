import csv
import json
import sys
from pathlib import Path

JOURNAL_FILE = "journal.txt"
GRADES_FILE = "grades.csv"
REPORT_FILE = "report.json"

REQUIRED_COLUMNS = {"student", "subject", "grade"}


def read_journal_lines(file_name):
    """Читает строки из текстового файла журнала в кодировке UTF-8."""
    path = Path(file_name)
    if not path.exists():
        raise FileNotFoundError(f"Файл {file_name} не найден.")

    with path.open("r", encoding="utf-8") as file:
        lines = file.readlines()

    if len(lines) == 0 or all(line.strip() == "" for line in lines):
        raise ValueError(
            f"Файл {file_name} пустой или содержит только пустые строки."
        )

    return lines


def count_journal_records(lines):
    """Подсчитывает количество непустых записей в журнале."""
    records_count = 0
    for line in lines:
        if line.strip() != "":
            records_count += 1
    return records_count


def read_grades(file_name):
    """Читает CSV-файл с оценками и проверяет наличие обязательных столбцов."""
    path = Path(file_name)
    if not path.exists():
        raise FileNotFoundError(f"Файл {file_name} не найден.")

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError(
                f"Файл {file_name} пустой или не содержит заголовок CSV."
            )

        actual_columns = {
            name.strip().lower() for name in reader.fieldnames if name is not None
        }
        missing_columns = REQUIRED_COLUMNS - actual_columns
        if missing_columns:
            missing_text = ", ".join(sorted(missing_columns))
            raise ValueError(
                f"В файле {file_name} отсутствуют обязательные столбцы: {missing_text}."
            )

        rows = []
        for row in reader:
            clean_row = {}
            for key, value in row.items():
                if key is None:
                    continue
                clean_key = key.strip().lower()
                clean_value = value.strip() if isinstance(value, str) else ""
                clean_row[clean_key] = clean_value
            rows.append(clean_row)

    if len(rows) == 0:
        raise ValueError(
            f"Файл {file_name} не содержит строк данных после заголовка."
        )

    return rows


def process_grades(rows):
    """Вычисляет количество корректных оценок, средний балл и число ошибок."""
    valid_count = 0
    total_score = 0.0
    invalid_count = 0

    for row in rows:
        grade_text = row.get("grade", "").replace(",", ".")
        try:
            grade = float(grade_text)
        except ValueError:
            invalid_count += 1
            continue

        if grade < 1 or grade > 5:
            invalid_count += 1
            continue

        valid_count += 1
        total_score += grade

    average_grade = round(total_score / valid_count, 2) if valid_count > 0 else 0.0
    return valid_count, average_grade, invalid_count


def save_report(file_name, report):
    """Сохраняет словарь отчёта в JSON-файл в читаемом формате UTF-8."""
    with open(file_name, "w", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)


def main():
    """Главная функция программы."""
    try:
        journal_lines = read_journal_lines(JOURNAL_FILE)
        grades_rows = read_grades(GRADES_FILE)
    except FileNotFoundError as error:
        print(f"Ошибка: {error}")
        return 1
    except ValueError as error:
        print(f"Ошибка данных: {error}")
        return 1
    except csv.Error as error:
        print(f"Ошибка формата CSV: {error}")
        return 1

    journal_records_count = count_journal_records(journal_lines)
    valid_grades_count, average_grade, invalid_grades_count = process_grades(
        grades_rows
    )

    report = {
        "journal_records_count": journal_records_count,
        "valid_grades_count": valid_grades_count,
        "average_grade": average_grade,
        "invalid_grades_count": invalid_grades_count,
    }

    try:
        save_report(REPORT_FILE, report)
    except OSError as error:
        print(f"Ошибка сохранения отчёта: {error}")
        return 1

    print(f"Количество непустых записей журнала: {journal_records_count}")
    print(f"Обработано корректных оценок: {valid_grades_count}")
    print(f"Средний балл по ведомости: {average_grade:.2f}")
    print(f"Некорректных записей оценок: {invalid_grades_count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
