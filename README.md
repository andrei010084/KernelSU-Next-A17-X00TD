# KernelSU-Next A17 для ASUS Zenfone Max Pro M1 (X00TD)

Автоматизированный облачный сборщик (GitHub Actions) кастомного ядра **Linux 4.19** с интегрированным root-драйвером **KernelSU-Next (ветка `legacy`)** и автоматической публикацией готового к установке комплекта в разделе **Releases**.

---

## Что получается в итоге (Состав релиза)

После успешной сборки в разделе **Releases** формируется релиз (`build-YYYYMMDD-HHMM`), содержащий два готовых файла:

1. **`KernelSU-Next-X00TD-YYYYMMDD.zip`** — прошиваемый пакет в формате **AnyKernel3**. Содержит скомпилированный образ ядра с деревом устройств (`Image.gz-dtb`) и скрипт установки, который безопасно заменяет ядро в разделе `boot`, сохраняя родной `ramdisk` и параметры шифрования **LineageOS 24.0**.
2. **`KernelSU_Next_vX.X.X_...-release.apk`** — актуальная версия официального приложения-менеджера **KernelSU-Next**, автоматически загруженная из последнего релиза разработчиков для управления правами суперпользователя и модулями.

---

## Назначение и совместимость

* **Смартфон:** ASUS Zenfone Max Pro M1 (кодовые имена: `X00TD`, `ASUS_X00T_2`, `ASUS_X00TD`, платформа Qualcomm Snapdragon 636 / `sdm660`).
* **Целевая прошивка (сток для сборки):** **LineageOS 24.0 Official (Android 17)** на базе дерева устройств LineageOS 4.19 (разметка Non-A/B, Retrofit Dynamic Partitions, блок `/dev/block/bootdevice/by-name/boot`).
* **Базовое ядро:** Linux **4.19.325** из официального репозитория `LineageOS/android_kernel_asus_sdm660` (собрано на основе конфигурации `vendor/sdm660-perf_defconfig` + фрагмента устройства `vendor/asus/X00TD.config`).

---

## Используемые репозитории и инструменты

| Компонент | Репозиторий / Источник | Ветка / Версия | Назначение |
| :--- | :--- | :--- | :--- |
| **Исходный код ядра** | `LineageOS/android_kernel_asus_sdm660` | `lineage-24.0` (4.19.325) | Официальное ядро LineageOS 24.0 для X00TD |
| **Root-драйвер и менеджер** | `KernelSU-Next/KernelSU-Next` | `legacy` (драйвер) + `latest` (APK) | Поддержка non-GKI ядер 4.19 в режиме Manual Hook |
| **Упаковщик прошивки** | `osm0sis/AnyKernel3` | `master` | Упаковка `Image.gz-dtb` без перезаписи `ramdisk` и `fstab` |
| **Компиляторы (Toolchain)** | Системный `Clang` (Ubuntu 24.04) + `LineageOS GCC 4.9` (aarch64/arm) | `CLANG_TRIPLE` + `CROSS_COMPILE` | Кросс-компиляция ядра ARM64 |

---

## Что интегрировано и изменено в ядре

* **Драйвер KernelSU-Next (ветка `legacy`):** Встроен непосредственно в исходный код ядра (`drivers/kernelsu`) со сборкой в монолит (`CONFIG_KSU=y`).
* **Режим ручных хуков (`CONFIG_KSU_MANUAL_HOOK=y`):** В системные подсистемы ядра внедрены прямые перехватчики системных вызовов, а нестабильный для ядер 4.19 механизм `kprobes` принудительно отключён (`CONFIG_KSU_WITH_KPROBES=n`):
  * `fs/exec.c` (`do_execveat_common`) — перехват вызова `su` и инициализация окружения (`ksu_handle_execveat`, `ksu_handle_execveat_sucompat`).
  * `fs/open.c` (`do_faccessat`) — проверка прав доступа (`ksu_handle_faccessat`).
  * `fs/read_write.c` (`vfs_read`) — перехват чтения системных файлов (`ksu_handle_vfs_read`).
  * `fs/stat.c` (`vfs_statx`) — обработка статуса файлов (`ksu_handle_stat`).
  * `drivers/input/input.c` (`input_event`) — поддержка аппаратного безопасного режима (`ksu_handle_input_handle_event`).
* **Аппаратный безопасный режим (Safe Mode):** Зажатие клавиши уменьшения громкости во время загрузки смартфона автоматически отключает все установленные модули KernelSU в случае сбоя.
* **Очистка конфигурации:** Из сборки исключён неиспользуемый драйвер SAR-датчика `CONFIG_INPUT_SX9310`, отсутствующий в аппаратной части X00TD.

---

## Результат после установки

После прошивки архива и установки APK-менеджера система получает полноценный **root-доступ на уровне ядра** (статус в приложении: **Working / LTS Manual Hook**), поддержку модулей (ZygiskNext, Shamiko, LSPosed и др.) и повышенную скрытность от детектов root без модификации системных разделов и `ramdisk`.

---

## Инструкция по установке на LineageOS 24.0 Official

### 1. Установка на уже установленную LineageOS 24.0
1. Перезагрузите смартфон в **Lineage Recovery** (или TWRP / OrangeFox).
2. Выберите **Apply Update** -> **Apply from ADB** (или выберите файл с SD-карты).
3. Если прошиваете через ПК/ADB, выполните:
   ```bash
   adb sideload KernelSU-Next-X00TD-YYYYMMDD.zip
   ```
   *(В Lineage Recovery подтвердите установку пакета без официальной подписи LineageOS, нажав **Yes**).*
4. Перезагрузите устройство в систему (**Reboot system now**).
5. Установите **`KernelSU_Next_*.apk`** из того же релиза, откройте приложение и проверьте статус **Working**.

### 2. Чистая установка LineageOS 24.0 Official + KernelSU-Next с нуля
1. Прошейте официальный образ **Lineage Recovery** в режиме Fastboot:
   ```bash
   fastboot flash recovery recovery.img
   fastboot reboot recovery
   ```
2. В рекавери выполните сброс данных (**Factory Reset** -> **Format data/factory reset**).
3. Прошейте официальный архив прошивки **LineageOS 24.0**:
   ```bash
   adb sideload lineage-24.0-YYYYMMDD-nightly-X00TD-signed.zip
   ```
4. **Не перезагружаясь в систему** (или перезагрузившись обратно в рекавери, как предложит Lineage Recovery), сразу прошейте архив ядра:
   ```bash
   adb sideload KernelSU-Next-X00TD-YYYYMMDD.zip
   ```
5. Перезагрузитесь в Android, пройдите первоначальную настройку и установите **`KernelSU_Next_*.apk`**.

### 3. Обновление LineageOS 24.0 по воздуху (OTA)
При установке официального OTA-обновления LineageOS стоковое ядро перезапишется обратно. Чтобы сохранить root:
1. Установите OTA-обновление через встроенный апдейтер системы и нажмите **Перезагрузить** (или перезагрузитесь сразу в рекавери).
2. Прошейте **`KernelSU-Next-X00TD-YYYYMMDD.zip`** через рекавери (`adb sideload` или с SD-карты) — все установленные модули и настройки KernelSU сохранятся автоматически.
