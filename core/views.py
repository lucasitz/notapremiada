from datetime import date
from datetime import date
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.db import transaction
from django.utils import timezone
from .models import NotaFiscal, Sorteio, Bilhete

@login_required
def index(request):
    return render(request, 'core/index.html')

@login_required
@require_http_methods(["GET"])
def consultar_dados_nota(request):
    chave = request.GET.get('chave_acesso', '').strip()
    if not chave or len(chave) < 4:
        return render(request, 'core/partials/form_dados_nota.html', {})
        
    from .services import consultar_sefaz
    try:
        dados = consultar_sefaz(chave)
        return render(request, 'core/partials/form_dados_nota.html', {'dados': dados})
    except Exception as e:
        # Se der erro, retorna os campos vazios mas pode mostrar msg de erro se quisesse
        # Por enquanto vamos deixar o usuário preencher manual se falhar
        return render(request, 'core/partials/form_dados_nota.html', {'error': str(e)})

@login_required
@require_http_methods(["POST"])
def cadastro_nota(request):
    chave = request.POST.get('chave_acesso')
    valor = request.POST.get('valor')
    data_emissao = request.POST.get('data_emissao')

    try:
        # Validação básica
        if not all([chave, valor, data_emissao]):
            return render(request, 'core/partials/bilhete_erro.html', {'erro': 'Todos os campos são obrigatórios'})

        # Verifica duplicidade
        if NotaFiscal.objects.filter(chave_acesso=chave).exists():
            return render(request, 'core/partials/bilhete_erro.html', {'erro': 'Nota fiscal já cadastrada'})

        with transaction.atomic():
            nota = NotaFiscal.objects.create(
                participante=request.user,
                chave_acesso=chave,
                valor=valor,
                data_emissao=data_emissao
            )
            
            bilhetes = Bilhete.objects.filter(nota_fiscal=nota)
        
        return render(request, 'core/partials/bilhete_sucesso.html', {
            'bilhetes': bilhetes, 
            'valor_nota': valor
        })

    except Exception as e:
        return render(request, 'core/partials/bilhete_erro.html', {'erro': str(e)})

@login_required
def meus_bilhetes(request):
    filtro = request.GET.get('filtro', 'abertos')
    hoje = timezone.now().date()
    
    bilhetes = Bilhete.objects.filter(nota_fiscal__participante=request.user)

    if filtro == 'abertos':
        bilhetes = bilhetes.filter(sorteio__data_sorteio__gte=hoje)
    else: # passados
        bilhetes = bilhetes.filter(sorteio__data_sorteio__lt=hoje)
    
    bilhetes = bilhetes.order_by('-sorteio__data_sorteio', 'numero_da_sorte')

    return render(request, 'core/partials/lista_bilhetes.html', {'bilhetes': bilhetes})
@login_required
@require_http_methods(["POST"])
def processar_upload_pdf(request):
    if 'arquivo_pdf' not in request.FILES:
         return render(request, 'core/partials/bilhete_erro.html', {'erro': 'Nenhum arquivo enviado.'})
    
    pdf_file = request.FILES['arquivo_pdf']
    
    from .utils_pdf import extrair_dados_pdf
    from .services import consultar_sefaz
    
    dados_pdf = extrair_dados_pdf(pdf_file)
    
    if 'erro' in dados_pdf:
         return render(request, 'core/partials/bilhete_erro.html', {'erro': dados_pdf['erro']})
    
    chave = dados_pdf.get('chave')
    if not chave:
         return render(request, 'core/partials/bilhete_erro.html', {'erro': 'Chave de acesso não encontrada no PDF.'})

    try:
        # Busca os dados completos na API usando a chave
        dados_api = consultar_sefaz(chave)
        
        context = {
            'dados': dados_api, # Deve conter chave_acesso, valor, data_emissao, emitente
        }
        return render(request, 'core/partials/form_dados_extraidos.html', context)
        
    except Exception as e:
        return render(request, 'core/partials/bilhete_erro.html', {'erro': f'Erro ao consultar Receita: {str(e)}'})

@login_required
def minhas_notas(request):
    notas = NotaFiscal.objects.filter(participante=request.user).order_by('-created_at')
    return render(request, 'core/partials/lista_notas.html', {'notas': notas})

@login_required
def detalhe_nota(request, pk):
    nota = get_object_or_404(NotaFiscal, pk=pk, participante=request.user)
    return render(request, 'core/partials/nota_detail_modal.html', {'nota': nota})

def metodologia(request):
    return render(request, 'core/metodologia.html')

def sorteios_list(request):
    sorteios = Sorteio.objects.filter(ativo=True).order_by('-data_sorteio')
    
    from .services import LotteryDrawService
    
    # Structuring data for template
    for sorteio in sorteios:
        sorteio.results_display = []
        if sorteio.realizado:
            # Pegar ganhadores efetivos (bilhetes que existem e estão marcados)
            winners = {w.winning_rank: w for w in sorteio.bilhetes.filter(is_winner=True).select_related('nota_fiscal__participante')}
            
            prizes = [
                sorteio.premio_1, sorteio.premio_2, sorteio.premio_3, 
                sorteio.premio_4, sorteio.premio_5
            ]
            total_bilhetes = sorteio.bilhetes.count()
            
            # Montar lista 1..5 com o número sorteado (se salvo) e o ganhador (se houve)
            for i in range(1, 6):
                # 1. Tenta pegar do banco
                numero_sorteado = getattr(sorteio, f'resultado_{i}', None)
                seed_value = None
                
                # Se tiver prêmios, calcula a seed para mostrar (mesmo que já tenha resultado salvo)
                if all(prizes):
                    try:
                         seed_value = LotteryDrawService.calculate_seed(prizes, i - 1)
                    except:
                        seed_value = None

                # 2. Se não tiver no banco, e tiver prêmios, calcula agora
                if numero_sorteado is None and all(prizes) and total_bilhetes > 0:
                    try:
                        # Indice 0..4
                        # seed_value já calculado acima
                        numero_sorteado = LotteryDrawService.calculate_winner(seed_value, total_bilhetes)
                    except Exception:
                        pass
                
                # 3. Fallback para ganhador antigo (legado)
                winner_obj = winners.get(i)
                
                # 4. Se temos um número calculado, mas não temos o ganhador marcado no banco,
                # tentamos buscar o bilhete correspondente AGORA.
                if numero_sorteado is not None and winner_obj is None:
                    # Tenta achar o bilhete com esse número
                    bilhete_candidato = sorteio.bilhetes.filter(numero_da_sorte=numero_sorteado).select_related('nota_fiscal__participante').first()
                    if bilhete_candidato:
                        winner_obj = bilhete_candidato

                # Legacy fallback inverso (se não tem numero mas tem winner)
                if numero_sorteado is None and winner_obj:
                    numero_sorteado = winner_obj.numero_da_sorte
                    
                if numero_sorteado is not None:
                     sorteio.results_display.append({
                         'rank': i,
                         'number': numero_sorteado,
                         'winner': winner_obj,
                         'seed': seed_value
                     })
            
    return render(request, 'core/sorteios_list.html', {'sorteios': sorteios})

def register(request):
    from .forms import ContribuinteCreationForm
    from django.contrib.auth import login
    
    if request.method == 'POST':
        form = ContribuinteCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('index')
    else:
        form = ContribuinteCreationForm()
    return render(request, 'registration/register.html', {'form': form})
