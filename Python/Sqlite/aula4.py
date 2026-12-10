import sqlite3

nome = input("Digite o Nome: ")
idade = int(input("Digite a Idade: "))
email = input("Digite o email: ")

banco = sqlite3.connect("primeiro_banco.db")

cursor = banco.cursor()


cursor.execute("INSERT INTO pessoas VALUES ('"+nome+"', '"+str(idade)+"', '"+email+"')")

banco.commit()