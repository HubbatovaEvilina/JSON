

import os
import shutil
from datetime import datetime
import zipfile


class RotationLogger:


    def __init__(self, log_dir="logs", max_file_size=1024 * 1024, max_backup_days=7):

        self.log_dir = log_dir
        self.max_file_size = max_file_size
        self.max_backup_days = max_backup_days


        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

    def get_today_log_file(self):

        today = datetime.now().strftime("%Y-%m-%d")
        return os.path.join(self.log_dir, f"log_{today}.txt")

    def get_log_filename(self):

        return self.get_today_log_file()

    def check_rotation(self):

        log_file = self.get_today_log_file()


        if os.path.exists(log_file) and os.path.getsize(log_file) > self.max_file_size:
            self.rotate_log(log_file)

    def rotate_log(self, log_file):

        timestamp = datetime.now().strftime("%H%M%S")
        archive_name = f"{log_file}.{timestamp}.archive"


        shutil.move(log_file, archive_name)


        with open(log_file, "w", encoding="utf-8") as f:
            f.write(f"[{datetime.now()}] Новый лог-файл создан после ротации\n")


        self.add_to_archive(archive_name)


        self.cleanup_old_logs()

    def add_to_archive(self, file_to_archive):

        today = datetime.now().strftime("%Y-%m-%d")
        archive_zip = os.path.join(self.log_dir, f"archive_{today}.zip")


        with zipfile.ZipFile(archive_zip, 'a', zipfile.ZIP_DEFLATED) as zipf:

            arcname = os.path.basename(file_to_archive)
            zipf.write(file_to_archive, arcname)


        os.remove(file_to_archive)

    def cleanup_old_logs(self):

        now = datetime.now()

        for filename in os.listdir(self.log_dir):
            if filename.startswith("archive_") and filename.endswith(".zip"):
                filepath = os.path.join(self.log_dir, filename)


                try:
                    date_str = filename[8:18]
                    file_date = datetime.strptime(date_str, "%Y-%m-%d")


                    days_old = (now - file_date).days
                    if days_old > self.max_backup_days:
                        os.remove(filepath)
                        print(f"Удален старый архив: {filename}")
                except:
                    pass

    def log(self, message, level="INFO"):

        self.check_rotation()


        log_file = self.get_log_filename()


        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}\n"


        with open(log_file, "a", encoding="utf-8") as f:
            f.write(log_entry)


        print(log_entry.strip())



if __name__ == "__main__":
    logger = RotationLogger()

    # Записываем несколько сообщений
    for i in range(10):
        logger.log(f"Тестовое сообщение {i + 1}")

    print(f"Логи сохраняются в директории: {logger.log_dir}")
    print("Проверьте файлы логов и архивы")