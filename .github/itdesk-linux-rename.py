# Linux: переименование пакета rustdesk -> itdesk (как для школьника).
# Зачем: программа сама считает, что её зовут «itdesk» (get_app_name), и по этому имени
# включает службу (systemctl enable itdesk), ищет свои процессы и ярлык itdesk.desktop.
# А пакет ставил всё под именем rustdesk — из-за этого кнопка «Установить службу» в программе
# не находила службу. Теперь везде одно имя:
#   пакет itdesk, программа /usr/bin/itdesk, папка /usr/share/itdesk, служба itdesk.service,
#   ярлык itdesk.desktop, иконка itdesk, ссылки itdesk://.
# Библиотеку librustdesk.so НЕ трогаем — это внутренности, программа ищет её по этому имени.
# Запускается из itdesk-brand.sh только на Linux. Каждая замена проверяется — иначе ошибка.
import re, shutil, sys
from pathlib import Path

NAME = "itdesk"
R = re.compile(r"(?<![A-Za-z_])rustdesk")          # «rustdesk», но не «librustdesk»

def must(cond, what):
    if not cond:
        sys.exit("itdesk-linux-rename: не получилось — " + what)

# 1) файлы службы и ярлыков: делаем копии с нашим именем и правим внутри
for src, dst in (("res/rustdesk.service", "res/itdesk.service"),
                 ("res/rustdesk.desktop", "res/itdesk.desktop"),
                 ("res/rustdesk-link.desktop", "res/itdesk-link.desktop")):
    s = Path(src).read_text()
    s = s.replace("Description=RustDesk", "Description=itdesk")
    s = R.sub(NAME, s)                               # Exec, Icon, TryExec, StartupWMClass, pkill, PIDFile, схема ссылок
    Path(dst).write_text(s)
must("ExecStart=/usr/bin/itdesk --service" in Path("res/itdesk.service").read_text(), "служба")
must("Exec=itdesk %u" in Path("res/itdesk.desktop").read_text(), "ярлык")
must("x-scheme-handler/itdesk" in Path("res/itdesk-link.desktop").read_text(), "ссылки itdesk://")

# 2) скрипты установки/удаления deb-пакета: все пути и имя службы
for f in ("res/DEBIAN/preinst", "res/DEBIAN/postinst", "res/DEBIAN/prerm", "res/DEBIAN/postrm"):
    p = Path(f); s = R.sub(NAME, p.read_text()); p.write_text(s)
    must("rustdesk" not in s.replace("librustdesk", ""), f)

# 3) rpm-пакеты (Fedora и openSUSE): имя пакета, пути, служба, ярлыки
for f in ("res/rpm-flutter.spec", "res/rpm-flutter-suse.spec"):
    p = Path(f); s = p.read_text()
    s = s.replace("URL:        https://rustdesk.com", "URL:        https://itwonline.ru")
    s = s.replace("Vendor:     rustdesk <info@rustdesk.com>", "Vendor:     ITW Online <support@itwonline.ru>")
    s = R.sub(NAME, s)
    p.write_text(s)
    must(re.search(r"^Name:\s+itdesk$", s, re.M), f + " Name")

# 4) сборка deb в build.py: только функции generate_control_file и build_flutter_deb
p = Path("build.py"); s = p.read_text()
for fn in ("generate_control_file", "build_flutter_deb"):
    a = s.index("def %s(" % fn)
    # конец функции — первая строка без отступа (следующая функция или константа модуля)
    b = next(m.start() for m in re.finditer(r"\n(?=\S)", s[a + 1:])) + a + 1
    body = s[a:b]
    body = body.replace("Maintainer: rustdesk <info@rustdesk.com>", "Maintainer: ITW Online <support@itwonline.ru>")
    body = body.replace("Homepage: https://rustdesk.com", "Homepage: https://itwonline.ru")
    s = s[:a] + R.sub(NAME, body) + s[b:]
p.write_text(s)
must("Package: itdesk" in s, "build.py Package")
must("tmpdeb/usr/share/itdesk/files/systemd/" in s, "build.py пути")
must("/usr/lib/rustdesk/libdrmtap.so.0" in s, "build.py: лишняя замена")

# 5) сама программа Linux: имя исполняемого файла и иконка окна
p = Path("flutter/linux/CMakeLists.txt"); s = p.read_text()
s = s.replace('set(BINARY_NAME "rustdesk")', 'set(BINARY_NAME "itdesk")'); p.write_text(s)
must('set(BINARY_NAME "itdesk")' in s, "BINARY_NAME")
p = Path("flutter/linux/my_application.cc"); s = p.read_text()
s = s.replace('gtk_icon_theme_load_icon(theme, "rustdesk"', 'gtk_icon_theme_load_icon(theme, "itdesk"')
s = s.replace('set_title(header_bar, "rustdesk")', 'set_title(header_bar, "itdesk")')
s = s.replace('set_title(window, "rustdesk")', 'set_title(window, "itdesk")')
p.write_text(s)
must('"itdesk", icons[i]' in s, "иконка окна")
print("itdesk linux rename OK")
