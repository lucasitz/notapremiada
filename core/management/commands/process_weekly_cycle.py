from django.core.management.base import BaseCommand
from django.core.management import call_command

class Command(BaseCommand):
    help = 'Processo Semanal Unificado: Apura sorteio anterior e cria o próximo. Ideal para rodar toda Segunda-feira.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING('=== INICIANDO CICLO SEMANAL ==='))
        
        # 1. Tenta apurar resultados pendentes (ex: do Sábado passado)
        self.stdout.write('>> Passo 1: Verificando apurações pendentes...')
        try:
            call_command('fetch_draw_results')
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Erro na apuração: {e}'))
            
        self.stdout.write('')
        
        # 2. Prepara o próximo sorteio
        self.stdout.write('>> Passo 2: Preparando próximo sorteio...')
        try:
            call_command('setup_weekly_draws')
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Erro na configuração do sorteio: {e}'))
            
        self.stdout.write(self.style.MIGRATE_HEADING('=== CICLO CONCLUÍDO ==='))
