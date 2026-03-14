
import os
from datetime import datetime

try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, PatternFill

    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False
    print("Библиотека openpyxl не установлена. Установите: pip install openpyxl")


class ExcelHandler:


    def __init__(self, log_callback=None):

        self.log_callback = log_callback
        self.operations_count = 0
        self.errors_count = 0

    def log(self, message, level="INFO"):

        if self.log_callback:
            self.log_callback(message, level)
        else:
            print(f"[{level}] {message}")

    def read_excel(self, filename, sheet_name=None, has_header=True):

        self.operations_count += 1
        self.log(f"Чтение Excel файла: {filename}")

        if not OPENPYXL_AVAILABLE:
            self.errors_count += 1
            self.log("Библиотека openpyxl не установлена", "ERROR")
            return None, None, False


        if not os.path.exists(filename):
            self.errors_count += 1
            self.log(f"Файл не найден: {filename}", "ERROR")
            return None, None, False

        try:

            wb = openpyxl.load_workbook(filename, data_only=True)


            if sheet_name:
                if sheet_name not in wb.sheetnames:
                    self.errors_count += 1
                    self.log(f"Лист '{sheet_name}' не найден", "ERROR")
                    return None, None, False
                ws = wb[sheet_name]
            else:
                ws = wb.active
                sheet_name = ws.title

            self.log(f"Чтение листа: {sheet_name}")


            headers = []
            data = []

            for i, row in enumerate(ws.iter_rows(values_only=True)):
                if i == 0 and has_header:
                    headers = [str(cell) if cell is not None else "" for cell in row]
                else:
                    # Преобразуем все значения в строки для удобства
                    row_data = [str(cell) if cell is not None else "" for cell in row]
                    data.append(row_data)

            self.log(f"Прочитано {len(data)} строк")
            return headers, data, True

        except Exception as e:
            self.errors_count += 1
            self.log(f"Ошибка при чтении Excel: {e}", "ERROR")
            return None, None, False

    def write_excel(self, filename, data, headers=None, sheet_name="Sheet1",
                    title=None, auto_filter=True):

        self.operations_count += 1
        self.log(f"Запись в Excel файл: {filename}")

        if not OPENPYXL_AVAILABLE:
            self.errors_count += 1
            self.log("Библиотека openpyxl не установлена", "ERROR")
            return False

        try:

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = sheet_name

            current_row = 1


            if title:
                ws.merge_cells(start_row=1, start_column=1,
                               end_row=1, end_column=len(headers) if headers else len(data[0]) if data else 1)
                cell = ws.cell(row=1, column=1)
                cell.value = title
                cell.font = Font(size=14, bold=True)
                cell.alignment = Alignment(horizontal='center')
                current_row = 2


            if headers:
                for col, header in enumerate(headers, 1):
                    cell = ws.cell(row=current_row, column=col)
                    cell.value = header
                    cell.font = Font(bold=True)
                    cell.fill = PatternFill(start_color="DDDDDD", end_color="DDDDDD", fill_type="solid")
                current_row += 1


            for row_data in data:
                for col, value in enumerate(row_data, 1):
                    ws.cell(row=current_row, column=col, value=value)
                current_row += 1


            if auto_filter and headers:
                ws.auto_filter.ref = f"A{1 if not title else 2}:{chr(64 + len(headers))}{current_row - 1}"


            for col in ws.columns:
                max_length = 0
                column = col[0].column_letter
                for cell in col:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column].width = adjusted_width


            wb.save(filename)
            self.log(f"Данные успешно записаны в {filename}")
            return True

        except PermissionError:
            self.errors_count += 1
            self.log(f"Нет прав на запись файла: {filename}", "ERROR")
            return False
        except Exception as e:
            self.errors_count += 1
            self.log(f"Ошибка при записи Excel: {e}", "ERROR")
            return False

    def get_statistics(self):

        return {
            "operations": self.operations_count,
            "errors": self.errors_count
        }



if __name__ == "__main__":
    excel = ExcelHandler()


    headers = ["Имя", "Возраст", "Город", "Оценка"]
    data = [
        ["Иван Петров", 19, "Москва", 5],
        ["Анна Сидорова", 20, "СПб", 5],
        ["Петр Иванов", 18, "Казань", 4],
        ["Мария Кузнецова", 19, "Новосибирск", 5]
    ]


    excel.write_excel("students.xlsx", data, headers, title="Список студентов")


    headers_read, data_read, success = excel.read_excel("students.xlsx")

    if success:
        print(f"Заголовки: {headers_read}")
        print(f"Данные ({len(data_read)} строк):")
        for row in data_read:
            print(f"  {row}")