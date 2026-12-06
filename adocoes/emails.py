import logging
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def enviar_email_seguro(assunto, mensagem, destinatario):
    if not destinatario:
        return
    try:
        send_mail(
            subject=assunto,
            message=mensagem,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[destinatario],
            fail_silently=False,
        )
    except Exception as exc:
        logger.warning('Falha ao enviar e-mail para %s: %s', destinatario, exc)


def notificarSolicitacao(aplicacao):
    pet = aplicacao.pet
    responsavel = pet.responsavel
    adotante = aplicacao.adotante

    assunto = f'[AdotePet] Nova solicitação de adoção para {pet.nome}'
    mensagem = (
        f'Olá, {responsavel.get_full_name() or responsavel.username}!\n\n'
        f'Você recebeu uma nova solicitação de adoção para o pet {pet.nome}.\n\n'
        f'Dados do interessado:\n'
        f'- Nome: {adotante.get_full_name() or adotante.username}\n'
        f'- E-mail: {adotante.email}\n'
        f'- Telefone: {adotante.telefone or "Não informado"}\n'
        f'- Tipo de moradia: {aplicacao.get_tipo_moradia_display()}\n'
        f'- Possui outros animais: {"Sim" if aplicacao.outros_animais else "Não"}\n'
        f'- Motivação: {aplicacao.motivacao}\n\n'
        f'Acesse o sistema AdotePet na aba "Adoções" para agendar uma visita ou avaliar o pedido.\n\n'
        f'Equipe AdotePet'
    )
    enviar_email_seguro(assunto, mensagem, responsavel.email)


def notificarVisita(visita):
    aplicacao = visita.aplicacao
    pet = aplicacao.pet
    adotante = aplicacao.adotante

    assunto = f'[AdotePet] Visita agendada para conhecer {pet.nome}!'
    obs_texto = f'- Observações: {visita.observacoes}\n' if visita.observacoes else ''
    mensagem = (
        f'Olá, {adotante.get_full_name() or adotante.username}!\n\n'
        f'O responsável pelo pet {pet.nome} agendou uma visita presencial com você.\n\n'
        f'Detalhes da visita:\n'
        f'- Data: {visita.data.strftime("%d/%m/%Y")}\n'
        f'- Horário: {visita.horario.strftime("%H:%M")}\n'
        f'- Local: {visita.local}\n'
        f'{obs_texto}\n'
        f'Você pode acompanhar o agendamento na aba "Visitas" do AdotePet.\n\n'
        f'Equipe AdotePet'
    )
    enviar_email_seguro(assunto, mensagem, adotante.email)


def notificarStatusAdocao(aplicacao):
    pet = aplicacao.pet
    adotante = aplicacao.adotante
    nome_adotante = adotante.get_full_name() or adotante.username

    if aplicacao.status == 'A':
        assunto = f'[AdotePet] Parabéns! Sua adoção de {pet.nome} foi aprovada!'
        mensagem = (
            f'Olá, {nome_adotante}!\n\n'
            f'Temos uma ótima notícia: sua solicitação para adotar {pet.nome} foi APROVADA!\n\n'
            f'O Termo de Adoção já está disponível para visualização na aba "Adoções" do sistema.\n'
            f'Entre em contato com o responsável ({pet.responsavel.get_full_name() or pet.responsavel.username} - '
            f'{pet.responsavel.telefone or pet.responsavel.email}) para combinar a entrega.\n\n'
            f'Equipe AdotePet'
        )
        enviar_email_seguro(assunto, mensagem, adotante.email)

    elif aplicacao.status == 'R':
        assunto = f'[AdotePet] Atualização sobre sua solicitação para {pet.nome}'
        mensagem = (
            f'Olá, {nome_adotante}.\n\n'
            f'Informamos que sua solicitação de adoção para {pet.nome} não foi aprovada neste momento.\n\n'
            f'Continue acompanhando nosso catálogo — há muitos outros pets esperando por um lar!\n\n'
            f'Equipe AdotePet'
        )
        enviar_email_seguro(assunto, mensagem, adotante.email)