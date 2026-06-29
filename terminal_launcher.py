pyinstaller --onefile --windowed --name="TerminalFuture" terminal_core.py#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
TERMINAL FUTURE - LAUNCHER
Точка входа для запуска терминала
Версия 3.0
"""

import sys
import os
import subprocess
import importlib.util

def check_dependencies():
    """Проверка установленных зависимостей"""
    required = [
        ('tkinter', 'tkinter'),
        ('keyboard', 'keyboard'),
        ('pyautogui', 'pyautogui'),
        ('psutil', 'psutil'),
        ('pillow', 'PIL'),
        ('requests', 'requests'),
        ('pywin32', 'win32gui'),
    ]
    
    missing = []
    for module_name, import_name in required:
        try:
            __import__(import_name)
        except ImportError:
            missing.append(module_name)
            
    return missing

def install_dependencies():
    """Установка зависимостей"""
    print("📦 Установка зависимостей...")
    
    # Создаем requirements.txt
    requirements = [
        'keyboard',
        'pyautogui',
        'psutil',
        'pillow',
        'requests',
        'pywin32',
        'pygetwindow',
        'pyperclip',
        'pynput',
    ]
    
    for package in requirements:
        try:
            print(f"  Установка {package}...")
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
        except Exception as e:
            print(f"  ❌ Ошибка установки {package}: {e}")
            return False
            
    print("✅ Все зависимости установлены")
    return True

def main():
    """Точка входа"""
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║                                                              ║")
    print("║     ████████╗███████╗██████╗ ███╗   ███╗██╗███╗   ██╗      ║")
    print("║     ╚══██╔══╝██╔════╝██╔══██╗████╗ ████║██║████╗  ██║      ║")
    print("║        ██║   █████╗  ██████╔╝██╔████╔██║██║██╔██╗ ██║      ║")
    print("║        ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║██║╚██╗██║      ║")
    print("║        ██║   ███████╗██║  ██║██║ ╚═╝ ██║██║██║ ╚████║      ║")
    print("║        ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝      ║")
    print("║                                                              ║")
    print("║               ТЕРМИНАЛ БУДУЩЕГО v3.0                        ║")
    print("║                                                              ║")
    print("║   🚀 Запуск терминала...                                    ║")
    print("║                                                              ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()
    
    # Проверяем зависимости
    missing = check_dependencies()
    if missing:
        print(f"⚠️ Отсутствуют зависимости: {', '.join(missing)}")
        print("🔄 Попытка установки...")
        if not install_dependencies():
            print("❌ Не удалось установить зависимости")
            print("💡 Попробуйте установить вручную:")
            print(f"   pip install {' '.join(missing)}")
            return 1
            
    # Проверяем наличие core модуля
    core_path = 'terminal_core.py'
    plugins_path = 'terminal_plugins.py'
    
    if not os.path.exists(core_path):
        print("❌ Файл terminal_core.py не найден")
        print("💡 Убедитесь, что все файлы находятся в одной директории")
        return 1
        
    # Создаем директории
    os.makedirs('plugins', exist_ok=True)
    
    # Импортируем и запускаем
    try:
        # Загружаем модуль core
        spec = importlib.util.spec_from_file_location('terminal_core', core_path)
        core = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(core)
        
        # Загружаем плагины если есть
        if os.path.exists(plugins_path):
            spec_plugins = importlib.util.spec_from_file_location('terminal_plugins', plugins_path)
            plugins = importlib.util.module_from_spec(spec_plugins)
            spec_plugins.loader.exec_module(plugins)
            
            # Регистрируем плагины
            # Это будет сделано внутри terminal_core при инициализации
        else:
            print("ℹ️ Файл плагинов не найден, работаем в базовом режиме")
            
        # Запускаем
        print("✅ Терминал запускается...")
        print("💡 Для выхода введите 'exit' или нажмите Alt+F4")
        print()
        core.main()
        
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")
        import traceback
        traceback.print_exc()
        return 1
        
    return 0

if __name__ == "__main__":
    sys.exit(main())