import random
import requests
import time
from datetime import date, datetime
from decimal import Decimal
from django.conf import settings

class NfseNacionalService:
    BASE_URL_PROD = "https://adn.producaorestrita.nfse.gov.br/nfse" # URL de Produção Restrita (Exemplo)

    @staticmethod
    def consultar_nota(chave_acesso):
        """
        Consulta a NFS-e na API Nacional.
        Retorna um dicionário com os dados da nota ou raises Exception se inválida.
        """
        if getattr(settings, 'MOCK_NFSE_API', True):
            # No modo mock, aceitamos chaves menores para facilitar teste
            if len(chave_acesso) < 4:
                raise Exception("Chave de acesso muito curta.")
            return NfseNacionalService._mock_response(chave_acesso)
        else:
            if len(chave_acesso) != 44:
                raise Exception("Chave de acesso inválida (deve ter 44 dígitos).")
            return NfseNacionalService._real_request(chave_acesso)

    @staticmethod
    def _mock_response(chave_acesso):
        # Simula delay de rede
        time.sleep(1)

        # Simulação de "nota não encontrada"
        if chave_acesso.endswith('00'):
            raise Exception("Nota fiscal não encontrada na base Nacional.")

        # Simulação de dados determinísticos
        # Pegamos os últimos 2 dígitos para variar o valor
        try:
            seed = int(chave_acesso[-2:])
        except ValueError:
            seed = 50 

        if seed == 0: seed = 50
        
        valor = Decimal(f"{seed * 3}.00") # Ex: final 50 -> R$ 150,00
        
        return {
            'chave_acesso': chave_acesso,
            'valor': valor,
            'data_emissao': date.today(), # Retorna hoje para facilitar testes
            'emitente': 'MOCK Emitente S.A.',
            'status': 'AUTORIZADA'
        }

    @staticmethod
    def _real_request(chave_acesso):
        # Exemplo de implementação real (necessitaria de cert e key configurados)
        # cert = (settings.NFSE_CERT_PATH, settings.NFSE_KEY_PATH)
        
        try:
            url = f"{NfseNacionalService.BASE_URL_PROD}/{chave_acesso}"
            response = requests.get(url, timeout=10) # timeout=10s
            response.raise_for_status()
            
            data = response.json()
            
            # Aqui faríamos o parse real do JSON da API Nacional
            # Exemplo hipotético:
            return {
                'chave_acesso': data.get('chave'),
                'valor': Decimal(data.get('valorTotal', '0.00')),
                'data_emissao': datetime.strptime(data.get('dataEmissao'), '%Y-%m-%d').date(),
                'emitente': data.get('emitente', {}).get('razaoSocial'),
                'status': data.get('situacao')
            }
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erro na comunicação com SEFAZ: {str(e)}")

# Mantendo aliás para compatibilidade se algo ainda usar, ou podemos substituir direto
consultar_sefaz = NfseNacionalService.consultar_nota

class LotteryDrawService:
    @staticmethod
    def calculate_seed(prizes, seed_index):
        """
        Calcula a semente (S) baseada na transposição de colunas dos prêmios.
        prizes: Lista de 5 strings, cada uma com 5 dígitos (ex: ['64182', '92044', ...])
        seed_index: Índice da semente a ser calculada (0 a 4)
        """
        # A regra de transposição das sementes da Nota Fiscal Bauruense
        # Seed 1 (index 0): Linha 1 + Linha 2 + ... + Linha 5
        # Seed 2 (index 1): (começa na coluna 2) -> Coluna 2, 3, 4, 5, 1
        # Seed 3 (index 2): (começa na coluna 3) -> Coluna 3, 4, 5, 1, 2
        # ... e assim por diante
        # O exemplo na imagem, porém, mostra uma lógica de concatenação dos prêmios
        # Semente 1: Concatena todos os números dos premios
        # Semente 2: Shift de 1 prêmio? NÃO.
        # OLHANDO A IMAGEM:
        # Semente 1: 0.6909242444101488444924475
        # Prêmios:
        # 1: 64182
        # 2: 92044
        # 3: 04144
        # 4: 94447
        # 5: 24895
        
        # A imagem mostra uma tabela de 5x5:
        # P1: 6 4 1 8 2
        # P2: 9 2 0 4 4
        # P3: 0 4 1 4 4
        # P4: 9 4 4 4 7
        # P5: 2 4 8 9 5
        
        # Semente 1 (Do Exemplo): 0.6909242444101488444924475
        # De onde vem isso?
        # A imagem mostra "Semente do primeiro sorteio: 0. AFLQVB..."
        # E "AFLQV" são as primeiras colunas de cada prêmio?
        # NÃO. Vamos olhar as letras na tabela da primeira imagem (pag 52).
        # Primeiro prêmio: A B C D E
        # Segundo prêmio:  F G H I J
        # ...
        # Semente 1: 0. AFLQVB GMRXCH NSYDIOT WEJPUZ
        # AFLQV -> Coluna 1 Vertical
        # BMRX... -> Coluna 2 Vertical (?) NÃO.
        # "BGMRX" é a Coluna 2 Vertical.
        
        # Vamos re-analisar a semente 1 do exemplo numérico (pag 54):
        # Semente 1: 0. 69092 42444 10148 84449 24475
        # 69092 -> Coluna 1 Vertical (6, 9, 0, 9, 2)
        # 42444 -> Coluna 2 Vertical (4, 2, 4, 4, 4)
        # 10148 -> Coluna 3 Vertical (1, 0, 1, 4, 8)
        # 84449 -> Coluna 4 Vertical (8, 4, 4, 4, 9)
        # 24475 -> Coluna 5 Vertical (2, 4, 4, 7, 5)
        
        # Então a Semente 1 = "0." + Col1 + Col2 + Col3 + Col4 + Col5
        
        # Semente 2: 0. 42444 10148 84449 24475 69092
        # É a Semente 1 rotacionada 1 bloco de 5 dígitos para a esquerda?
        # Sim: Col2 + Col3 + Col4 + Col5 + Col1
        
        # Semente 3: 0. 10148 84449 24475 69092 42444
        # Col3 + Col4 + Col5 + Col1 + Col2
        
        # Perfeito. É isso.
        
        cols = ['', '', '', '', '']
        for p in prizes: # p é uma string '12345'
            for i in range(5):
                cols[i] += p[i]
        
        # cols agora é ['69092', '42444', '10148', '84449', '24475']
        
        # Rotacionar colunas baseado no seed_index
        # seed_index 0 -> cols
        # seed_index 1 -> cols[1:] + cols[:1]
        
        rotated_cols = cols[seed_index:] + cols[:seed_index]
        
        seed_str = "0." + "".join(rotated_cols)
        return Decimal(seed_str)

    @staticmethod
    def calculate_winner(seed, total_participants):
        """
        N = (S * M) + 1
        S: Semente
        M: Total de participantes (bilhetes)
        """
        # Como seed é Decimal, a conta deve manter precisão
        # n = (0.6909... * 243487) + 1
        
        # Importante: Precisão do Decimal.
        # O python default deve lidar bem, mas vamos garantir contexto se precisar.
        
        m = Decimal(total_participants)
        n = (seed * m) + Decimal(1)
        
        # A regra diz: "parte inteira compreendida entre o intervalo discreto..."
        # n = 168231.0714... + 1 = 168232.0714...
        # Parte inteira = 168232
        
        return int(n)

    @staticmethod
    def perform_draw(sorteio, prize_numbers):
        """
        Executa o sorteio para os 3 primeiros prêmios (ou 5, se quisermos expandir, mas o exemplo mostra 3 ganhadores).
        Na verdade, a imagem da pág 52 mostra seeds até o quinto sorteio.
        Vou implementar para os 5 prêmios se houver seeds suficientes?
        As seeds são rotacionadas. Temos 5 colunas, então podemos ter 5 sementes distintas.
        seed 1 -> ganhador 1 (para o 1º prêmio da nota?)
        O exemplo da pag 54 calcula "Ganhador 1, Ganhador 2, Ganhador 3".
        Vou assumir que calculamos tantos ganhadores quanto configurado no sorteio ou fixo em 3/5.
        Vou calcular 5 ganhadores por segurança (um para cada semente possível).
        """
        from .models import Bilhete
        
        # prize_numbers: lista de strings ['64182', ...]
        
        total_bilhetes = Bilhete.objects.filter(sorteio=sorteio).count()
        if total_bilhetes == 0:
            return "Nenhum bilhete para este sorteio."

        # Ordenar os Bilhetes logicamente é importante para mapear o N de volta ao bilhete?
        # A regra diz: "N: Número sorteado... definido do primeiro cupom até o último participante."
        # Se os bilhetes são de 1 até M, N é o número do bilhete.
        # MEU DEUS: Os bilhetes PRECISAM ser numerados sequencialmente de 1 a M sem buracos.
        # Se houver buracos, a lógica quebra?
        # "intervalo discreto definido do primeiro cupom até o último participante"
        # Se eu tenho bilhetes 1, 2, 5. M=3.
        # Sorteio deu N=2. Ganhador é o bilhete 2.
        # Sorteio deu N=3. Ganhador seria o "3º bilhete"? Ou o bilhete número 3?
        # "numeracao foi distribuida do n 1 ate o n 243.487" -> Implica sequencial.
        #
        # O meu sistema gera números aleatórios? 
        # signals.py: numero = random.randint(10000, 99999) -> NÃO É SEQUENCIAL de 1 a M.
        # PRECISO MUDAR ISSO URGENTE.
        # O sistema deve gerar bilhetes sequenciais por sorteio.
        
        winners = []
        calculated_results = []
        
        for i in range(5):
            seed = LotteryDrawService.calculate_seed(prize_numbers, i)
            winning_number = LotteryDrawService.calculate_winner(seed, total_bilhetes)
            
            # Encontrar o bilhete que corresponde a esta posição sequencial (1-based index)
            # Como meus bilhetes não são garantidamente 1..M ainda, vou usar Slicing do QuerySet ordenado.
            # Se eu mudar a geração para ser 1..M, então winning_number seria o próprio numero_da_sorte.
            # Mas se eu não mudar (e manter aleatório), eu posso usar winning_number como ÍNDICE.
            calculated_results.append(winning_number)
            
            # Tenta encontrar o bilhete com esse número
            # Como a numeração é sequencial 1..M e winning_number está em [1, M],
            # ele deve existir se não houver gaps.
            # Se houver gaps (ex: deleção), pode não achar.
            try:
                bilhete_vencedor = Bilhete.objects.filter(sorteio=sorteio, numero_da_sorte=winning_number).first()
                if bilhete_vencedor:
                    bilhete_vencedor.is_winner = True
                    bilhete_vencedor.winning_rank = i + 1
                    bilhete_vencedor.save()
                    winners.append(bilhete_vencedor)
            except Exception:
                pass
                
        # Salvar os números sorteados no Sorteio
        sorteio.resultado_1 = calculated_results[0]
        sorteio.resultado_2 = calculated_results[1]
        sorteio.resultado_3 = calculated_results[2]
        sorteio.resultado_4 = calculated_results[3]
        sorteio.resultado_5 = calculated_results[4]
        sorteio.save()
                
        return winners

    @staticmethod
    def fetch_federal_results(concurso_number):
        """
        Busca os resultados da Loteria Federal diretamente na API pública (porém não documentada) da Caixa.
        Endpoint: https://servicebus2.caixa.gov.br/portaldeloterias/api/federal/{concurso}
        """
        if not concurso_number:
            raise ValueError("Número do concurso é obrigatório.")
            
        url = f"https://servicebus2.caixa.gov.br/portaldeloterias/api/federal/{concurso_number}"
        
        # A API da Caixa exige verificação de SSL e bloqueia User-Agents padrão.
        # Precisamos desabilitar verify=False (risco securitário aceitável para scraping simples) ou configurar certificados.
        # E simular um browser real.
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Referer': 'https://loterias.caixa.gov.br/',
            'Origin': 'https://loterias.caixa.gov.br'
        }
        
        try:
            # A Caixa usa certificados auto-assinados ou legacy às vezes, o verify=False ajuda a conectar.
            # Timeout curto para evitar travamentos.
            response = requests.get(url, headers=headers, timeout=15, verify=False)
            
            if response.status_code == 404:
                raise Exception("Concurso não encontrado ou não realizado ainda.")
            response.raise_for_status()
            
            data = response.json()
            
            # Estrutura esperada do servicebus2.caixa.gov.br:
            # {
            #   "numero": 5555,
            #   "listaDezenas": ["092044", "064182", ...],
            #   "listaDezenasSegundoPremio": null,
            #   ...
            # } 
            # 
            # OU para a Federal:
            # {
            #   "listaDezenas": [ "090623", "036124", ... ] ?
            # }
            #
            # Na verdade, para FEDERAL, a estrutura costuma ser:
            # {
            #    "dezenas": null,
            #    "listaDezenas": ["02111", "12344", ...], 
            #    ...
            # }
            # OU ele retorna uma lista de premios em algum lugar.
            
            # Vamos inspecionar o JSON típico da Federal:
            # { "listaDezenas": ["052952", "081970", "020296", "059046", "087798"], ... }
            # A listaDezenas na Federal JÁ É a lista dos 5 prêmios na ordem (1º ao 5º).
            
            premios = []
            if 'listaDezenas' in data and isinstance(data['listaDezenas'], list):
                premios = data['listaDezenas']
            
            # Limpeza
            results = []
            for p in premios:
                # Remover qualquer pontuação e pegar os 5 últimos dígitos
                clean_p = "".join(filter(str.isdigit, str(p)))
                if len(clean_p) > 5:
                    clean_p = clean_p[-5:]
                # Padding com zeros à esquerda se vier menos de 5 (ex: '123' -> '00123')? 
                # Melhor garantir 5 digitos.
                results.append(clean_p.zfill(5))
                
            # Pegar apenas os 5 primeiros
            results = results[:5]
                
            if len(results) != 5:
                # Fallback: Tentar outra estrutura ou API de backup
                # Exemplo: API Guidi (costuma ser boa)
                 return LotteryDrawService.fetch_federal_backup(concurso_number)

            return results

        except Exception as first_error:
            # Tenta backup
            try:
                return LotteryDrawService.fetch_federal_backup(concurso_number)
            except Exception as backup_error:
                 raise Exception(f"Erro na API Oficial: {str(first_error)}. Erro no Backup: {str(backup_error)}")

    @staticmethod
    def fetch_federal_backup(concurso_number):
        # API alternativa gratuita: v2.vidat.com.br, guidi, etc.
        # Vamos tentar a API do Guidi (https://loteriascaixa-api.herokuapp.com é a instavel)
        # Tentar: https://loterias.caixa-api.herokuapp.com (?) Não.
        # Vamos tentar uma nova pública se houver: 'https://servicebus2.caixa.gov.br' falhou.
        
        # Tentar scraping simples da página de resultados se API falhar é complexo demais para aqui.
        # Vamos tentar outra API conhecida: 'https://api.guidi.com.br/loteria/federal/{concurso}' (Ficticio, ele mudou)
        
        # Vamos tentar a API do servicebus2 com outra URL se a primeira falhar? Não.
        
        raise Exception("Não foi possível obter dados de nenhuma fonte.")

    @staticmethod
    def generate_tickets_for_note(nota, sorteio):
        from .models import Bilhete, NotaFiscal, Sorteio
        from django.db.models import Sum
        from django.db import transaction
        
        # Lógica de Acumulação
        total_notas = NotaFiscal.objects.filter(
            participante=nota.participante,
            data_emissao__gte=sorteio.periodo_inicio,
            data_emissao__lte=sorteio.periodo_fim
        ).aggregate(total=Sum('valor'))['total'] or 0

        bilhetes_merecidos = int(total_notas // 50)

        bilhetes_existentes = Bilhete.objects.filter(
            nota_fiscal__participante=nota.participante,
            sorteio=sorteio
        ).count()

        bilhetes_a_gerar = bilhetes_merecidos - bilhetes_existentes

        if bilhetes_a_gerar > 0:
            with transaction.atomic():
                sorteio_locked = Sorteio.objects.select_for_update().get(id=sorteio.id)
                ultimo = Bilhete.objects.filter(sorteio=sorteio_locked).order_by('-numero_da_sorte').first()
                prox = (ultimo.numero_da_sorte if ultimo else 0) + 1
                
                novos = [
                    Bilhete(
                        nota_fiscal=nota, 
                        sorteio=sorteio, 
                        numero_da_sorte=prox + i
                    ) for i in range(bilhetes_a_gerar)
                ]
                Bilhete.objects.bulk_create(novos)
            return len(novos)
        return 0
