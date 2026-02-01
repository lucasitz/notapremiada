from core.models import NotaFiscal, Bilhete

print("Limpando dados...")
deleted_bilhetes = Bilhete.objects.all().delete()
print(f"Bilhetes removidos: {deleted_bilhetes[0]}")

deleted_notas = NotaFiscal.objects.all().delete()
print(f"Notas removidas: {deleted_notas[0]}")

print("Banco de dados limpo! (Usuários e Sorteios mantidos).")
