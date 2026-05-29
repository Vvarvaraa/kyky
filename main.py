# Блок 1 Импорты
import sys
import pymysql
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import Qt

# Импорты файлов ui
from autoriz import Ui_Form
from main_okno import Ui_MainWindow
from edit_window import Ui_Dialog

# Блок 2. Подключение к БД
def get_db():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='22042016v.T)',
        database='car',
        cursorclass=pymysql.cursors.DictCursor)

# Блок 4. Окно авторизации
class AuthWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_Form()
        self.ui.setupUi(self)
        self.setWindowTitle("Магазин")

        self.ui.label_logo.setStyleSheet("border-image: url(images/Icon.png);")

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

class ProductEditWindow(QDialog):
    def __init__(self, parent_window, product_data=None):
        super().__init__(parent_window)
        self.ui = Ui_Dialog()
        self.ui.setupUi(self)

# Блок 3. Главное окно магазина
class ProductWindow(QMainWindow):
    def __init__(self, name, id_roles, auth_window):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.setWindowTitle("Магазин")

        self.id_roles = id_roles
        self.auth_window = auth_window

        roles = {1: "Администратор", 2: "Менеджер", 3: "Клиент", 0: "Гость"}
        self.ui.lbluser.setText(f"Пользователь: {name} | Роль: {roles.get(id_roles, 'Гость')}")

        # Управление видимостью кнопок и доступностью поиска (Админ=1, Менеджер=2, Клиент=3)
        is_admin = (id_roles == 1)
        has_search = (id_roles in [1, 2, 3])

        self.ui.btn_del.setVisible(is_admin)
        self.ui.btn_add.setVisible(is_admin)
        self.ui.lineEdit.setEnabled(has_search)

        # Привязка событий
        self.ui.btn_logout.clicked.connect(self.logout)
        self.ui.btn_del.clicked.connect(self.delete_product)
        self.ui.lineEdit.textChanged.connect(self.load_products)
        self.ui.tableproduct.doubleClicked.connect(self.open_edit_window)

        # Настройка выпадающего списка
        self.ui.combocort.clear()
        self.ui.combocort.addItems(["Без сортировки", "Цена по возрастанию", "Цена по убыванию"])
        self.ui.combocort.currentIndexChanged.connect(self.load_products)

        # Настройка таблицы
        tbl = self.ui.tableproduct
        tbl.setColumnCount(3)
        tbl.setColumnWidth(0, 110)
        tbl.setColumnWidth(2, 70)
        tbl.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        tbl.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)

        self.load_products()

    def open_edit_window(self):
        if self.id_roles == 1 and self.ui.tableproduct.currentRow() != -1:
            product_data = self.current_products[self.ui.tableproduct.currentRow()]
            self.edit_dialog = ProductEditWindow(self, product_data)
            self.edit_dialog.exec()

    def logout(self):
        self.auth_window.show()
        self.close()

    def load_products(self):
        try:
            search_text = self.ui.lineEdit.text().strip()

            # Сокращенное формирование SQL-запроса
            if search_text and self.id_roles in [1, 2, 3]:
                sql, params = "SELECT * FROM products WHERE name LIKE %s", (f"%{search_text}%",)
            else:
                sql, params = "SELECT * FROM products", ()

            # Добавление сортировки
            sort_map = {"Цена по возрастанию": " ORDER BY price ASC", "Цена по убыванию": " ORDER BY price DESC"}
            sql += sort_map.get(self.ui.combocort.currentText(), "")

            db = get_db()
            with db.cursor() as cursor:
                cursor.execute(sql, params)
                self.current_products = cursor.fetchall()
            db.close()

            tbl = self.ui.tableproduct
            tbl.setRowCount(len(self.current_products))

            for row, prod in enumerate(self.current_products):
                # 1. Фото товара
                lbl_image = QLabel()
                pixmap = QPixmap(f"images/{prod['image_path']}")
                if pixmap.isNull():
                    pixmap = QPixmap("images/picture.png")
                lbl_image.setPixmap(pixmap.scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio,
                                                  Qt.TransformationMode.SmoothTransformation))
                lbl_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
                tbl.setCellWidget(row, 0, lbl_image)

                # 2. Описание и 3. Скидка
                final_price = float(prod['price']) * (1 - prod['discount'] / 100)
                text_content = (f"Наименование: {prod['name']}\nОписание: {prod['description']}\n"
                                f"Производитель: {prod['manufacturer']}\nЦена: {final_price:.2f} руб.\n"
                                f"Остаток на складе: {prod['quantity']} {prod['unit']}")

                text_item = QTableWidgetItem(text_content)
                discount_item = QTableWidgetItem(f"{prod['discount']}%")

                # Применение флагов и выравнивания
                for item in (text_item, discount_item):
                    item.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)
                    if prod['discount'] > 15:
                        item.setBackground(QColor(200, 245, 200))

                discount_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                tbl.setItem(row, 1, text_item)
                tbl.setItem(row, 2, discount_item)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить товары из базы: {e}")

    def delete_product(self):
        current_row = self.ui.tableproduct.currentRow()
        if current_row == -1:
            return QMessageBox.warning(self, "Внимание", "Пожалуйста, выберите товар в таблице для удаления!")

        answer = QMessageBox.question(self, "Подтверждение", "Вы действительно хотите безвозвратно удалить этот товар?",
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if answer == QMessageBox.StandardButton.Yes:
            try:
                db = get_db()
                with db.cursor() as cursor:
                    cursor.execute("DELETE FROM products WHERE id_products = %s",
                                   (self.current_products[current_row]['id_products'],))
                db.commit()
                db.close()
                QMessageBox.information(self, "Успех", "Товар успешно удален из базы данных!")
                self.load_products()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось удалить товар. Ошибка: {e}")


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = AuthWindow()
    window.show()
    sys.exit(app.exec())