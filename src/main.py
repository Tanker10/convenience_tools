import sys

from PySide6.QtWidgets import QApplication

from app_window import ASRApp


def main():
    app = QApplication(sys.argv)
    window = ASRApp()
    window.show()
    window.raise_()
    window.activateWindow()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
