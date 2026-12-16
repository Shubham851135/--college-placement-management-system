from decouple import config

if config('DB_DRIVER', default='pymysql') == 'pymysql':
    import pymysql

    pymysql.version_info = (2, 2, 1, 'final', 0)  # Django 5.2 checks for mysqlclient >= 2.2.1
    pymysql.install_as_MySQLdb()