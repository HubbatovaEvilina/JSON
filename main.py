
from safe_file_reader import FileReader
import os


def analyze_student_data(reader):

    print("\n" + "=" * 60)
    print("АНАЛИЗ ДАННЫХ СТУДЕНТОВ (JSON)")
    print("=" * 60)


    data, success = reader.read_json_file("students.json")

    if not success:
        print("Не удалось прочитать файл студентов")
        return


    students = data.get("students", [])
    teachers = data.get("teachers", [])

    print(f"\nНайдено студентов: {len(students)}")
    print(f"Найдено преподавателей: {len(teachers)}")


    if students:
        print("\n--- СТУДЕНТЫ ---")
        total_age = 0
        all_grades = []

        for student in students:
            name = student.get("name", "Неизвестно")
            age = student.get("age", 0)
            group = student.get("group", "Не указана")
            grades = student.get("grades", [])

            total_age += age
            all_grades.extend(grades)

            avg_grade = sum(grades) / len(grades) if grades else 0
            print(f"  {name} ({group}): {age} лет, средний балл: {avg_grade:.2f}")


        avg_age = total_age / len(students)
        avg_total = sum(all_grades) / len(all_grades) if all_grades else 0

        print(f"\n  Средний возраст студентов: {avg_age:.1f} лет")
        print(f"  Общий средний балл: {avg_total:.2f}")


def analyze_grades_data(reader):

    print("\n" + "=" * 60)
    print("АНАЛИЗ ОЦЕНОК СТУДЕНТОВ (CSV)")
    print("=" * 60)


    headers, data, success = reader.read_csv_file("grades.csv")

    if not success:
        print("Не удалось прочитать файл с оценками")
        return

    print(f"\nЗаголовки: {headers}")
    print(f"Найдено записей: {len(data)}")

    if not data:
        return


    print("\n--- ДАННЫЕ СТУДЕНТОВ ---")


    name_idx = 0
    group_idx = 1


    subjects = headers[2:] if headers else ["Python", "Математика", "Физика"]
    grades_by_subject = {subject: [] for subject in subjects}

    for row in data:
        name = row[name_idx] if len(row) > name_idx else "Неизвестно"
        group = row[group_idx] if len(row) > group_idx else "Не указана"

        print(f"\n  {name} ({group}):")

        for i, subject in enumerate(subjects):
            grade_idx = i + 2
            if len(row) > grade_idx:
                try:
                    grade = int(row[grade_idx])
                    grades_by_subject[subject].append(grade)
                    print(f"    {subject}: {grade}")
                except ValueError:
                    print(f"    {subject}: Некорректные данные")


    print("\n--- СТАТИСТИКА ПО ПРЕДМЕТАМ ---")
    for subject, grades in grades_by_subject.items():
        if grades:
            avg = sum(grades) / len(grades)
            max_grade = max(grades)
            min_grade = min(grades)
            print(f"\n  {subject}")
            print(f"    Средний: {avg:.2f}")
            print(f"    Максимум: {max_grade}")
            print(f"    Минимум: {min_grade}")


def demonstrate_error_handling(reader):

    print("\n" + "=" * 60)
    print("ДЕМОНСТРАЦИЯ ОБРАБОТКИ ОШИБОК")
    print("=" * 60)


    print("\n1. Попытка чтения несуществующего файла:")
    data, success = reader.read_json_file("ne_sushestvuet.json")


    print("\n2. Попытка чтения битого JSON:")
    data, success = reader.read_json_file("broken.json")


    print("\n3. Попытка записи в системную директорию:")
    success = reader.write_json_file("/system/test.json", {"test": "data"})


    print("\n4. Попытка прочитать JSON как CSV:")
    headers, data, success = reader.read_csv_file("students.json")


    print("\n5. Создание нового JSON файла:")
    new_data = {
        "test": "Это тестовые данные",
        "number": 42,
        "list": [1, 2, 3]
    }
    reader.write_json_file("test_output.json", new_data)


    print("\n6. Создание нового CSV файла:")
    csv_data = [
        ["Иван", 25, "Москва"],
        ["Анна", 23, "СПб"],
        ["Петр", 30, "Казань"]
    ]
    headers = ["Имя", "Возраст", "Город"]
    reader.write_csv_file("test_output.csv", csv_data, headers)


def main():

    print("=" * 60)
    print("ПРОГРАММА ДЛЯ БЕЗОПАСНОГО ЧТЕНИЯ ФАЙЛОВ")
    print("=" * 60)


    reader = FileReader()


    analyze_student_data(reader)
    analyze_grades_data(reader)


    demonstrate_error_handling(reader)


    reader.display_statistics()

    print("\n" + "=" * 60)
    print("Проверьте файл file_operations.log для просмотра логов")
    print("=" * 60)


if __name__ == "__main__":
    main()