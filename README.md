# Steam Download Tracker

Этот скрипт позволяет отслеживать текущую скорость загрузки игр в Steam на Windows, показывая название игры, статус загрузки и скорость. Он универсально ищет Steam на любом месте компьютера и отображает активные загрузки в консоли.

## Особенности

* Автоматическое обнаружение Steam в любом месте компьютера.
* Поддержка реестра Windows для быстрого поиска.
* Сканирование всех дисков на наличие Steam.exe.
* Отображение названия игры (из appmanifest_APPID.acf).
* Отображение статуса загрузки: DOWNLOADING, PAUSED, QUEUED, IDLE.
* Вывод скорости загрузки в Mbps и MiB/s.
* Мониторинг производится 5 раз с интервалом 1 минута.

## Установка

1. Склонируйте репозиторий:

```bash
git clone <URL_репозитория>
```

2. Перейдите в папку проекта:

```bash
cd steam-download-tracker
```

3. Убедитесь, что у вас установлен Python 3.7 или выше.

## Запуск

Запустить скрипт можно командой:

```
python steam-download-tracker.py
```

По умолчанию скрипт использует переменную окружения `STEAM_PATH`, если она установлена, иначе ищет Steam автоматически.

## Пример вывода

```
Steam найден: c:/program files (x86)/steam
Мониторинг загрузки 5 минут с интервалом в 1 минуту

[1/5] Загрузки: 4
Arena Breakout: Infinite                 | QUEUED           | —
Steamworks Common Redistributables       | DOWNLOADING      | 74.16 Mbps (8.84 MiB/s)
ARK: Survival Evolved                    | QUEUED           | —
Counter-Strike 2                         | DOWNLOADING      | 74.16 Mbps (8.84 MiB/s)
[2/5] Загрузки: 4
Arena Breakout: Infinite                 | QUEUED           | —
Steamworks Common Redistributables       | PAUSED           | —
ARK: Survival Evolved                    | QUEUED           | —
Counter-Strike 2                         | PAUSED           | —
```

## Зависимости

* Python стандартная библиотека (os, re, sys, time, dataclasses, typing, string)
