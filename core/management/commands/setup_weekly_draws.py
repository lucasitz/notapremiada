from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import Sorteio
from datetime import timedelta

class Command(BaseCommand):
    help = 'Gera sorteios semanais para os próximos sábados.'

    def handle(self, *args, **options):
        hoje = timezone.now().date()
        
        # Encontrar o próximo sábado (weekday 5)
        # Se hoje for sábado, pega o próximo (ou hoje? Vamos pegar o próximo para garantir tempo exequível)
        # Regra proposta: Sorteio no Sábado.
        
        dias_ate_sabado = (5 - hoje.weekday() + 7) % 7
        if dias_ate_sabado == 0:
            dias_ate_sabado = 7 # Se hoje é sábado, cria o do próximo
            
        proximo_sabado = hoje + timedelta(days=dias_ate_sabado)
        
        # Define o período de validade das notas (Semana Anterior: Segunda a Domingo)
        # O Sorteio é no Sábado (dia X).
        # A regra diz: Notas da semana anterior.
        # Segunda da semana anterior ao sorteio.
        
        # Sábado do Sorteio (X)
        # Domingo anterior (X - 6) -> Fim do período
        # Segunda anterior a essa (X - 12) -> Início do período
        
        fim_periodo = proximo_sabado - timedelta(days=6) # Domingo anterior ao sorteio
        inicio_periodo = fim_periodo - timedelta(days=6) # Segunda-feira anterior (7 dias de intervalo inc)
        
        titulo = f"Sorteio Semanal - {proximo_sabado.strftime('%d/%m/%Y')}"
        
        sorteio, created = Sorteio.objects.get_or_create(
            data_sorteio=proximo_sabado,
            defaults={
                'titulo': titulo,
                'ativo': True,
                'periodo_inicio': inicio_periodo,
                'periodo_fim': fim_periodo
            }
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'Sorteio criado: {titulo}'))
            self.stdout.write(f'- Data Sorteio: {proximo_sabado}')
            self.stdout.write(f'- Notas válidas de: {inicio_periodo} até {fim_periodo}')
            
            # Backfill tickets for existing notes in this period
            from core.models import NotaFiscal
            from core.services import LotteryDrawService
            
            notas = NotaFiscal.objects.filter(
                data_emissao__gte=inicio_periodo,
                data_emissao__lte=fim_periodo
            )
            
            count_total = 0
            for nota in notas:
                created_count = LotteryDrawService.generate_tickets_for_note(nota, sorteio)
                count_total += created_count
                
            if count_total > 0:
                self.stdout.write(self.style.SUCCESS(f'Backfill: Gerados {count_total} bilhetes para notas pré-existentes.'))
            else:
                self.stdout.write('Nenhuma nota pendente de bilhetes encontrada.')
                
        else:
            self.stdout.write(self.style.WARNING(f'Sorteio já existia: {titulo}'))
