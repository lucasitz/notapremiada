
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'projeto_sorteio.settings')
django.setup()

from core.models import Bilhete, NotaFiscal
from core.signals import gerar_bilhetes

def fix_tickets():
    print("Deletando todos os bilhetes existentes...")
    Bilhete.objects.all().delete()
    
    print("Regerando bilhetes para todas as notas fiscais...")
    notas = NotaFiscal.objects.all().order_by('created_at')
    
    count = 0
    for nota in notas:
        # Chama a função do signal manualmente para garantir a lógica
        # Simulamos 'created=True' para forçar a geração
        gerar_bilhetes(sender=NotaFiscal, instance=nota, created=True)
        count += 1
        
    print(f"Processo concluído. {count} notas reprocessadas.")
    print("Novos bilhetes gerados:")
    # Check first few
    print(list(Bilhete.objects.values_list('numero_da_sorte', flat=True)[:20]))

if __name__ == '__main__':
    fix_tickets()
