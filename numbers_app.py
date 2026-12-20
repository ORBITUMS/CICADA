import random

from sound import play_chime
from storage import MAX_SLOTS, load_data, save_data
from ui import clear_console, pause

RU_ALPHABET = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя ,."
EN_ALPHABET = "abcdefghijklmnopqrstuvwxyz ,."
RU_INDEX = {ch: idx for idx, ch in enumerate(RU_ALPHABET)}
EN_INDEX = {ch: idx for idx, ch in enumerate(EN_ALPHABET)}


class NumbersStore:
    def __init__(self) -> None:
        print("[*] подключаюсь к data.json..")
        self.root = load_data(with_sound=True)
        self.data: list[str] = self.root["numbers"]

    def _resolve_index(self, user_num: int) -> int | None:
        if not (1 <= user_num <= MAX_SLOTS):
            play_chime("error")
            print("[!] Ошибка индекса oWo...")
            return None
        return user_num - 1

    def save(self) -> None:
        print("[*] сохраняю data.json..")
        self.root["numbers"] = self.data
        save_data(self.root, with_sound=True)

    def add(self, user_num: int, text: str) -> None:
        idx = self._resolve_index(user_num)
        if idx is None:
            return

        if self.data[idx]:
            answer = (
                input(
                    f"[?] ячейка #{user_num} занята ({self.data[idx]}). Перезаписать? д/н (1/0): "
                )
                .strip()
                .lower()
            )
            play_chime("click")
            if answer not in {"д", "да", "y", "yes", "1"}:
                print("[*] отменено.")
                return

        self.data[idx] = text
        self.save()
        print(f"[*] Entry #{user_num} saved..")

    def search_by_text(self, query: str) -> None:
        play_chime("db_read")
        q = query.lower()
        results = [
            (i + 1, item)
            for i, item in enumerate(self.data)
            if item and q in item.lower()
        ]
        if results:
            print("\n[*] Найденные совпадения:")
            for num, text in results:
                print(f"[*][{num}]: {text}")
        else:
            play_chime("error")
            print("[!] Ничего не найдено.")

    def search_by_index(self, user_num: int) -> None:
        idx = self._resolve_index(user_num)
        if idx is None:
            return

        play_chime("db_read")
        text = self.data[idx]
        if text:
            print(f"\n[*][{user_num}]: {text}")
        else:
            print(f"\n[!] Ячейка #{user_num} empty.")

    def list_filled(self) -> None:
        play_chime("db_read")
        filled = [
            (i + 1, item)
            for i, item in enumerate(self.data)
            if item and item.strip()
        ]
        if filled:
            print(f"\n[*] Заполнено ячеек: {len(filled)}/{MAX_SLOTS}\n")
            for num, text in filled:
                print(f"[*][{num}]: {text}")
        else:
            play_chime("error")
            print("\n[!] Список пуст.")


def encrypt_text(text: str) -> str:
    encrypted: list[str] = []
    step = 0
    en_len = len(EN_ALPHABET)

    for char in text:
        ru_idx = RU_INDEX.get(char.lower())
        if ru_idx is not None:
            shift = 0 if step == 0 else (-step if step % 2 != 0 else step)
            new_char = EN_ALPHABET[(ru_idx + shift) % en_len]
            encrypted.append(new_char.upper() if char.isupper() else new_char)
            step += 1
        else:
            encrypted.append(char)

    return "".join(encrypted)


def decrypt_text(text: str) -> str:
    decrypted: list[str] = []
    step = 0
    en_len = len(EN_ALPHABET)
    ru_len = len(RU_ALPHABET)

    for char in text:
        en_idx = EN_INDEX.get(char.lower())
        if en_idx is not None:
            shift = 0 if step == 0 else (-step if step % 2 != 0 else step)
            base_idx = (en_idx - shift) % en_len
            alt_idx = base_idx + en_len

            if alt_idx < ru_len:
                c1 = RU_ALPHABET[base_idx]
                c2 = RU_ALPHABET[alt_idx]
                if char.isupper():
                    c1, c2 = c1.upper(), c2.upper()
                decrypted.append(f"[{c1}/{c2}]")
            else:
                new_char = RU_ALPHABET[base_idx]
                decrypted.append(new_char.upper() if char.isupper() else new_char)
            step += 1
        else:
            decrypted.append(char)

    return "".join(decrypted)


def _search_menu(store: NumbersStore) -> None:
    while True:
        clear_console()
        print("[<3] N XD450 // ПОИСК")
        print("\n[*] 1. Поиск по тексту")
        print(f"[*] 2. Поиск по индексу (1-{MAX_SLOTS})")
        print("[*] 3. Назад")

        match input("[?] Choose search mode (1-3): ").strip():
            case "1":
                play_chime("click")
                query = input("[?] Enter text to search: ").strip()
                if query:
                    store.search_by_text(query)
                else:
                    play_chime("error")
                    print("[!] Ошибка значения 0-0")
                pause()

            case "2":
                play_chime("click")
                try:
                    user_num = int(input(f"[?] Введите индекс (от 1 до {MAX_SLOTS}): "))
                    store.search_by_index(user_num)
                except ValueError:
                    play_chime("error")
                    print("[!] Ошибка значения 0-0")
                pause()

            case "3":
                play_chime("click")
                return

            case _:
                play_chime("error")
                print("[!] Ошибка значения 0-0")
                pause()


def _encryptor_menu() -> None:
    while True:
        clear_console()
        print("[<3] N XD450 // ENCRYPTOR")
        print("\n[*] 1. Зашифровать")
        print("[*] 2. Расшифровать")
        print("[*] 3. Назад")

        match input("[?] Выберите режим (1-3): ").strip():
            case "1":
                play_chime("click")
                raw_text = input("[?] Введите текст на русском: ")
                if raw_text:
                    play_chime("db_read")
                    print(f"\n[*] Зашифрованный текст: {encrypt_text(raw_text)}")
                else:
                    play_chime("error")
                    print("[!] Ошибка: текст пуст.")
                pause()

            case "2":
                play_chime("click")
                cipher_text = input("[?] Введите зашифрованный текст: ")
                if cipher_text:
                    play_chime("db_read")
                    print(f"\n[*] Расшифрованный текст: {decrypt_text(cipher_text)}")
                else:
                    play_chime("error")
                    print("[!] Ошибка: текст пуст.")
                pause()

            case "3":
                play_chime("click")
                return

            case _:
                play_chime("error")
                print("[!] Ошибка значения 0-0")
                pause()


def run_numbers() -> None:
    clear_console()
    store = NumbersStore()
    pause("\n[?] База data.json готова. Нажмите Enter, чтобы открыть меню...")

    while True:
        clear_console()
        print("[<3] N XD450")
        print("\n[*] --- NUMBERS ---")
        print("[*] 1. Add / edit entry")
        print("[*] 2. Search")
        print(f"[*] 3. Random number (1-{MAX_SLOTS})")
        print("[*] 4. Encryptor")
        print("[*] 5. Показать список")
        print("[*] 6. Назад в главное меню")

        choice = input("[?] Выберите действие (1-6): ").strip()

        match choice:
            case "1":
                play_chime("click")
                try:
                    user_num = int(input(f"[?] Введите номер (от 1 до {MAX_SLOTS}): "))
                    play_chime("click")
                    text = input("[?] Введите текст: ").strip()
                    if not text:
                        play_chime("error")
                        print("[!] Ошибка значения 0-0")
                    else:
                        store.add(user_num, text)
                except ValueError:
                    play_chime("error")
                    print("[!] Ошибка значения 0-0")
                pause()

            case "2":
                play_chime("click")
                _search_menu(store)

            case "3":
                play_chime("click")
                print(f"\n[*] Случайное число: {random.randint(1, MAX_SLOTS)}")
                pause()

            case "4":
                play_chime("click")
                _encryptor_menu()

            case "5":
                play_chime("click")
                clear_console()
                print("[<3] N XD450 // СПИСОК ЗАПИСЕЙ")
                store.list_filled()
                pause()

            case "6":
                play_chime("click")
                return

            case _:
                play_chime("error")
                print("[!] Ошибка значения 0-0")
                pause()