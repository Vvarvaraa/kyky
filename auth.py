from PyQt6.QtWidgets import *
import pymysql
# Импорты файлов ui
from autoriz import Ui_Form
from catalog import ProductWindow
from database import get_db


class AuthWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_Form()
        self.ui.setupUi(self)
        self.setWindowTitle("Магазин")

        self.ui.voiti.clicked.connect(self.login_user)
        self.ui.user.clicked.connect(lambda: self.open_main("Неавторизован", 0))

    def open_main(self, name, role_id):
        self.main_window = ProductWindow(name, role_id, self)
        self.main_window.show()
        self.hide()

    def login_user(self):
        login = self.ui.login.text().strip()
        password = self.ui.password.text().strip()

        if not login or not password:
            return QMessageBox.warning(self, "Ошибка", "Заполните все поля!")

        try:
            db = get_db()
            with db.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE login=%s AND password=%s", (login, password))
                user = cursor.fetchone()
            db.close()

            if user:
                self.open_main(user['fio'], user['id_roles'])
            else:
                QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль!")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", f"Нет связи с базой данных:\n{e}")
