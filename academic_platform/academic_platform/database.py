import pyodbc

conn = pyodbc.connect(
    'DRIVER={ODBC Driver 17 for SQL Server};'
    'SERVER=DESKTOP-06B82TI;'
    'DATABASE=AcademicPlatform;'
    'UID=sa;'
    'PWD=123;',
    autocommit=True
)
cursor = conn.cursor()
