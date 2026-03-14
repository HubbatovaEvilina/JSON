
import base64
import hashlib
import os
import json
from datetime import datetime


class SimpleEncryption:

    def __init__(self, password, log_callback=None):

        self.log_callback = log_callback
        self.operations_count = 0
        self.errors_count = 0


        self.key = self._generate_key(password)
        self.log(f"Ключ шифрования создан")

    def log(self, message, level="INFO"):

        if self.log_callback:
            self.log_callback(message, level)
        else:
            print(f"[{level}] {message}")

    def _generate_key(self, password):

        key = hashlib.sha256(password.encode()).digest()
        return key

    def _xor_encrypt(self, data, key):

        key_repeated = key * (len(data) // len(key) + 1)
        key_repeated = key_repeated[:len(data)]


        encrypted = bytes([a ^ b for a, b in zip(data, key_repeated)])
        return encrypted

    def encrypt_data(self, data):

        self.operations_count += 1

        try:

            if not isinstance(data, (str, bytes)):
                data = json.dumps(data, ensure_ascii=False)


            if isinstance(data, str):
                data = data.encode('utf-8')


            salt = os.urandom(16)


            combined_key = self.key + salt
            final_key = hashlib.sha256(combined_key).digest()


            encrypted_data = self._xor_encrypt(data, final_key)


            result = salt + encrypted_data


            result_b64 = base64.b64encode(result).decode('ascii')

            self.log(f"Данные зашифрованы, размер: {len(result_b64)} символов")
            return result_b64

        except Exception as e:
            self.errors_count += 1
            self.log(f"Ошибка при шифровании: {e}", "ERROR")
            return None

    def decrypt_data(self, encrypted_b64):

        self.operations_count += 1

        try:

            encrypted_with_salt = base64.b64decode(encrypted_b64)


            salt = encrypted_with_salt[:16]
            encrypted_data = encrypted_with_salt[16:]


            combined_key = self.key + salt
            final_key = hashlib.sha256(combined_key).digest()


            decrypted_data = self._xor_encrypt(encrypted_data, final_key)


            try:
                result = decrypted_data.decode('utf-8')

                try:
                    return json.loads(result)
                except:
                    return result
            except:

                return decrypted_data

        except Exception as e:
            self.errors_count += 1
            self.log(f"Ошибка при расшифровке: {e}", "ERROR")
            return None

    def encrypt_file(self, input_filename, output_filename=None):

        self.operations_count += 1
        self.log(f"Шифрование файла: {input_filename}")

        if not os.path.exists(input_filename):
            self.errors_count += 1
            self.log(f"Файл не найден: {input_filename}", "ERROR")
            return False

        if output_filename is None:
            output_filename = input_filename + ".enc"

        try:

            with open(input_filename, 'rb') as f:
                file_data = f.read()


            encrypted = self.encrypt_data(file_data)
            if encrypted is None:
                return False


            with open(output_filename, 'w', encoding='utf-8') as f:
                f.write(encrypted)

            self.log(f"Файл зашифрован: {output_filename}")
            return True

        except Exception as e:
            self.errors_count += 1
            self.log(f"Ошибка при шифровании файла: {e}", "ERROR")
            return False

    def decrypt_file(self, input_filename, output_filename=None):

        self.operations_count += 1
        self.log(f"Расшифровка файла: {input_filename}")

        if not os.path.exists(input_filename):
            self.errors_count += 1
            self.log(f"Файл не найден: {input_filename}", "ERROR")
            return False

        if output_filename is None:
            if input_filename.endswith('.enc'):
                output_filename = input_filename[:-4]
            else:
                output_filename = input_filename + ".dec"

        try:

            with open(input_filename, 'r', encoding='utf-8') as f:
                encrypted_data = f.read()


            decrypted = self.decrypt_data(encrypted_data)
            if decrypted is None:
                return False


            if isinstance(decrypted, str):
                with open(output_filename, 'w', encoding='utf-8') as f:
                    f.write(decrypted)
            else:

                with open(output_filename, 'wb') as f:
                    f.write(decrypted)

            self.log(f"Файл расшифрован: {output_filename}")
            return True

        except Exception as e:
            self.errors_count += 1
            self.log(f"Ошибка при расшифровке файла: {e}", "ERROR")
            return False

    def get_statistics(self):

        return {
            "operations": self.operations_count,
            "errors": self.errors_count
        }



if __name__ == "__main__":
    print("=" * 50)
    print("ДЕМОНСТРАЦИЯ ШИФРОВАНИЯ")
    print("=" * 50)


    enc = SimpleEncryption("мой_секретный_пароль")

    test_data = {
        "name": "Иван Петров",
        "age": 19,
        "group": "ПИН-231",
        "grades": [5, 4, 5, 5],
        "secret": "Это секретная информация"
    }

    print("\n1. Шифрование данных:")
    print(f"Исходные данные: {test_data}")


    encrypted = enc.encrypt_data(test_data)
    print(f"Зашифровано: {encrypted[:50]}...")


    decrypted = enc.decrypt_data(encrypted)
    print(f"Расшифровано: {decrypted}")


    if decrypted == test_data:
        print("✓ Данные успешно расшифрованы и совпадают!")
    else:
        print("✗ Ошибка: данные не совпадают")

    print("\n2. Шифрование файла:")

    with open("test.txt", "w", encoding="utf-8") as f:
        f.write("Это секретный текст\nСтрока 2\nСтрока 3")


    enc.encrypt_file("test.txt")
    print("Файл test.txt зашифрован в test.txt.enc")


    enc.decrypt_file("test.txt.enc", "test_decrypted.txt")
    print("Файл расшифрован в test_decrypted.txt")


    with open("test_decrypted.txt", "r", encoding="utf-8") as f:
        content = f.read()
    print(f"Содержимое расшифрованного файла: {content}")

    print("\n" + "=" * 50)
    print("Статистика:")
    print(enc.get_statistics())
    print("=" * 50)