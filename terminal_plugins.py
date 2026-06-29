"""
TERMINAL FUTURE - PLUGINS MODULE
Дополнительные функции и плагины
"""

import os
import sys
import json
import threading
import time
import subprocess
import webbrowser
import requests
from datetime import datetime
import random
import string

class PluginManager:
    """Менеджер плагинов"""
    
    def __init__(self, terminal_app):
        self.app = terminal_app
        self.plugins = {}
        self.plugin_dir = "plugins"
        os.makedirs(self.plugin_dir, exist_ok=True)
        self.load_plugins()
        
    def load_plugins(self):
        """Загрузка плагинов"""
        if os.path.exists(self.plugin_dir):
            for filename in os.listdir(self.plugin_dir):
                if filename.endswith('.json'):
                    try:
                        with open(os.path.join(self.plugin_dir, filename), 'r', encoding='utf-8') as f:
                            plugin = json.load(f)
                            self.plugins[plugin['name']] = plugin
                    except:
                        pass
                        
    def register_plugin(self, name, description, author, version, commands):
        """Регистрация плагина"""
        plugin = {
            'name': name,
            'description': description,
            'author': author,
            'version': version,
            'commands': commands,
            'registered': True
        }
        self.plugins[name] = plugin
        
        # Регистрируем команды
        for cmd in commands:
            self.app.commands[cmd] = self.execute_plugin_command
            
        return plugin
        
    def execute_plugin_command(self, args):
        """Выполнение команды плагина"""
        if not args:
            return "❌ Недостаточно аргументов"
            
        cmd = args[0]
        plugin_args = args[1:]
        
        for plugin in self.plugins.values():
            if cmd in plugin.get('commands', {}):
                result = self.execute_plugin_function(plugin['name'], cmd, plugin_args)
                return result
                
        return f"❌ Команда '{cmd}' не найдена в плагинах"
        
    def execute_plugin_function(self, plugin_name, command, args):
        """Выполнение функции плагина"""
        # Здесь реализация выполнения функций плагинов
        return f"✅ Плагин {plugin_name}: команда {command} выполнена"
        
    def list_plugins(self):
        """Список плагинов"""
        if not self.plugins:
            return "📦 Плагины не установлены"
            
        result = "📦 УСТАНОВЛЕННЫЕ ПЛАГИНЫ:\n"
        for name, plugin in self.plugins.items():
            result += f"  • {name} v{plugin.get('version', '1.0')} - {plugin.get('description', 'Нет описания')}\n"
        return result

class ThemePlugin:
    """Плагин для дополнительных тем"""
    
    @staticmethod
    def get_custom_themes():
        """Получить пользовательские темы"""
        themes = {
            'midnight': {'bg': '#0a0a1a', 'fg': '#8b8bff', 'sel': '#1a1a3a', 'hover': '#6b6bdd'},
            'candy': {'bg': '#1a0a1a', 'fg': '#ff88ff', 'sel': '#3a1a3a', 'hover': '#ffaaff'},
            'steam': {'bg': '#1a1a2a', 'fg': '#88ccff', 'sel': '#2a2a4a', 'hover': '#aaddff'},
            'coffee': {'bg': '#2a1a0a', 'fg': '#cc8844', 'sel': '#4a2a1a', 'hover': '#ddaa66'},
            'winter': {'bg': '#1a2a2a', 'fg': '#88dddd', 'sel': '#2a4a4a', 'hover': '#aaeeee'},
            'sunset2': {'bg': '#2a0a0a', 'fg': '#ff6644', 'sel': '#4a1a1a', 'hover': '#ff8866'},
            'garden': {'bg': '#0a1a0a', 'fg': '#66cc44', 'sel': '#1a3a1a', 'hover': '#88dd66'},
            'space': {'bg': '#0a0a1a', 'fg': '#aa66ff', 'sel': '#1a1a3a', 'hover': '#cc88ff'}
        }
        return themes

class SystemTools:
    """Системные утилиты"""
    
    @staticmethod
    def get_battery_info():
        """Информация о батарее"""
        try:
            import psutil
            battery = psutil.sensors_battery()
            if battery:
                percent = battery.percent
                plugged = battery.power_plugged
                status = "🔌 Зарядка" if plugged else "🔋 Разрядка"
                return f"Батарея: {percent}% ({status})"
            return "❌ Информация о батарее недоступна"
        except:
            return "❌ Ошибка получения информации о батарее"
            
    @staticmethod
    def get_gpu_info():
        """Информация о GPU"""
        try:
            # Попытка получить через WMI
            import wmi
            w = wmi.WMI()
            gpus = w.Win32_VideoController()
            result = "🎮 GPU:\n"
            for gpu in gpus:
                result += f"  • {gpu.Name}\n"
                result += f"    Память: {gpu.AdapterRAM / 1024**3:.1f} GB\n" if gpu.AdapterRAM else ""
            return result
        except:
            return "❌ Информация о GPU недоступна"
            
    @staticmethod
    def get_system_uptime():
        """Время работы системы"""
        import psutil
        uptime_seconds = time.time() - psutil.boot_time()
        days = int(uptime_seconds // 86400)
        hours = int((uptime_seconds % 86400) // 3600)
        minutes = int((uptime_seconds % 3600) // 60)
        return f"⏱ Время работы: {days}д {hours}ч {minutes}м"
        
    @staticmethod
    def get_network_info():
        """Информация о сети"""
        import psutil
        net = psutil.net_io_counters()
        result = "🌐 СЕТЬ:\n"
        result += f"  Отправлено: {net.bytes_sent / 1024**2:.1f} MB\n"
        result += f"  Получено: {net.bytes_recv / 1024**2:.1f} MB\n"
        result += f"  Пакетов отправлено: {net.packets_sent:,}\n"
        result += f"  Пакетов получено: {net.packets_recv:,}"
        return result
        
    @staticmethod
    def get_disk_info(drive=None):
        """Информация о диске"""
        import psutil
        if not drive:
            drive = os.path.splitdrive(os.getcwd())[0] + '\\'
        try:
            usage = psutil.disk_usage(drive)
            total_gb = usage.total / 1024**3
            used_gb = usage.used / 1024**3
            free_gb = usage.free / 1024**3
            percent = usage.percent
            return f"💾 {drive}: {used_gb:.1f}GB / {total_gb:.1f}GB ({percent}%)"
        except:
            return f"❌ Информация о диске {drive} недоступна"

class FileTools:
    """Утилиты для работы с файлами"""
    
    @staticmethod
    def find_files(directory, pattern):
        """Поиск файлов"""
        import glob
        import os
        
        if not os.path.exists(directory):
            return f"❌ Директория '{directory}' не найдена"
            
        result = f"🔍 ПОИСК ФАЙЛОВ: {pattern}\n"
        files = glob.glob(os.path.join(directory, '**', pattern), recursive=True)
        
        if not files:
            result += "  Файлы не найдены"
        else:
            for file in files[:50]:  # Ограничиваем вывод
                size = os.path.getsize(file)
                if size < 1024:
                    size_str = f"{size} B"
                elif size < 1024**2:
                    size_str = f"{size/1024:.1f} KB"
                else:
                    size_str = f"{size/1024**2:.1f} MB"
                result += f"  • {file} ({size_str})\n"
            if len(files) > 50:
                result += f"  ... и еще {len(files) - 50} файлов"
                
        return result
        
    @staticmethod
    def get_file_info(filepath):
        """Информация о файле"""
        import os
        from datetime import datetime
        
        if not os.path.exists(filepath):
            return f"❌ Файл '{filepath}' не найден"
            
        stat = os.stat(filepath)
        result = f"📄 ИНФОРМАЦИЯ О ФАЙЛЕ: {os.path.basename(filepath)}\n"
        result += f"  Путь: {filepath}\n"
        result += f"  Размер: {stat.st_size} байт\n"
        result += f"  Создан: {datetime.fromtimestamp(stat.st_ctime)}\n"
        result += f"  Изменен: {datetime.fromtimestamp(stat.st_mtime)}\n"
        result += f"  Доступ: {oct(stat.st_mode)[-3:]}"
        return result
        
    @staticmethod
    def get_directory_stats(directory):
        """Статистика директории"""
        import os
        
        if not os.path.exists(directory):
            return f"❌ Директория '{directory}' не найдена"
            
        total_size = 0
        file_count = 0
        dir_count = 0
        
        for root, dirs, files in os.walk(directory):
            dir_count += len(dirs)
            file_count += len(files)
            for file in files:
                try:
                    total_size += os.path.getsize(os.path.join(root, file))
                except:
                    pass
                    
        result = f"📊 СТАТИСТИКА ДИРЕКТОРИИ: {directory}\n"
        result += f"  Папок: {dir_count}\n"
        result += f"  Файлов: {file_count}\n"
        result += f"  Общий размер: {total_size / 1024**2:.1f} MB"
        return result

class NetworkTools:
    """Сетевые утилиты"""
    
    @staticmethod
    def check_port(host, port):
        """Проверка порта"""
        import socket
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex((host, port))
            sock.close()
            if result == 0:
                return f"✅ Порт {port} открыт на {host}"
            return f"❌ Порт {port} закрыт на {host}"
        except:
            return f"❌ Ошибка проверки порта {port}"
            
    @staticmethod
    def get_my_ip():
        """Получение внешнего IP"""
        try:
            response = requests.get('https://api.ipify.org', timeout=5)
            return f"🌐 Ваш IP: {response.text}"
        except:
            return "❌ Не удалось определить IP"
            
    @staticmethod
    def get_dns_info(domain):
        """Информация о DNS"""
        import socket
        try:
            ips = socket.gethostbyname_ex(domain)
            result = f"🔍 DNS ИНФОРМАЦИЯ: {domain}\n"
            result += f"  IP адреса:\n"
            for ip in ips[2]:
                result += f"    • {ip}\n"
            return result
        except:
            return f"❌ Не удалось получить DNS информацию для {domain}"
            
    @staticmethod
    def trace_route(host):
        """Трассировка маршрута"""
        try:
            import subprocess
            result = subprocess.run(['tracert', '-d', '-h', '10', host], 
                                  capture_output=True, text=True)
            return result.stdout
        except:
            return f"❌ Ошибка трассировки до {host}"

class TextTools:
    """Утилиты для работы с текстом"""
    
    @staticmethod
    def generate_password(length=12):
        """Генерация пароля"""
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        password = ''.join(random.choice(chars) for _ in range(length))
        return f"🔑 Пароль: {password}"
        
    @staticmethod
    def count_words(text):
        """Подсчет слов"""
        words = text.split()
        return f"📊 Слов: {len(words)}, Символов: {len(text)}"
        
    @staticmethod
    def reverse_text(text):
        """Переворот текста"""
        return text[::-1]
        
    @staticmethod
    def to_uppercase(text):
        """В верхний регистр"""
        return text.upper()
        
    @staticmethod
    def to_lowercase(text):
        """В нижний регистр"""
        return text.lower()
        
    @staticmethod
    def find_replace(text, find, replace):
        """Поиск и замена"""
        return text.replace(find, replace)
        
    @staticmethod
    def remove_duplicates(text):
        """Удаление дубликатов слов"""
        words = text.split()
        seen = set()
        result = []
        for word in words:
            if word not in seen:
                seen.add(word)
                result.append(word)
        return ' '.join(result)

class DateTimeTools:
    """Утилиты для работы с датой и временем"""
    
    @staticmethod
    def get_current_time():
        """Текущее время"""
        now = datetime.now()
        return f"🕐 {now.strftime('%H:%M:%S')}"
        
    @staticmethod
    def get_current_date():
        """Текущая дата"""
        now = datetime.now()
        return f"📅 {now.strftime('%A, %d %B %Y')}"
        
    @staticmethod
    def calculate_days_between(date1, date2):
        """Дней между датами"""
        from datetime import datetime
        try:
            d1 = datetime.strptime(date1, '%Y-%m-%d')
            d2 = datetime.strptime(date2, '%Y-%m-%d')
            days = abs((d2 - d1).days)
            return f"📅 Дней между датами: {days}"
        except:
            return "❌ Неверный формат даты (YYYY-MM-DD)"
            
    @staticmethod
    def add_days_to_date(date, days):
        """Добавить дни к дате"""
        from datetime import datetime, timedelta
        try:
            d = datetime.strptime(date, '%Y-%m-%d')
            new_date = d + timedelta(days=days)
            return f"📅 {new_date.strftime('%Y-%m-%d')}"
        except:
            return "❌ Неверный формат даты (YYYY-MM-DD)"

class MathTools:
    """Математические утилиты"""
    
    @staticmethod
    def fibonacci(n):
        """Числа Фибоначчи"""
        try:
            n = int(n)
            a, b = 0, 1
            result = []
            for _ in range(n):
                result.append(a)
                a, b = b, a + b
            return f"📊 Фибоначчи: {', '.join(map(str, result))}"
        except:
            return "❌ Введите целое число"
            
    @staticmethod
    def is_prime(n):
        """Проверка на простоту"""
        try:
            n = int(n)
            if n < 2:
                return f"❌ {n} не является простым"
            for i in range(2, int(n**0.5) + 1):
                if n % i == 0:
                    return f"❌ {n} не является простым"
            return f"✅ {n} является простым"
        except:
            return "❌ Введите целое число"
            
    @staticmethod
    def factorial(n):
        """Факториал"""
        try:
            n = int(n)
            if n < 0:
                return "❌ Факториал определен только для неотрицательных чисел"
            result = 1
            for i in range(2, n + 1):
                result *= i
            return f"📊 {n}! = {result}"
        except:
            return "❌ Введите целое число"

class ConverterTools:
    """Конвертеры"""
    
    @staticmethod
    def temperature(value, from_unit, to_unit):
        """Конвертер температуры"""
        try:
            value = float(value)
            # Переводим в Цельсий
            if from_unit.lower() == 'f':
                celsius = (value - 32) * 5/9
            elif from_unit.lower() == 'k':
                celsius = value - 273.15
            else:
                celsius = value
                
            # Переводим в нужную единицу
            if to_unit.lower() == 'f':
                result = celsius * 9/5 + 32
            elif to_unit.lower() == 'k':
                result = celsius + 273.15
            else:
                result = celsius
                
            return f"🌡 {value}{from_unit.upper()} = {result:.2f}{to_unit.upper()}"
        except:
            return "❌ Неверный формат"
            
    @staticmethod
    def length(value, from_unit, to_unit):
        """Конвертер длины"""
        units = {
            'm': 1,
            'km': 1000,
            'cm': 0.01,
            'mm': 0.001,
            'mi': 1609.344,
            'ft': 0.3048,
            'in': 0.0254
        }
        try:
            value = float(value)
            if from_unit not in units or to_unit not in units:
                return "❌ Неподдерживаемая единица измерения"
            meters = value * units[from_unit]
            result = meters / units[to_unit]
            return f"📏 {value}{from_unit} = {result:.4f}{to_unit}"
        except:
            return "❌ Неверный формат"
            
    @staticmethod
    def currency(value, from_currency, to_currency):
        """Конвертер валют"""
        try:
            # Используем API для получения курса
            url = f"https://api.exchangerate-api.com/v4/latest/{from_currency.upper()}"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                rate = data['rates'].get(to_currency.upper())
                if rate:
                    result = float(value) * rate
                    return f"💱 {value} {from_currency.upper()} = {result:.2f} {to_currency.upper()}"
            return "❌ Не удалось получить курс валют"
        except:
            return "❌ Ошибка конвертации"
            
    @staticmethod
    def weight(value, from_unit, to_unit):
        """Конвертер веса"""
        units = {
            'kg': 1,
            'g': 0.001,
            'mg': 0.000001,
            'lb': 0.453592,
            'oz': 0.0283495
        }
        try:
            value = float(value)
            if from_unit not in units or to_unit not in units:
                return "❌ Неподдерживаемая единица измерения"
            kg = value * units[from_unit]
            result = kg / units[to_unit]
            return f"⚖ {value}{from_unit} = {result:.4f}{to_unit}"
        except:
            return "❌ Неверный формат"

# Регистрация плагинов
def register_all_plugins(app):
    """Регистрация всех плагинов"""
    plugin_manager = PluginManager(app)
    
    # Регистрируем системные команды
    app.commands['battery'] = lambda args: SystemTools.get_battery_info()
    app.commands['gpu'] = lambda args: SystemTools.get_gpu_info()
    app.commands['uptime'] = lambda args: SystemTools.get_system_uptime()
    app.commands['netinfo'] = lambda args: SystemTools.get_network_info()
    app.commands['diskinfo'] = lambda args: SystemTools.get_disk_info(args[0] if args else None)
    
    # Регистрируем файловые команды
    app.commands['find'] = lambda args: FileTools.find_files(args[0] if args else '.', args[1] if len(args) > 1 else '*')
    app.commands['fileinfo'] = lambda args: FileTools.get_file_info(args[0]) if args else "❌ Укажите файл"
    app.commands['dirstats'] = lambda args: FileTools.get_directory_stats(args[0]) if args else "❌ Укажите директорию"
    
    # Регистрируем сетевые команды
    app.commands['portcheck'] = lambda args: NetworkTools.check_port(args[0], int(args[1])) if len(args) >= 2 else "❌ Использование: portcheck [хост] [порт]"
    app.commands['myip'] = lambda args: NetworkTools.get_my_ip()
    app.commands['dns'] = lambda args: NetworkTools.get_dns_info(args[0]) if args else "❌ Укажите домен"
    app.commands['tracert'] = lambda args: NetworkTools.trace_route(args[0]) if args else "❌ Укажите хост"
    
    # Регистрируем текстовые команды
    app.commands['genpass'] = lambda args: TextTools.generate_password(int(args[0]) if args else 12)
    app.commands['count'] = lambda args: TextTools.count_words(' '.join(args)) if args else "❌ Введите текст"
    app.commands['reverse'] = lambda args: TextTools.reverse_text(' '.join(args)) if args else "❌ Введите текст"
    app.commands['upper'] = lambda args: TextTools.to_uppercase(' '.join(args)) if args else "❌ Введите текст"
    app.commands['lower'] = lambda args: TextTools.to_lowercase(' '.join(args)) if args else "❌ Введите текст"
    
    # Регистрируем дату/время
    app.commands['time'] = lambda args: DateTimeTools.get_current_time()
    app.commands['date'] = lambda args: DateTimeTools.get_current_date()
    app.commands['daysbetween'] = lambda args: DateTimeTools.calculate_days_between(args[0], args[1]) if len(args) >= 2 else "❌ Использование: daysbetween [дата1] [дата2]"
    
    # Регистрируем математические команды
    app.commands['fib'] = lambda args: MathTools.fibonacci(args[0]) if args else "❌ Введите число"
    app.commands['prime'] = lambda args: MathTools.is_prime(args[0]) if args else "❌ Введите число"
    app.commands['fact'] = lambda args: MathTools.factorial(args[0]) if args else "❌ Введите число"
    
    # Регистрируем конвертеры
    app.commands['convtemp'] = lambda args: ConverterTools.temperature(args[0], args[1], args[2]) if len(args) >= 3 else "❌ Использование: convtemp [значение] [C/F/K] [C/F/K]"
    app.commands['convlen'] = lambda args: ConverterTools.length(args[0], args[1], args[2]) if len(args) >= 3 else "❌ Использование: convlen [значение] [единица] [единица]"
    app.commands['convcur'] = lambda args: ConverterTools.currency(args[0], args[1], args[2]) if len(args) >= 3 else "❌ Использование: convcur [значение] [валюта] [валюта]"
    app.commands['convweight'] = lambda args: ConverterTools.weight(args[0], args[1], args[2]) if len(args) >= 3 else "❌ Использование: convweight [значение] [единица] [единица]"
    
    # Команды управления плагинами
    app.commands['plugins'] = lambda args: plugin_manager.list_plugins()
    app.commands['plugin'] = lambda args: plugin_manager.execute_plugin_command(['plugin'] + args)
    
    return plugin_manager

def add_quick_launch_commands(app):
    """Добавление команд для быстрого запуска популярных приложений"""
    
    quick_commands = {
        # Браузеры
        'chrome': ['chrome.exe', 'google chrome'],
        'firefox': ['firefox.exe'],
        'edge': ['msedge.exe'],
        'opera': ['opera.exe'],
        'brave': ['brave.exe'],
        
        # Медиа
        'spotify': ['spotify.exe'],
        'vlc': ['vlc.exe'],
        'gimp': ['gimp-2.10.exe', 'gimp.exe'],
        'photoshop': ['photoshop.exe'],
        
        # Офис
        'word': ['winword.exe'],
        'excel': ['excel.exe'],
        'powerpoint': ['powerpnt.exe'],
        'outlook': ['outlook.exe'],
        
        # Кодинг
        'vscode': ['code.exe'],
        'pycharm': ['pycharm64.exe'],
        'sublime': ['sublime_text.exe'],
        'notepad++': ['notepad++.exe'],
        
        # Системные
        'explorer': ['explorer.exe'],
        'taskmgr': ['taskmgr.exe'],
        'control': ['control.exe'],
        'regedit': ['regedit.exe'],
        
        # Соцсети
        'telegram': ['telegram.exe'],
        'discord': ['discord.exe'],
        'whatsapp': ['whatsapp.exe'],
        'slack': ['slack.exe'],
        
        # Игры
        'steam': ['steam.exe'],
        'minecraft': ['minecraft.exe'],
        'roblox': ['robloxplayerlauncher.exe'],
        'epicgames': ['epicgameslauncher.exe'],
    }
    
    for cmd, executables in quick_commands.items():
        if cmd not in app.commands:
            app.commands[cmd] = lambda args, exes=executables: launch_quick_application(exes, args)
            
    # Добавляем приложения в кэш
    for cmd, executables in quick_commands.items():
        # Ищем в системе
        for exe in executables:
            found = app.search_application(exe.replace('.exe', ''))
            if found:
                app.app_cache[cmd] = found
                break

def launch_quick_application(executables, args):
    """Запуск быстрого приложения"""
    import subprocess
    import os
    
    for exe in executables:
        try:
            subprocess.Popen([exe] + args, shell=True)
            return f"✅ Запущено: {exe}"
        except:
            continue
            
    return f"❌ Не удалось запустить {executables[0]}"

def main():
    """Тестовый запуск"""
    print("Terminal Future - Plugins Module")
    print("Этот модуль предназначен для расширения функциональности терминала")
    print("Используйте его вместе с terminal_core.py")

if __name__ == "__main__":
    main()