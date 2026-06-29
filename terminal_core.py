"""
TERMINAL FUTURE - CORE MODULE
Абсолютный терминал будущего на Python
Версия 3.0
"""

import tkinter as tk
from tkinter import scrolledtext, font, ttk
import keyboard
import pyautogui
import psutil
import json
import os
import sys
import subprocess
import threading
import time
import re
import hashlib
import shutil
import glob
import webbrowser
import requests
from pathlib import Path
from datetime import datetime
import ctypes
from PIL import Image, ImageGrab
import pyperclip
from collections import deque

# Константы
VERSION = "3.0"
DEFAULT_WIDTH = 900
DEFAULT_HEIGHT = 600
MOVE_STEP = 10
MOVE_STEP_BIG = 100

class TerminalApp:
    """Основной класс терминала"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Terminal Future")
        self.root.geometry(f"{DEFAULT_WIDTH}x{DEFAULT_HEIGHT}")
        self.root.configure(bg='#000000')

        # Убираем рамки окна
        self.root.overrideredirect(True)
        self.root.attributes('-alpha', 1.0)
        self.root.attributes('-topmost', False)
        self.root.attributes('-toolwindow', True)

        # Переменные
        self.history = deque(maxlen=1000)
        self.history_index = 0
        self.commands = {}
        self.app_cache = {}
        self.current_directory = os.getcwd()
        self.is_fullscreen = False

        # Настройки по умолчанию
        self.settings = {
            'theme': 'dark',
            'font_family': 'Consolas',
            'font_size': 12,
            'opacity': 1.0
        }

        # Инициализация
        self.init_ui()
        self.init_hotkeys()
        self.load_cache()
        self.load_settings()
        self.apply_theme('dark')

        # Команды
        self.register_commands()

        # Приветственное сообщение
        self.print_welcome()

    def init_ui(self):
        """Инициализация пользовательского интерфейса"""

        # Основной контейнер
        self.main_frame = tk.Frame(self.root, bg='#000000')
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Область вывода
        self.output_text = scrolledtext.ScrolledText(
            self.main_frame,
            bg='#000000',
            fg='#00ff00',
            font=('Consolas', 12),
            insertbackground='#00ff00',
            wrap=tk.WORD,
            relief=tk.FLAT,
            borderwidth=0,
            highlightthickness=0,
            padx=10,
            pady=10
        )
        self.output_text.pack(fill=tk.BOTH, expand=True)

        # Настройка скролла
        self.output_text.vbar.configure(
            troughcolor='#1a1a1a',
            bg='#333333',
            activebackground='#555555'
        )

        # Строка ввода
        self.input_frame = tk.Frame(self.main_frame, bg='#000000', height=30)
        self.input_frame.pack(fill=tk.X, side=tk.BOTTOM)
        self.input_frame.pack_propagate(False)

        # Промпт
        self.prompt_label = tk.Label(
            self.input_frame,
            text=">>> ",
            bg='#000000',
            fg='#00ff00',
            font=('Consolas', 12)
        )
        self.prompt_label.pack(side=tk.LEFT)

        # Поле ввода
        self.input_entry = tk.Entry(
            self.input_frame,
            bg='#000000',
            fg='#00ff00',
            font=('Consolas', 12),
            insertbackground='#00ff00',
            relief=tk.FLAT,
            borderwidth=0,
            highlightthickness=0
        )
        self.input_entry.pack(fill=tk.X, expand=True, side=tk.LEFT)
        self.input_entry.bind('<Return>', self.execute_command)
        self.input_entry.bind('<Up>', self.history_up)
        self.input_entry.bind('<Down>', self.history_down)
        self.input_entry.bind('<Tab>', self.auto_complete)

        # Фокус всегда на вводе
        self.input_entry.focus_set()
        self.root.bind('<Button-1>', lambda e: self.input_entry.focus_set())

        # Настройка прозрачности
        self.root.attributes('-alpha', self.settings['opacity'])

    def print_welcome(self):
        """Вывод приветственного сообщения"""
        welcome = f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     ████████╗███████╗██████╗ ███╗   ███╗██╗███╗   ██╗      ║
║     ╚══██╔══╝██╔════╝██╔══██╗████╗ ████║██║████╗  ██║      ║
║        ██║   █████╗  ██████╔╝██╔████╔██║██║██╔██╗ ██║      ║
║        ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║██║╚██╗██║      ║
║        ██║   ███████╗██║  ██║██║ ╚═╝ ██║██║██║ ╚████║      ║
║        ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝      ║
║                                                              ║
║               ТЕРМИНАЛ БУДУЩЕГО v{VERSION}                  ║
║                                                              ║
║   🚀 Введите 'help' для списка команд                       ║
║   ⚡ Введите '+приложение' для быстрого запуска            ║
║                                                              ║
║   💰 Поддержать автора: support_autor                       ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""
        self.output_text.insert(tk.END, welcome)
        self.output_text.insert(tk.END, f"\nТекущая директория: {self.current_directory}\n\n")
        self.output_text.see(tk.END)

    def execute_command(self, event=None):
        """Выполнение команды"""
        command = self.input_entry.get().strip()
        if not command:
            return

        self.input_entry.delete(0, tk.END)
        self.output_text.insert(tk.END, f">>> {command}\n")
        self.output_text.see(tk.END)

        # Добавляем в историю
        self.history.append(command)
        self.history_index = len(self.history)

        # Обработка команды
        if command.startswith('+'):
            self.handle_quick_launch(command[1:])
        else:
            self.process_command(command)

    def process_command(self, command):
        """Обработка системных команд"""

        # Разбиваем команду на части
        parts = command.split()
        if not parts:
            return

        cmd = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []

        # Поиск в зарегистрированных командах
        if cmd in self.commands:
            try:
                result = self.commands[cmd](args)
                if result:
                    self.output_text.insert(tk.END, f"{result}\n")
            except Exception as e:
                self.output_text.insert(tk.END, f"Ошибка: {e}\n")
        else:
            # Передаем в PowerShell
            self.execute_powershell(command)

        self.output_text.see(tk.END)

    def execute_powershell(self, command):
        """Выполнение команды в PowerShell"""
        try:
            result = subprocess.run(
                ['powershell', '-Command', command],
                capture_output=True,
                text=True,
                encoding='cp866'
            )
            if result.stdout:
                self.output_text.insert(tk.END, result.stdout)
            if result.stderr:
                self.output_text.insert(tk.END, f"Ошибка: {result.stderr}")
        except Exception as e:
            self.output_text.insert(tk.END, f"Ошибка выполнения: {e}\n")

    def handle_quick_launch(self, app_name):
        """Быстрый запуск приложений через +"""
        app_name = app_name.strip().lower()

        # Проверяем аргументы (если есть параметры)
        parts = app_name.split()
        app_name = parts[0]
        args = parts[1:] if len(parts) > 1 else []

        # Поиск в кэше
        if app_name in self.app_cache:
            self.launch_application(self.app_cache[app_name], args)
            return

        # Поиск в системе
        found = self.search_application(app_name)
        if found:
            self.launch_application(found, args)
            return

        self.output_text.insert(tk.END, f"❌ Приложение '{app_name}' не найдено\n")

    def search_application(self, app_name):
        """Поиск EXE приложения в системе"""

        # Сначала проверяем специальные пути для популярных приложений
        user = os.getenv('USERNAME')

        special_paths = {
            'discord': [
                f"C:\\Users\\{user}\\AppData\\Local\\Discord\\app-*\\Discord.exe",
                "C:\\Program Files\\Discord\\Discord.exe",
                f"C:\\Users\\{user}\\AppData\\Local\\Discord\\Update.exe"
            ],
            'spotify': [
                f"C:\\Users\\{user}\\AppData\\Roaming\\Spotify\\Spotify.exe",
                "C:\\Program Files\\Spotify\\Spotify.exe"
            ],
            'telegram': [
                f"C:\\Users\\{user}\\AppData\\Roaming\\Telegram Desktop\\Telegram.exe",
                "C:\\Program Files\\Telegram Desktop\\Telegram.exe"
            ],
            'steam': [
                "C:\\Program Files (x86)\\Steam\\steam.exe",
                "C:\\Program Files\\Steam\\steam.exe"
            ],
            'epicgames': [
                "C:\\Program Files (x86)\\Epic Games\\Launcher\\Portal\\Binaries\\Win32\\EpicGamesLauncher.exe",
                "C:\\Program Files\\Epic Games\\Launcher\\Portal\\Binaries\\Win32\\EpicGamesLauncher.exe"
            ],
            'minecraft': [
                f"C:\\Users\\{user}\\AppData\\Roaming\\.minecraft\\minecraft.exe",
                "C:\\Program Files\\Minecraft Launcher\\MinecraftLauncher.exe"
            ],
            'roblox': [
                f"C:\\Users\\{user}\\AppData\\Local\\Roblox\\Versions\\*\\RobloxPlayerLauncher.exe",
                f"C:\\Users\\{user}\\AppData\\Local\\Roblox\\RobloxPlayerLauncher.exe"
            ],
            'vscode': [
                "C:\\Program Files\\Microsoft VS Code\\Code.exe",
                f"C:\\Users\\{user}\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe"
            ],
            'chrome': [
                "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                f"C:\\Users\\{user}\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe"
            ],
            'firefox': [
                "C:\\Program Files\\Mozilla Firefox\\firefox.exe",
                f"C:\\Users\\{user}\\AppData\\Local\\Mozilla Firefox\\firefox.exe"
            ],
            'edge': [
                "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe"
            ],
            'notepad++': [
                "C:\\Program Files\\Notepad++\\notepad++.exe",
                "C:\\Program Files (x86)\\Notepad++\\notepad++.exe"
            ],
            'vlc': [
                "C:\\Program Files\\VideoLAN\\VLC\\vlc.exe",
                "C:\\Program Files (x86)\\VideoLAN\\VLC\\vlc.exe"
            ],
            'gimp': [
                "C:\\Program Files\\GIMP 2\\bin\\gimp-2.10.exe",
                "C:\\Program Files\\GIMP 2\\gimp.exe"
            ],
            'photoshop': [
                "C:\\Program Files\\Adobe\\Adobe Photoshop *\\Photoshop.exe",
                "C:\\Program Files (x86)\\Adobe\\Adobe Photoshop *\\Photoshop.exe"
            ],
            'word': [
                "C:\\Program Files\\Microsoft Office\\root\\Office*\\WINWORD.EXE",
                "C:\\Program Files (x86)\\Microsoft Office\\root\\Office*\\WINWORD.EXE"
            ],
            'excel': [
                "C:\\Program Files\\Microsoft Office\\root\\Office*\\EXCEL.EXE",
                "C:\\Program Files (x86)\\Microsoft Office\\root\\Office*\\EXCEL.EXE"
            ],
            'powerpoint': [
                "C:\\Program Files\\Microsoft Office\\root\\Office*\\POWERPNT.EXE",
                "C:\\Program Files (x86)\\Microsoft Office\\root\\Office*\\POWERPNT.EXE"
            ],
            'outlook': [
                "C:\\Program Files\\Microsoft Office\\root\\Office*\\OUTLOOK.EXE",
                "C:\\Program Files (x86)\\Microsoft Office\\root\\Office*\\OUTLOOK.EXE"
            ]
        }

        # Проверяем специальные пути
        if app_name in special_paths:
            for pattern in special_paths[app_name]:
                matches = glob.glob(pattern)
                if matches:
                    # Берем первый найденный EXE
                    for match in matches:
                        if match.endswith('.exe') and os.path.exists(match):
                            self.app_cache[app_name] = match
                            return match

        # Общий поиск по системным папкам
        search_paths = [
            r"C:\Program Files",
            r"C:\Program Files (x86)",
            os.path.expandvars(r"%USERPROFILE%\AppData\Local\Programs"),
            os.path.expandvars(r"%USERPROFILE%\AppData\Roaming\Microsoft\Windows\Start Menu\Programs"),
            r"C:\Windows\System32",
            r"C:\Windows"
        ]

        for search_path in search_paths:
            if not os.path.exists(search_path):
                continue

            # Ищем EXE файлы
            for root, dirs, files in os.walk(search_path):
                # Ограничиваем глубину поиска для скорости
                depth = root.replace(search_path, '').count(os.sep)
                if depth > 3:
                    continue

                for file in files:
                    if file.lower().endswith('.exe'):
                        # Проверяем полное совпадение
                        if file.lower() == f"{app_name}.exe":
                            full_path = os.path.join(root, file)
                            self.app_cache[app_name] = full_path
                            return full_path
                        # Проверяем частичное совпадение
                        elif file.lower().startswith(app_name) and app_name in file.lower():
                            full_path = os.path.join(root, file)
                            # Проверяем, что это основной EXE, не helper/update
                            if not any(x in file.lower() for x in ['helper', 'update', 'install', 'uninstall', 'setup']):
                                self.app_cache[app_name] = full_path
                                return full_path

        # Поиск в реестре Windows
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                               r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths")
            try:
                subkey = winreg.OpenKey(key, f"{app_name}.exe")
                value, _ = winreg.QueryValueEx(subkey, None)
                if os.path.exists(value):
                    self.app_cache[app_name] = value
                    return value
            except:
                pass
        except:
            pass

        return None

    def launch_application(self, path, args=None):
        """Запуск EXE приложения"""
        try:
            if args:
                # Запуск с параметрами
                cmd = [path] + args
                subprocess.Popen(cmd, shell=False)
            else:
                # Простой запуск
                subprocess.Popen([path], shell=False)

            self.output_text.insert(tk.END, f"✅ Запущено: {os.path.basename(path)}\n")
        except Exception as e:
            self.output_text.insert(tk.END, f"❌ Ошибка запуска: {e}\n")

    def register_commands(self):
        """Регистрация всех команд"""

        # Системные команды
        self.commands['help'] = self.cmd_help
        self.commands['clear'] = self.cmd_clear
        self.commands['cls'] = self.cmd_clear
        self.commands['exit'] = self.cmd_exit
        self.commands['quit'] = self.cmd_exit

        # Управление окном
        self.commands['resize'] = self.cmd_resize
        self.commands['position'] = self.cmd_position

        # Управление файлами
        self.commands['ls'] = self.cmd_ls
        self.commands['dir'] = self.cmd_ls
        self.commands['cd'] = self.cmd_cd
        self.commands['pwd'] = self.cmd_pwd
        self.commands['mkdir'] = self.cmd_mkdir
        self.commands['rmdir'] = self.cmd_rmdir
        self.commands['rm'] = self.cmd_rm
        self.commands['del'] = self.cmd_rm
        self.commands['copy'] = self.cmd_copy
        self.commands['cp'] = self.cmd_copy
        self.commands['move'] = self.cmd_move
        self.commands['mv'] = self.cmd_move
        self.commands['rename'] = self.cmd_rename
        self.commands['ren'] = self.cmd_rename
        self.commands['cat'] = self.cmd_cat
        self.commands['type'] = self.cmd_cat
        self.commands['echo'] = self.cmd_echo
        self.commands['touch'] = self.cmd_touch

        # Системная информация
        self.commands['sysinfo'] = self.cmd_sysinfo
        self.commands['winver'] = self.cmd_winver
        self.commands['uptime'] = self.cmd_uptime
        self.commands['cpu'] = self.cmd_cpu
        self.commands['ram'] = self.cmd_ram
        self.commands['disk'] = self.cmd_disk
        self.commands['ps'] = self.cmd_ps
        self.commands['tasklist'] = self.cmd_ps
        self.commands['kill'] = self.cmd_kill
        self.commands['taskkill'] = self.cmd_kill

        # Настройка темы
        self.commands['theme'] = self.cmd_theme
        self.commands['setcolor'] = self.cmd_setcolor
        self.commands['setopacity'] = self.cmd_setopacity
        self.commands['setfont'] = self.cmd_setfont

        # Другие команды
        self.commands['calc'] = self.cmd_calc
        self.commands['shutdown'] = self.cmd_shutdown
        self.commands['restart'] = self.cmd_restart
        self.commands['lock'] = self.cmd_lock
        self.commands['notify'] = self.cmd_notify
        self.commands['screenshot'] = self.cmd_screenshot
        self.commands['download'] = self.cmd_download
        self.commands['ping'] = self.cmd_ping
        self.commands['weather'] = self.cmd_weather
        self.commands['news'] = self.cmd_news
        self.commands['joke'] = self.cmd_joke
        self.commands['fact'] = self.cmd_fact

        # Команды поддержки
        self.commands['support_autor'] = self.cmd_support_autor
        self.commands['donate'] = self.cmd_support_autor
        self.commands['support'] = self.cmd_support
        self.commands['open'] = self.cmd_open

    # ==================== КОМАНДЫ ====================

    def cmd_help(self, args):
        """Вывод справки"""
        help_text = """
╔══════════════════════════════════════════════════════════════╗
║                      📚 СПРАВКА ПО КОМАНДАМ                ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  УПРАВЛЕНИЕ ОКНОМ:                                          ║
║    resize [W] [H]          - изменить размер                ║
║    resize +W +H            - увеличить размер               ║
║    resize -W -H            - уменьшить размер               ║
║    position X Y            - установить позицию             ║
║    position center         - центрировать окно              ║
║                                                              ║
║  ФАЙЛОВАЯ СИСТЕМА:                                          ║
║    ls                      - список файлов                  ║
║    cd [dir]                - сменить директорию            ║
║    pwd                     - текущая директория             ║
║    mkdir [name]            - создать папку                 ║
║    rm [file]               - удалить файл                  ║
║    cp [src] [dst]          - копировать файл               ║
║    mv [src] [dst]          - переместить файл              ║
║    cat [file]              - показать содержимое           ║
║                                                              ║
║  СИСТЕМНЫЕ:                                                 ║
║    sysinfo                 - информация о системе          ║
║    cpu                     - загрузка CPU                  ║
║    ram                     - использование RAM             ║
║    ps                      - список процессов              ║
║    kill [PID/name]         - завершить процесс             ║
║    shutdown [time]         - выключить компьютер           ║
║    restart [time]          - перезагрузить компьютер       ║
║    lock                    - заблокировать экран           ║
║                                                              ║
║  НАСТРОЙКИ:                                                 ║
║    theme [name]            - сменить тему                  ║
║    setcolor [bg] [fg]      - настроить цвета              ║
║    setopacity [0.0-1.0]    - прозрачность                  ║
║    setfont [family] [size] - шрифт                         ║
║                                                              ║
║  ПОДДЕРЖКА:                                                 ║
║    support_autor           - открыть страницу донатов      ║
║    donate                  - то же самое                   ║
║                                                              ║
║  ДРУГИЕ:                                                    ║
║    calc [выражение]        - калькулятор                   ║
║    ping [host]             - пинг хоста                    ║
║    weather [city]          - погода                        ║
║    joke                    - шутка                         ║
║    screenshot              - сделать скриншот              ║
║                                                              ║
║  БЫСТРЫЙ ЗАПУСК:                                            ║
║    +[приложение]           - запустить приложение          ║
║    +chrome youtube.com     - открыть сайт в Chrome         ║
║                                                              ║
║  Горячие клавиши:                                           ║
║    Ctrl+Стрелки            - перемещение окна              ║
║    Ctrl+Home               - центрировать окно             ║
║    Ctrl+End                - окно в угол                   ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""
        return help_text

    def cmd_clear(self, args):
        """Очистка экрана"""
        self.output_text.delete(1.0, tk.END)
        return None

    def cmd_exit(self, args):
        """Выход из терминала"""
        self.root.quit()
        return None

    def cmd_resize(self, args):
        """Изменение размера окна"""
        if not args:
            return "❌ Использование: resize [ширина] [высота]"

        if args[0] == 'fullscreen':
            self.is_fullscreen = not self.is_fullscreen
            if self.is_fullscreen:
                self.root.attributes('-fullscreen', True)
                return "✅ Полноэкранный режим включен"
            else:
                self.root.attributes('-fullscreen', False)
                return "✅ Полноэкранный режим выключен"

        if len(args) >= 2:
            try:
                width = int(args[0])
                height = int(args[1])
                self.root.geometry(f"{width}x{height}")
                return f"✅ Размер изменен: {width}x{height}"
            except ValueError:
                return "❌ Неверный формат размера"

        return "❌ Использование: resize [ширина] [высота]"

    def cmd_position(self, args):
        """Установка позиции окна"""
        if not args:
            return "❌ Использование: position [x] [y]"

        if args[0] == 'center':
            screen_width = self.root.winfo_screenwidth()
            screen_height = self.root.winfo_screenheight()
            x = (screen_width - self.root.winfo_width()) // 2
            y = (screen_height - self.root.winfo_height()) // 2
            self.root.geometry(f"+{x}+{y}")
            return "✅ Окно центрировано"

        if len(args) >= 2:
            try:
                x = int(args[0])
                y = int(args[1])
                self.root.geometry(f"+{x}+{y}")
                return f"✅ Позиция установлена: ({x}, {y})"
            except ValueError:
                return "❌ Неверный формат позиции"

        return "❌ Использование: position [x] [y] или position center"

    def cmd_ls(self, args):
        """Список файлов"""
        path = self.current_directory
        if args:
            path = os.path.join(self.current_directory, args[0])

        try:
            files = os.listdir(path)
            files.sort()

            dirs = []
            files_list = []
            for item in files:
                full_path = os.path.join(path, item)
                if os.path.isdir(full_path):
                    dirs.append(f"[{item}]")
                else:
                    size = os.path.getsize(full_path)
                    if size < 1024:
                        size_str = f"{size} B"
                    elif size < 1024*1024:
                        size_str = f"{size/1024:.1f} KB"
                    else:
                        size_str = f"{size/1024/1024:.1f} MB"
                    files_list.append(f"{item} ({size_str})")

            result = "📁 " + "  ".join(dirs) + "\n" if dirs else ""
            result += "📄 " + "  ".join(files_list) if files_list else ""
            return result or "📁 Пустая папка"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_cd(self, args):
        """Смена директории"""
        if not args:
            return self.current_directory

        path = args[0]
        if not os.path.isabs(path):
            path = os.path.join(self.current_directory, path)

        try:
            os.chdir(path)
            self.current_directory = os.getcwd()
            return f"📁 {self.current_directory}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_pwd(self, args):
        """Текущая директория"""
        return self.current_directory

    def cmd_mkdir(self, args):
        """Создание папки"""
        if not args:
            return "❌ Использование: mkdir [имя_папки]"

        path = os.path.join(self.current_directory, args[0])
        try:
            os.makedirs(path, exist_ok=True)
            return f"✅ Папка создана: {path}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_rmdir(self, args):
        """Удаление папки"""
        if not args:
            return "❌ Использование: rmdir [имя_папки]"

        path = os.path.join(self.current_directory, args[0])
        try:
            os.rmdir(path)
            return f"✅ Папка удалена: {path}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_rm(self, args):
        """Удаление файла"""
        if not args:
            return "❌ Использование: rm [имя_файла]"

        path = os.path.join(self.current_directory, args[0])
        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
            return f"✅ Удалено: {path}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_copy(self, args):
        """Копирование файла"""
        if len(args) < 2:
            return "❌ Использование: cp [источник] [назначение]"

        src = os.path.join(self.current_directory, args[0])
        dst = os.path.join(self.current_directory, args[1])
        try:
            if os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)
            return f"✅ Скопировано: {src} → {dst}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_move(self, args):
        """Перемещение файла"""
        if len(args) < 2:
            return "❌ Использование: mv [источник] [назначение]"

        src = os.path.join(self.current_directory, args[0])
        dst = os.path.join(self.current_directory, args[1])
        try:
            shutil.move(src, dst)
            return f"✅ Перемещено: {src} → {dst}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_rename(self, args):
        """Переименование файла"""
        if len(args) < 2:
            return "❌ Использование: rename [старое_имя] [новое_имя]"

        old = os.path.join(self.current_directory, args[0])
        new = os.path.join(self.current_directory, args[1])
        try:
            os.rename(old, new)
            return f"✅ Переименовано: {old} → {new}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_cat(self, args):
        """Показать содержимое файла"""
        if not args:
            return "❌ Использование: cat [имя_файла]"

        path = os.path.join(self.current_directory, args[0])
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_echo(self, args):
        """Вывод текста"""
        if not args:
            return ""
        return ' '.join(args)

    def cmd_touch(self, args):
        """Создать пустой файл"""
        if not args:
            return "❌ Использование: touch [имя_файла]"

        path = os.path.join(self.current_directory, args[0])
        try:
            with open(path, 'w') as f:
                pass
            return f"✅ Файл создан: {path}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_sysinfo(self, args):
        """Информация о системе"""
        import platform

        info = f"""
╔══════════════════════════════════════════════════════════════╗
║                    💻 ИНФОРМАЦИЯ О СИСТЕМЕ                  ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  Операционная система: {platform.system()} {platform.release()}
║  Версия: {platform.version()}
║  Архитектура: {platform.machine()}
║  Процессор: {platform.processor()}
║  Python: {platform.python_version()}
║  Имя компьютера: {platform.node()}
║  Пользователь: {os.getlogin()}
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""
        return info

    def cmd_winver(self, args):
        """Версия Windows"""
        import platform
        return f"Windows {platform.version()}"

    def cmd_uptime(self, args):
        """Время работы системы"""
        uptime_seconds = time.time() - psutil.boot_time()
        days = int(uptime_seconds // 86400)
        hours = int((uptime_seconds % 86400) // 3600)
        minutes = int((uptime_seconds % 3600) // 60)
        return f"⏱ Время работы: {days}д {hours}ч {minutes}м"

    def cmd_cpu(self, args):
        """Загрузка CPU"""
        cpu_percent = psutil.cpu_percent(interval=1)
        cores = psutil.cpu_count()
        return f"💻 CPU: {cpu_percent}% (Ядер: {cores})"

    def cmd_ram(self, args):
        """Использование RAM"""
        memory = psutil.virtual_memory()
        used_gb = memory.used / (1024**3)
        total_gb = memory.total / (1024**3)
        percent = memory.percent
        return f"🧠 RAM: {used_gb:.1f}GB / {total_gb:.1f}GB ({percent}%)"

    def cmd_disk(self, args):
        """Информация о дисках"""
        result = "💾 ИНФОРМАЦИЯ О ДИСКАХ:\n"
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                total_gb = usage.total / (1024**3)
                used_gb = usage.used / (1024**3)
                free_gb = usage.free / (1024**3)
                percent = usage.percent
                result += f"  {partition.device} ({partition.mountpoint}): "
                result += f"{used_gb:.1f}GB / {total_gb:.1f}GB ({percent}%)\n"
            except:
                pass
        return result

    def cmd_ps(self, args):
        """Список процессов"""
        result = "📋 СПИСОК ПРОЦЕССОВ:\n"
        result += "PID\tИмя\t\t\tCPU\tRAM\n"
        result += "-" * 60 + "\n"

        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                info = proc.info
                pid = info['pid']
                name = info['name'][:20]
                cpu = info['cpu_percent']
                mem = info['memory_percent']
                result += f"{pid}\t{name}\t\t{cpu:.1f}%\t{mem:.1f}%\n"
            except:
                pass

        return result

    def cmd_kill(self, args):
        """Завершить процесс"""
        if not args:
            return "❌ Использование: kill [PID или имя]"

        target = args[0]
        try:
            pid = int(target)
            proc = psutil.Process(pid)
            proc.terminate()
            return f"✅ Процесс {pid} завершен"
        except ValueError:
            killed = 0
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if proc.info['name'].lower().startswith(target.lower()):
                        proc.terminate()
                        killed += 1
                except:
                    pass
            return f"✅ Завершено процессов: {killed}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_theme(self, args):
        """Смена темы"""
        if not args:
            return f"Текущая тема: {self.settings['theme']}\nДоступные темы: dark, light, matrix, hacker, retro, ocean, sunset, neon, cyber"

        theme_name = args[0].lower()
        self.apply_theme(theme_name)
        self.settings['theme'] = theme_name
        return f"✅ Тема применена: {theme_name}"

    def apply_theme(self, theme_name):
        """Применение цветовой темы"""
        themes = {
            'dark': {'bg': '#000000', 'fg': '#00ff00', 'sel': '#003300', 'hover': '#005500'},
            'light': {'bg': '#ffffff', 'fg': '#000000', 'sel': '#e0e0e0', 'hover': '#cccccc'},
            'matrix': {'bg': '#000000', 'fg': '#00ff00', 'sel': '#003300', 'hover': '#00ff00'},
            'hacker': {'bg': '#000000', 'fg': '#33ff33', 'sel': '#003300', 'hover': '#66ff66'},
            'retro': {'bg': '#000000', 'fg': '#ffaa00', 'sel': '#332200', 'hover': '#ffcc44'},
            'ocean': {'bg': '#001122', 'fg': '#00ccff', 'sel': '#003355', 'hover': '#00ddff'},
            'sunset': {'bg': '#2a1a2a', 'fg': '#ff6633', 'sel': '#442233', 'hover': '#ff8855'},
            'neon': {'bg': '#000000', 'fg': '#ff00ff', 'sel': '#330033', 'hover': '#ff44ff'},
            'cyber': {'bg': '#000011', 'fg': '#00ffff', 'sel': '#003333', 'hover': '#44ffff'}
        }

        if theme_name not in themes:
            theme_name = 'dark'

        theme = themes[theme_name]

        bg = theme['bg']
        fg = theme['fg']
        sel = theme['sel']
        hover = theme['hover']

        self.root.configure(bg=bg)
        self.output_text.configure(bg=bg, fg=fg, insertbackground=fg)
        self.output_text.vbar.configure(troughcolor=bg, bg=sel, activebackground=hover)
        self.input_frame.configure(bg=bg)
        self.prompt_label.configure(bg=bg, fg=fg)
        self.input_entry.configure(bg=bg, fg=fg, insertbackground=fg)

        return theme

    def cmd_setcolor(self, args):
        """Ручная настройка цветов"""
        if len(args) < 2:
            return "❌ Использование: setcolor [bg] [fg]"

        try:
            bg = args[0]
            fg = args[1]

            self.root.configure(bg=bg)
            self.output_text.configure(bg=bg, fg=fg, insertbackground=fg)
            self.input_frame.configure(bg=bg)
            self.prompt_label.configure(bg=bg, fg=fg)
            self.input_entry.configure(bg=bg, fg=fg, insertbackground=fg)

            return "✅ Цвета применены"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_setopacity(self, args):
        """Настройка прозрачности"""
        if not args:
            return f"Текущая прозрачность: {self.settings['opacity']}"

        try:
            new_opacity = float(args[0])
            new_opacity = max(0.1, min(1.0, new_opacity))
            self.settings['opacity'] = new_opacity
            self.root.attributes('-alpha', new_opacity)
            return f"✅ Прозрачность: {new_opacity:.1f}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_setfont(self, args):
        """Настройка шрифта"""
        if not args:
            return f"Текущий шрифт: {self.settings['font_family']} {self.settings['font_size']}"

        try:
            if args[0].isdigit():
                size = int(args[0])
                family = self.settings['font_family']
            else:
                family = args[0]
                size = int(args[1]) if len(args) > 1 else self.settings['font_size']

            self.settings['font_family'] = family
            self.settings['font_size'] = size

            font_obj = font.Font(family=family, size=size)
            self.output_text.configure(font=font_obj)
            self.prompt_label.configure(font=font_obj)
            self.input_entry.configure(font=font_obj)

            return f"✅ Шрифт: {family} {size}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_calc(self, args):
        """Калькулятор"""
        if not args:
            return "❌ Использование: calc [выражение]"

        try:
            expression = ' '.join(args)
            result = eval(expression, {"__builtins__": {}}, {})
            return f"{expression} = {result}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_shutdown(self, args):
        """Выключение компьютера"""
        if args and args[0] == 'cancel':
            subprocess.run(['shutdown', '/a'])
            return "✅ Выключение отменено"

        subprocess.run(['shutdown', '/s', '/t', '0'])
        return "🔄 Выключение..."

    def cmd_restart(self, args):
        """Перезагрузка компьютера"""
        subprocess.run(['shutdown', '/r', '/t', '0'])
        return "🔄 Перезагрузка..."

    def cmd_lock(self, args):
        """Блокировка экрана"""
        ctypes.windll.user32.LockWorkStation()
        return "🔒 Экран заблокирован"

    def cmd_notify(self, args):
        """Уведомление"""
        if not args:
            return "❌ Использование: notify [текст]"

        message = ' '.join(args)
        return f"🔔 {message}"

    def cmd_screenshot(self, args):
        """Создание скриншота"""
        try:
            screenshot = ImageGrab.grab()
            filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            path = os.path.join(self.current_directory, filename)
            screenshot.save(path)
            return f"📸 Скриншот сохранен: {path}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_download(self, args):
        """Скачивание файла"""
        if len(args) < 2:
            return "❌ Использование: download [URL] [путь]"

        url = args[0]
        path = ' '.join(args[1:])

        try:
            response = requests.get(url, stream=True)
            total_size = int(response.headers.get('content-length', 0))

            with open(path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            return f"✅ Скачано: {path} ({total_size/1024/1024:.1f} MB)"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_ping(self, args):
        """Пинг хоста"""
        if not args:
            return "❌ Использование: ping [хост]"

        try:
            result = subprocess.run(['ping', '-n', '4', args[0]],
                                  capture_output=True, text=True)
            return result.stdout
        except Exception as e:
            return f"❌ Ошибка: {e}"

    def cmd_weather(self, args):
        """Погода"""
        if not args:
            return "❌ Использование: weather [город]"

        try:
            city = ' '.join(args)
            url = f"http://wttr.in/{city}?format=%l:+%c+%t"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                return f"🌤 {response.text}"
            return "❌ Не удалось получить погоду"
        except:
            return "❌ Не удалось получить погоду"

    def cmd_news(self, args):
        """Новости"""
        try:
            url = "https://feeds.bbci.co.uk/news/rss.xml"
            response = requests.get(url, timeout=5)
            import xml.etree.ElementTree as ET
            root = ET.fromstring(response.content)

            result = "📰 ПОСЛЕДНИЕ НОВОСТИ:\n"
            for item in root.findall('.//item')[:5]:
                title = item.find('title').text
                result += f"  • {title}\n"
            return result
        except:
            return "❌ Не удалось получить новости"

    def cmd_joke(self, args):
        """Шутка"""
        jokes = [
            "Почему программисты путают Хэллоуин с Рождеством? \nПотому что 31 Oct = 25 Dec!",
            "Сколько программистов нужно, чтобы поменять лампочку? \nНисколько, это аппаратная проблема!",
            "Программист просыпается утром и думает: 'У меня есть 1000 способов решить эту проблему, \nно я все еще не знаю, что это за проблема...'"
        ]
        import random
        return random.choice(jokes)

    def cmd_fact(self, args):
        """Интересный факт"""
        facts = [
            "Python был назван в честь комедийного шоу 'Летающий цирк Монти Пайтона'",
            "Первый в мире веб-сайт все еще доступен: info.cern.ch",
            "Средний программист пишет около 100-200 строк кода в день"
        ]
        import random
        return "📚 " + random.choice(facts)

    # ==================== КОМАНДЫ ПОДДЕРЖКИ ====================

    def cmd_support_autor(self, args):
        """Открыть страницу донатов автора"""
        url = "https://www.donationalerts.com/r/pinkyguy"
        try:
            webbrowser.open(url)
            return "✅ Открыта страница поддержки"
        except Exception as e:
            return f"❌ Ошибка открытия браузера: {e}"

    def cmd_support(self, args):
        """Показать информацию о поддержке"""
        return "💰 Поддержать автора: support_autor\nСсылка: https://www.donationalerts.com/r/pinkyguy"

    def cmd_open(self, args):
        """Открыть ссылку в браузере"""
        if not args:
            return "❌ Использование: open [URL]"
        try:
            url = args[0]
            if not url.startswith('http'):
                url = 'https://' + url
            webbrowser.open(url)
            return f"✅ Открыто: {url}"
        except Exception as e:
            return f"❌ Ошибка: {e}"

    # ==================== ГОРЯЧИЕ КЛАВИШИ ====================

    def init_hotkeys(self):
        """Инициализация глобальных горячих клавиш"""
        keyboard.add_hotkey('ctrl+left', lambda: self.move_window(-MOVE_STEP, 0))
        keyboard.add_hotkey('ctrl+right', lambda: self.move_window(MOVE_STEP, 0))
        keyboard.add_hotkey('ctrl+up', lambda: self.move_window(0, -MOVE_STEP))
        keyboard.add_hotkey('ctrl+down', lambda: self.move_window(0, MOVE_STEP))

        keyboard.add_hotkey('ctrl+shift+left', lambda: self.move_window(-MOVE_STEP_BIG, 0))
        keyboard.add_hotkey('ctrl+shift+right', lambda: self.move_window(MOVE_STEP_BIG, 0))
        keyboard.add_hotkey('ctrl+shift+up', lambda: self.move_window(0, -MOVE_STEP_BIG))
        keyboard.add_hotkey('ctrl+shift+down', lambda: self.move_window(0, MOVE_STEP_BIG))

        keyboard.add_hotkey('ctrl+home', lambda: self.move_window_to_center())
        keyboard.add_hotkey('ctrl+end', lambda: self.move_window_to_corner())

        keyboard.add_hotkey('win+space', self.toggle_window)
        keyboard.add_hotkey('win+t', self.show_window)

    def move_window(self, dx, dy):
        x = self.root.winfo_x() + dx
        y = self.root.winfo_y() + dy
        self.root.geometry(f"+{x}+{y}")

    def move_window_to_center(self):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - self.root.winfo_width()) // 2
        y = (screen_height - self.root.winfo_height()) // 2
        self.root.geometry(f"+{x}+{y}")

    def move_window_to_corner(self):
        self.root.geometry("+0+0")

    def toggle_window(self):
        if self.root.winfo_viewable():
            self.root.iconify()
        else:
            self.root.deiconify()
            self.root.lift()

    def show_window(self):
        if not self.root.winfo_viewable():
            self.root.deiconify()
            self.root.lift()

    # ==================== ИСТОРИЯ ====================

    def history_up(self, event):
        if self.history and self.history_index > 0:
            self.history_index -= 1
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, self.history[self.history_index])

    def history_down(self, event):
        if self.history and self.history_index < len(self.history) - 1:
            self.history_index += 1
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, self.history[self.history_index])
        elif self.history_index == len(self.history) - 1:
            self.history_index = len(self.history)
            self.input_entry.delete(0, tk.END)

    def auto_complete(self, event):
        text = self.input_entry.get().strip()
        if not text:
            return "break"

        if not text.startswith('+'):
            matches = [cmd for cmd in self.commands.keys() if cmd.startswith(text)]
            if matches:
                self.input_entry.delete(0, tk.END)
                self.input_entry.insert(0, matches[0])
        else:
            app_name = text[1:].strip()
            matches = [app for app in self.app_cache.keys() if app.startswith(app_name)]
            if matches:
                self.input_entry.delete(0, tk.END)
                self.input_entry.insert(0, '+' + matches[0])

        return "break"

    # ==================== КЭШ ====================

    def load_cache(self):
        cache_file = 'cache.json'
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    self.app_cache = json.load(f)
            except:
                pass

    def save_cache(self):
        cache_file = 'cache.json'
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.app_cache, f, ensure_ascii=False, indent=2)
        except:
            pass

    def load_settings(self):
        settings_file = 'settings.json'
        if os.path.exists(settings_file):
            try:
                with open(settings_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    self.settings.update(loaded)
            except:
                pass

    def save_settings(self):
        settings_file = 'settings.json'
        try:
            with open(settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except:
            pass

    # ==================== ЗАПУСК ====================

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.mainloop()

    def on_close(self):
        self.save_cache()
        self.save_settings()
        self.root.quit()

def main():
    app = TerminalApp()
    app.run()

if __name__ == "__main__":
    main()