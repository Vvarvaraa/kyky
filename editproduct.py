import pymysql
from PyQt6.QtWidgets import *

from edit_window import Ui_Dialog

class ProductEditWindow(QDialog):
    def __init__(self, parent_window, product_data=None):
        super().__init__(parent_window)
        self.ui = Ui_Dialog()
        self.ui.setupUi(self)

