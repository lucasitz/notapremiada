from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import Sorteio
from core.services import LotteryDrawService

class Command(BaseCommand):
    help = 'Busca resultados da Loteria Federal para sorteios pendentes de apuração.'

    def handle(self, *args, **options):
        # Busca sorteios não realizados cuja data de sorteio já passou ou é hoje
        hoje = timezone.now().date()
        
        # Filtra sorteios que deveriam ter ocorrido até hoje (inclusive) e não foram realizados
        sorteios_pendentes = Sorteio.objects.filter(
            realizado=False,
            data_sorteio__lte=hoje
        )
        
        if not sorteios_pendentes.exists():
            self.stdout.write('Nenhum sorteio pendente de apuração.')
            return

        for sorteio in sorteios_pendentes:
            self.stdout.write(f'Processando sorteio: {sorteio} ({sorteio.data_sorteio})')
            
            # Aqui precisamos saber QUAL concurso da Federal corresponde a este sábado.
            # Se o sorteio foi criado manualmente ou via setup, esperamos que numero_concurso esteja preenchido?
            # Se não estiver, como descobrir?
            # Geralmente as APIs retornam o "último concurso" ou busca por data.
            # Vamos assumir que buscamos por DATA ou o Último Disponível próximo à data.
            
            # TODO: Implementar busca por data na API ou exigir numero_concurso.
            # Por enquanto, se não tiver numero_concurso, tentamos deduzir ou falhamos.
            
            concurso = sorteio.numero_concurso
            if not concurso:
                self.stdout.write(self.style.WARNING(f'Sorteio {sorteio} sem número de concurso definido. Tentando buscar último da data...'))
                # Lógica complexa: API da Caixa por data? Difícil.
                # Melhora: O ADMIN deve setar o concurso ou usamos uma API que liste todos.
                # Para simplificar agora: Vamos tentar buscar o concurso 6036 (Exemplo fixo) se for hoje?
                # Não, vamos pular e avisar.
                self.stdout.write(self.style.ERROR('Pulei. Defina o número do concurso no Admin.'))
                continue
                
            try:
                # 1. Busca Resultados na API
                # results é uma lista de 5 strings: ['12345', '67890', ...]
                results = LotteryDrawService.fetch_federal_results(concurso)
                
                # 2. Salva os prêmios no Sorteio
                sorteio.premio_1 = results[0]
                sorteio.premio_2 = results[1]
                sorteio.premio_3 = results[2]
                sorteio.premio_4 = results[3]
                sorteio.premio_5 = results[4]
                sorteio.data_apuracao = timezone.now()
                
                # 3. Executa o Sorteio (Cálculo dos Ganhadores)
                winners = LotteryDrawService.perform_draw(sorteio, results)
                
                sorteio.realizado = True
                sorteio.save()
                
                self.stdout.write(self.style.SUCCESS(f'Sorteio {sorteio} realizado com sucesso!'))
                self.stdout.write(f'Ganhadores: {len(winners)}')
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Erro ao processar sorteio {sorteio}: {str(e)}'))
