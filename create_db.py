import MySQLdb

conn = MySQLdb.connect(host='127.0.0.1', user='root', passwd='')
cursor = conn.cursor()
cursor.execute('CREATE DATABASE IF NOT EXISTS kanban_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
print('Base de données kanban_db créée avec succès!')
conn.close()
