import pymysql
# Блок 2. Подключение к БД
def get_db():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='22042016v.T)',
        database='car',
        cursorclass=pymysql.cursors.DictCursor)
