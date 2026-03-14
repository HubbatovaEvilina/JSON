import json
import csv
from datetime import datetime
import os


class FileReader:

    def __init__(self, log_file="file_operations.log"):

        self.log_file = log_file
        self.operations_count = 0
        self.errors_count = 0

    def log_operation(self, message, level="INFO"):

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}\n"

        try:
            with open(self.log_file, "a", encoding="utf-8") as log:
                log.write(log_entry)


            colors = {
                "INFO": "\033[92m",  # Зеленый
                "WARNING": "\033[93m",  # Желтый
                "ERROR": "\033[91m"  # Красный
            }
            reset = "\033[0m"

            if level in colors:
                print(f"{colors[level]}{log_entry.strip()}{reset}")
            else:
                print(log_entry.strip())

        except Exception as e:
            print(f"Не удалось записать в лог: {e}")

    def read_json_file(self, filename):

        self.operations_count += 1
        self.log_operation(f"Попытка чтения JSON файла: {filename}")


        if not os.path.exists(filename):
            self.errors_count += 1
            self.log_operation(f"Файл не найден: {filename}", "ERROR")
            return None, False


        if not os.path.isfile(filename):
            self.errors_count += 1
            self.log_operation(f"Указанный путь не является файлом: {filename}", "ERROR")
            return None, False


        try:
            with open(filename, "r", encoding="utf-8") as file:
                data = json.load(file)
                self.log_operation(f"JSON файл успешно прочитан: {len(data)} записей")
                return data, True

        except json.JSONDecodeError as e:
            self.errors_count += 1
            self.log_operation(f"Ошибка формата JSON: {e}", "ERROR")
            return None, False

        except PermissionError as e:
            self.errors_count += 1
            self.log_operation(f"Нет прав на чтение файла: {e}", "ERROR")
            return None, False

        except Exception as e:
            self.errors_count += 1
            self.log_operation(f"Неожиданная ошибка при чтении JSON: {e}", "ERROR")
            return None, False

    def read_csv_file(self, filename, delimiter=",", has_header=True):

        self.operations_count += 1
        self.log_operation(f"Попытка чтения CSV файла: {filename}")


        if not os.path.exists(filename):
            self.errors_count += 1
            self.log_operation(f"Файл не найден: {filename}", "ERROR")
            return None, None, False

        try:
            with open(filename, "r", encoding="utf-8") as file:

                lines = file.readlines()

                if not lines:
                    self.log_operation("Файл пуст", "WARNING")
                    return [], [], True


                headers = []
                data = []

                for i, line in enumerate(lines):

                    line = line.strip()
                    if not line:
                        continue


                    row = line.split(delimiter)


                    row = [field.strip() for field in row]

                    if i == 0 and has_header:
                        headers = row
                    else:
                        data.append(row)

                self.log_operation(f"CSV файл прочитан: {len(data)} строк данных")
                return headers, data, True

        except PermissionError as e:
            self.errors_count += 1
            self.log_operation(f"Нет прав на чтение файла: {e}", "ERROR")
            return None, None, False

        except Exception as e:
            self.errors_count += 1
            self.log_operation(f"Ошибка при чтении CSV: {e}", "ERROR")
            return None, None, False

    def write_json_file(self, filename, data):

        self.operations_count += 1
        self.log_operation(f"Попытка записи в JSON файл: {filename}")

        try:
            with open(filename, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
            self.log_operation(f"Данные успешно записаны в {filename}")
            return True

        except PermissionError as e:
            self.errors_count += 1
            self.log_operation(f"Нет прав на запись файла: {e}", "ERROR")
            return False

        except Exception as e:
            self.errors_count += 1
            self.log_operation(f"Ошибка при записи JSON: {e}", "ERROR")
            return False

    def write_csv_file(self, filename, data, headers=None, delimiter=","):

        self.operations_count += 1
        self.log_operation(f"Попытка записи в CSV файл: {filename}")

        try:
            with open(filename, "w", encoding="utf-8", newline="") as file:
                writer = csv.writer(file, delimiter=delimiter)

                if headers:
                    writer.writerow(headers)

                writer.writerows(data)

            self.log_operation(f"Данные успешно записаны в {filename}")
            return True

        except PermissionError as e:
            self.errors_count += 1
            self.log_operation(f"Нет прав на запись файла: {e}", "ERROR")
            return False

        except Exception as e:
            self.errors_count += 1
            self.log_operation(f"Ошибка при записи CSV: {e}", "ERROR")
            return False

    def get_statistics(self):

        return {
            "total_operations": self.operations_count,
            "errors_count": self.errors_count,
            "success_rate": (self.operations_count - self.errors_count) / self.operations_count * 100
            if self.operations_count > 0 else 0
        }

    def display_statistics(self):

        stats = self.get_statistics()
        print("\n" + "=" * 40)
        print("СТАТИСТИКА РАБОТЫ")
        print("=" * 40)
        print(f"Всего операций: {stats['total_operations']}")
        print(f"Ошибок: {stats['errors_count']}")
        print(f"Успешность: {stats['success_rate']:.1f}%")
        print("=" * 40)


    def validate_student_data(self, data):

        errors = []
        validated = {}


        required_fields = ["name", "age", "group"]
        for field in required_fields:
            if field not in data:
                errors.append(f"Отсутствует обязательное поле: {field}")
            else:
                validated[field] = data[field]


        if "age" in data:
            try:
                age = int(data["age"])
                if age < 16 or age > 60:
                    errors.append(f"Некорректный возраст: {age}")
                else:
                    validated["age"] = age
            except (ValueError, TypeError):
                errors.append("Возраст должен быть числом")

        # Проверяем оценки
        if "grades" in data:
            if not isinstance(data["grades"], list):
                errors.append("Оценки должны быть списком")
            else:
                valid_grades = []
                for grade in data["grades"]:
                    try:
                        g = int(grade)
                        if 2 <= g <= 5:
                            valid_grades.append(g)
                        else:
                            errors.append(f"Некорректная оценка: {g}")
                    except (ValueError, TypeError):
                        errors.append("Оценка должна быть числом")
                validated["grades"] = valid_grades

        return validated, errors

    def validate_and_save_students(self, filename, students_data):

        valid_students = []
        all_errors = []

        for i, student in enumerate(students_data, 1):
            validated, errors = self.validate_student_data(student)
            if errors:
                all_errors.append(f"Студент {i}: {', '.join(errors)}")
            else:
                valid_students.append(validated)

        if all_errors:
            self.log_operation(f"Найдены ошибки в данных: {len(all_errors)}", "WARNING")
            for error in all_errors:
                print(f"  {error}")


        if valid_students:
            self.write_json_file(filename, {"students": valid_students})
            print(f"  Сохранено {len(valid_students)} валидных записей")

        return valid_students, all_errors