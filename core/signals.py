import random
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import transaction
from django.db.models import Sum
from .models import NotaFiscal, Sorteio, Bilhete

@receiver(post_save, sender=NotaFiscal)
def gerar_bilhetes(sender, instance, created, **kwargs):
    if created:
        # Busca sorteio ativo para a data de emissão
        sorteio = Sorteio.objects.filter(
            ativo=True,
            periodo_inicio__lte=instance.data_emissao,
            periodo_fim__gte=instance.data_emissao
        ).first()

        if sorteio:
            from .services import LotteryDrawService
            LotteryDrawService.generate_tickets_for_note(instance, sorteio)
