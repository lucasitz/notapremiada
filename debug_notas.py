from core.models import NotaFiscal
from django.db.models import Sum

notas = NotaFiscal.objects.all()
print(f"{'Data':<12} | {'Chave':<15} | {'Valor (R$)':>15}")
print("-" * 46)
for nota in notas:
    print(f"{str(nota.data_emissao):<12} | {nota.chave_acesso:<15} | {nota.valor:>15.2f}")

total = notas.aggregate(Sum('valor'))['valor__sum']
print("-" * 46)
print(f"{'TOTAL':<29} | {total:>15.2f}")
print(f"Bilhetes esperados: {int(total // 50)}")
