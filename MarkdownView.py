#!/usr/bin/env python3
"""Простой просмотрщик Markdown-файлов на PyQt5.

Использование:
    python md_viewer.py [файл.md]

Если файл не указан, открывается диалог выбора файла.
"""
import codecs
import sys
from pathlib import Path

from PyQt5.QtCore import QUrl
from PyQt5.QtGui import QDesktopServices, QKeySequence
from PyQt5.QtWidgets import (
    QAction, QApplication, QFileDialog, QMainWindow, QMessageBox, QTextBrowser,
)


def read_text_with_bom(path):
    """Читает файл, учитывая BOM (UTF-8, UTF-16, UTF-32).

    Если BOM нет, файл читается как UTF-8.
    """
    data = Path(path).read_bytes()

    # UTF-32 проверяем раньше UTF-16: BOM UTF-32 LE начинается так же, как UTF-16 LE
    if data.startswith((codecs.BOM_UTF32_LE, codecs.BOM_UTF32_BE)):
        return data.decode("utf-32")  # декодер сам снимает BOM
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return data.decode("utf-16")
    # utf-8-sig удаляет BOM, если он есть, и работает и без него
    return data.decode("utf-8-sig")


class MarkdownViewer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.resize(900, 700)
        self.setWindowTitle("Markdown Viewer")

        self.browser = QTextBrowser()
        self.browser.setOpenLinks(False)  # ссылки обрабатываем сами
        self.browser.anchorClicked.connect(self.on_link_clicked)
        self.setCentralWidget(self.browser)

        open_action = QAction("Открыть...", self)
        open_action.setShortcut(QKeySequence.Open)
        open_action.triggered.connect(self.open_dialog)

        quit_action = QAction("Выход", self)
        quit_action.setShortcut(QKeySequence.Quit)
        quit_action.triggered.connect(self.close)

        menu = self.menuBar().addMenu("Файл")
        menu.addAction(open_action)
        menu.addSeparator()
        menu.addAction(quit_action)

    def open_dialog(self):
        """Диалог загрузки файла. Возвращает True, если файл загружен."""
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Открыть Markdown-файл",
            "",
            "Markdown (*.md *.markdown *.mdown);;Текстовые файлы (*.txt);;Все файлы (*)",
        )
        if path:
            return self.load_file(path)
        return False

    def load_file(self, path):
        try:
            text = read_text_with_bom(path)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{e}")
            return False

        # чтобы относительные пути к картинкам работали
        self.browser.setSearchPaths([str(Path(path).resolve().parent)])
        self.browser.setMarkdown(text)  # требуется Qt >= 5.14
        self.setWindowTitle(f"{Path(path).name} — Markdown Viewer")
        return True

    def on_link_clicked(self, url: QUrl):
        if url.isLocalFile() or not url.scheme():
            return
        QDesktopServices.openUrl(url)


def main():
    app = QApplication(sys.argv)
    viewer = MarkdownViewer()

    if len(sys.argv) > 1:
        if not viewer.load_file(sys.argv[1]):
            sys.exit(1)
    else:
        if not viewer.open_dialog():
            sys.exit(0)  # пользователь отменил выбор

    viewer.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()