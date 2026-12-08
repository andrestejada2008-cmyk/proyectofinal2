# Conector de MySQL/MariaDB.
# Si tiene instalado "mysqlclient" (pip install mysqlclient) no se necesita nada más.
# Si no, se usa "pymysql" (pip install pymysql) como reemplazo.
try:
    import MySQLdb  # noqa: F401  (mysqlclient)
except ImportError:
    try:
        import pymysql
        pymysql.install_as_MySQLdb()
    except ImportError:
        pass
