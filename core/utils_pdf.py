import re
import io
from datetime import datetime
from pypdf import PdfReader

def extrair_dados_pdf(pdf_file) -> dict:
    """
    Extrai apenas a Chave de Acesso (44 ou 50 dígitos) do PDF.
    Retorna {'chave': str} ou {'erro': str}.
    """
    try:
        reader = PdfReader(pdf_file)
        text = ""
        # Lê apenas a primeira página
        if len(reader.pages) > 0:
            text = reader.pages[0].extract_text()
            
        if not text:
            return {'erro': 'Não foi possível ler o texto do PDF (arquivo vazio ou imagem).'}

        # Normaliza o texto removendo espaços e quebras de linha
        # Cuidado para não remover hifens ou outros caracteres que podem separar a chave?
        # Geralmente a chave é numérica pura.
        text_clean = re.sub(r'\s+', '', text)
        
        # Procura por chave de 50 dígitos (NFSe Nacional)
        match_50 = re.search(r'(\d{50})', text_clean)
        # Procura por chave de 44 dígitos (NFe/NFCe padrão)
        match_44 = re.search(r'(\d{44})', text_clean)

        if match_50:
             return {'chave': match_50.group(1)}
        elif match_44:
             return {'chave': match_44.group(1)}
        
        return {'erro': 'Chave de acesso não encontrada no PDF (esperado 44 ou 50 dígitos).'}

    except Exception as e:
        return {'erro': f'Erro ao processar PDF: {str(e)}'}
