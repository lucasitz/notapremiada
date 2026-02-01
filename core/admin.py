from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Contribuinte, Sorteio, NotaFiscal, Bilhete

@admin.register(Contribuinte)
class ContribuinteAdmin(UserAdmin):
    list_display = ('username', 'email', 'cpf_cnpj', 'first_name', 'last_name')
    search_fields = ('username', 'email', 'cpf_cnpj', 'first_name', 'last_name')
    fieldsets = UserAdmin.fieldsets + (
        ('Informações Adicionais', {'fields': ('cpf_cnpj', 'telefone', 'endereco', 'numero', 'bairro', 'cidade', 'estado')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informações Adicionais', {'fields': ('cpf_cnpj', 'telefone', 'endereco', 'numero', 'bairro', 'cidade', 'estado')}),
    )

@admin.register(Sorteio)
class SorteioAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'data_sorteio', 'numero_concurso', 'ativo', 'realizado', 'ganhadores_display')
    list_filter = ('ativo', 'realizado', 'data_sorteio')
    actions = ['realizar_apuracao', 'buscar_resultado_federal']
    
    def ganhadores_display(self, obj):
        winners = obj.bilhetes.filter(is_winner=True).order_by('winning_rank')
        if not winners:
            return "Nenhum ganhador"
        from django.utils.html import format_html
        return format_html("<br>".join([f"{w.winning_rank}º: {w.numero_da_sorte}" for w in winners]))
    ganhadores_display.short_description = "Ganhadores"

    def realizar_apuracao(self, request, queryset):
        from .services import LotteryDrawService
        count = 0
        for sorteio in queryset:
            if not sorteio.numero_concurso:
                self.message_user(request, f"Sorteio {sorteio} ignorado: Sem número de concurso.", level='warning')
                continue
                
            prizes = [
                sorteio.premio_1, sorteio.premio_2, sorteio.premio_3, 
                sorteio.premio_4, sorteio.premio_5
            ]
            
            if not all(prizes):
                self.message_user(request, f"Sorteio {sorteio} ignorado: Prêmios não preenchidos.", level='warning')
                continue
                
            winners = LotteryDrawService.perform_draw(sorteio, prizes)
            sorteio.realizado = True
            sorteio.save()
            count += 1
            
        self.message_user(request, f"{count} sorteios apurados com sucesso.")
    realizar_apuracao.short_description = "Realizar Apuração (Calcular Ganhadores)"

    def buscar_resultado_federal(self, request, queryset):
        from .services import LotteryDrawService
        count = 0
        for sorteio in queryset:
            if not sorteio.numero_concurso:
                 continue
            try:
                results = LotteryDrawService.fetch_federal_results(sorteio.numero_concurso)
                sorteio.premio_1 = results[0]
                sorteio.premio_2 = results[1]
                sorteio.premio_3 = results[2]
                sorteio.premio_4 = results[3]
                sorteio.premio_5 = results[4]
                sorteio.save()
                count += 1
            except Exception as e:
                 self.message_user(request, f"Erro no sorteio {sorteio}: {str(e)}", level='error')
        
        self.message_user(request, f"{count} resultados buscados com sucesso.")
    buscar_resultado_federal.short_description = "Buscar Resultado na Federal (API)"

@admin.register(NotaFiscal)
class NotaFiscalAdmin(admin.ModelAdmin):
    list_display = ('chave_acesso', 'participante', 'valor', 'data_emissao', 'created_at')
    search_fields = ('chave_acesso', 'participante__username', 'participante__cpf_cnpj')
    list_filter = ('data_emissao',)

@admin.register(Bilhete)
class BilheteAdmin(admin.ModelAdmin):
    list_display = ('numero_da_sorte', 'sorteio', 'nota_fiscal', 'is_winner')
    list_filter = ('sorteio', 'is_winner')
    search_fields = ('numero_da_sorte', 'nota_fiscal__chave_acesso')
