import logging
from email.mime.image import MIMEImage
from pathlib import Path
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.utils.html import escape

logger = logging.getLogger(__name__)


def montar_layout_html(titulo, subtitulo, conteudo_html, cor_destaque="#834db3", badge_texto=None, badge_bg="#f5effb", badge_cor="#6f3fa0"):
    badge_html = ""
    if badge_texto:
        badge_html = f"""
        <span style="display: inline-block; background-color: {badge_bg}; color: {badge_cor};
                     border: 1px solid {badge_cor}33; font-size: 11px; font-weight: 700;
                     padding: 4px 12px; border-radius: 50px; letter-spacing: 0.03em; margin-bottom: 10px;">
          {escape(badge_texto)}
        </span>
        """

    return f"""
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
      <meta charset="UTF-8">
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #1f2937;">
      <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="padding: 8px 0;">
        <tr>
          <td align="left">
            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width: 960px; background-color: #ffffff; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 18px rgba(131, 77, 179, 0.10); border: 1px solid #e2d8f3;">
              
              <!-- Cabeçalho Roxo com Logo Embutida -->
              <tr>
                <td style="background: linear-gradient(135deg, #9d65c9 0%, {cor_destaque} 100%); padding: 16px 24px;">
                  <table role="presentation" cellspacing="0" cellpadding="0">
                    <tr>
                      <td style="vertical-align: middle; padding-right: 12px;">
                        <img src="cid:logo_adotepet" alt="Logo AdotePet" width="42" height="42"
                             style="display: block; width: 42px; height: 42px; border-radius: 50%; object-fit: cover; border: 2px solid rgba(255, 255, 255, 0.45); background-color: #13111a;">
                      </td>
                      <td style="vertical-align: middle;">
                        <div style="font-size: 20px; font-weight: 800; color: #ffffff; letter-spacing: -0.02em; line-height: 1.15;">
                          AdotePet
                        </div>
                        <div style="font-size: 11px; color: rgba(255, 255, 255, 0.85); font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase;">
                          Adoção Responsável
                        </div>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- Título da Notificação -->
              <tr>
                <td style="padding: 20px 24px 10px 24px;">
                  {badge_html}
                  <h1 style="margin: 0 0 4px 0; font-size: 19px; font-weight: 700; color: #1f2937; line-height: 1.3;">
                    {escape(titulo)}
                  </h1>
                  <p style="margin: 0; font-size: 13px; color: #6c757d;">
                    {escape(subtitulo)}
                  </p>
                </td>
              </tr>

              <!-- Corpo Dinâmico -->
              <tr>
                <td style="padding: 6px 24px 20px 24px; font-size: 14px; line-height: 1.5; color: #374151;">
                  {conteudo_html}
                </td>
              </tr>

              <!-- Rodapé Compacto -->
              <tr>
                <td style="background-color: #faf8fd; border-top: 1px solid #ede7f6; padding: 12px 24px; text-align: center; font-size: 11px; color: #6c757d;">
                  <strong style="color: #834db3;">Equipe AdotePet</strong> &bull; E-mail automático da plataforma de adoção.
                </td>
              </tr>

            </table>
          </td>
        </tr>
      </table>
    </body>
    </html>
    """


def enviar_email_seguro(assunto, mensagem_texto, mensagem_html, destinatario):
    if not destinatario:
        return
    try:
        email = EmailMultiAlternatives(
            subject=assunto,
            body=mensagem_texto,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[destinatario],
        )
        email.attach_alternative(mensagem_html, "text/html")

        # Anexa a logo como imagem embutida (cid:logo_adotepet)
        caminho_logo = Path(settings.BASE_DIR) / "static" / "img" / "logoAdotePet.jpeg"
        if caminho_logo.exists():
            with open(caminho_logo, "rb") as f:
                logo_mime = MIMEImage(f.read(), _subtype="jpeg")
                logo_mime.add_header("Content-ID", "<logo_adotepet>")
                logo_mime.add_header("Content-Disposition", "inline", filename="logoAdotePet.jpeg")
                email.attach(logo_mime)

        email.send(fail_silently=False)
    except Exception as exc:
        logger.warning('Falha ao enviar e-mail para %s: %s', destinatario, exc)


def notificarSolicitacao(aplicacao):
    pet = aplicacao.pet
    responsavel = pet.responsavel
    adotante = aplicacao.adotante
    nome_resp = responsavel.get_full_name() or responsavel.username
    nome_adot = adotante.get_full_name() or adotante.username
    telefone_adot = adotante.telefone or "Não informado"
    outros = "Sim" if aplicacao.outros_animais else "Não"

    assunto = f'[AdotePet] Nova solicitação de adoção para {pet.nome}'

    mensagem_texto = (
        f'Olá, {nome_resp}!\n\n'
        f'Você recebeu uma nova solicitação de adoção para o pet {pet.nome}.\n\n'
        f'Dados do interessado:\n'
        f'- Nome: {nome_adot}\n'
        f'- E-mail: {adotante.email}\n'
        f'- Telefone: {telefone_adot}\n'
        f'- Tipo de moradia: {aplicacao.get_tipo_moradia_display()}\n'
        f'- Possui outros animais: {outros}\n'
        f'- Motivação: {aplicacao.motivacao}\n\n'
        f'Acesse o sistema AdotePet na aba "Adoções" para agendar uma visita ou avaliar o pedido.\n\n'
        f'Equipe AdotePet'
    )

    conteudo_html = f"""
      <p style="margin: 0 0 12px 0;">Olá, <strong>{escape(nome_resp)}</strong>! Você recebeu uma nova solicitação de adoção para o pet <strong style="color: #834db3;">{escape(pet.nome)}</strong>.</p>

      <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #f8f6fc; border: 1px solid #e6dcf2; border-radius: 10px; margin: 12px 0;">
        <tr>
          <td style="padding: 12px 16px;">
            <div style="font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #834db3; margin-bottom: 8px;">
              Dados do Interessado
            </div>
            <table role="presentation" width="100%" cellspacing="0" cellpadding="3" style="font-size: 13px;">
              <tr>
                <td style="color: #6c757d; width: 32%;"><strong>Nome:</strong></td>
                <td style="color: #1f2937;">{escape(nome_adot)}</td>
              </tr>
              <tr>
                <td style="color: #6c757d;"><strong>E-mail:</strong></td>
                <td style="color: #1f2937;">{escape(adotante.email)}</td>
              </tr>
              <tr>
                <td style="color: #6c757d;"><strong>Telefone:</strong></td>
                <td style="color: #1f2937;">{escape(telefone_adot)}</td>
              </tr>
              <tr>
                <td style="color: #6c757d;"><strong>Moradia:</strong></td>
                <td style="color: #1f2937;">{escape(aplicacao.get_tipo_moradia_display())} &bull; <strong>Outros animais:</strong> {outros}</td>
              </tr>
            </table>
          </td>
        </tr>
      </table>

      <div style="background-color: #fafbfe; border-left: 4px solid #9d65c9; padding: 10px 14px; border-radius: 0 8px 8px 0; margin: 12px 0;">
        <div style="font-size: 11px; font-weight: 700; text-transform: uppercase; color: #834db3; margin-bottom: 3px;">
          Motivação do Adotante
        </div>
        <div style="font-size: 13px; color: #374151; font-style: italic;">
          "{escape(aplicacao.motivacao)}"
        </div>
      </div>

      <p style="margin: 12px 0 0 0; font-size: 13px; color: #4b5563;">
        Acesse o sistema <strong>AdotePet</strong> na aba <strong>"Adoções"</strong> para agendar uma visita ou responder ao pedido.
      </p>
    """

    mensagem_html = montar_layout_html(
        titulo=f'Novo pedido de adoção para {pet.nome}',
        subtitulo='Um interessado quer dar um lar para este pet.',
        conteudo_html=conteudo_html,
        badge_texto='Nova Solicitação',
    )
    enviar_email_seguro(assunto, mensagem_texto, mensagem_html, responsavel.email)


def notificarVisita(visita):
    aplicacao = visita.aplicacao
    pet = aplicacao.pet
    adotante = aplicacao.adotante
    nome_adot = adotante.get_full_name() or adotante.username
    data_str = visita.data.strftime("%d/%m/%Y")
    hora_str = visita.horario.strftime("%H:%M")

    assunto = f'[AdotePet] Visita agendada para conhecer {pet.nome}!'
    obs_texto = f'- Observações: {visita.observacoes}\n' if visita.observacoes else ''

    mensagem_texto = (
        f'Olá, {nome_adot}!\n\n'
        f'O responsável pelo pet {pet.nome} agendou uma visita presencial com você.\n\n'
        f'Detalhes da visita:\n'
        f'- Data: {data_str}\n'
        f'- Horário: {hora_str}\n'
        f'- Local: {visita.local}\n'
        f'{obs_texto}\n'
        f'Você pode acompanhar o agendamento na aba "Visitas" do AdotePet.\n\n'
        f'Equipe AdotePet'
    )

    obs_html = ""
    if visita.observacoes:
        obs_html = f"""
        <tr>
          <td style="color: #6c757d; vertical-align: top;"><strong>Observações:</strong></td>
          <td style="color: #1f2937;">{escape(visita.observacoes)}</td>
        </tr>
        """

    conteudo_html = f"""
      <p style="margin: 0 0 12px 0;">Olá, <strong>{escape(nome_adot)}</strong>! O responsável pelo pet <strong style="color: #834db3;">{escape(pet.nome)}</strong> agendou um encontro presencial com você.</p>

      <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #f4f9fd; border: 1px solid #d5e8f7; border-radius: 10px; margin: 12px 0;">
        <tr>
          <td style="padding: 12px 16px;">
            <div style="font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #0284c7; margin-bottom: 8px;">
              Detalhes do Encontro
            </div>
            <table role="presentation" width="100%" cellspacing="0" cellpadding="3" style="font-size: 13px;">
              <tr>
                <td style="color: #6c757d; width: 28%;"><strong>Data e Horário:</strong></td>
                <td style="color: #1f2937; font-weight: 600;">{data_str} às {hora_str}</td>
              </tr>
              <tr>
                <td style="color: #6c757d; vertical-align: top;"><strong>Local:</strong></td>
                <td style="color: #1f2937;">{escape(visita.local)}</td>
              </tr>
              {obs_html}
            </table>
          </td>
        </tr>
      </table>

      <p style="margin: 12px 0 0 0; font-size: 13px; color: #4b5563;">
        Você pode acompanhar este agendamento a qualquer momento na aba <strong>"Visitas"</strong> do AdotePet.
      </p>
    """

    mensagem_html = montar_layout_html(
        titulo=f'Visita agendada para conhecer {pet.nome}!',
        subtitulo='Confira a data, o horário e o endereço do encontro.',
        conteudo_html=conteudo_html,
        badge_texto='Visita Agendada',
        badge_bg='#e0f7fa',
        badge_cor='#006064',
    )
    enviar_email_seguro(assunto, mensagem_texto, mensagem_html, adotante.email)


def notificarStatusAdocao(aplicacao):
    pet = aplicacao.pet
    adotante = aplicacao.adotante
    nome_adotante = adotante.get_full_name() or adotante.username
    nome_resp = pet.responsavel.get_full_name() or pet.responsavel.username
    contato_resp = pet.responsavel.telefone or pet.responsavel.email

    if aplicacao.status == 'A':
        assunto = f'[AdotePet] Parabéns! Sua adoção de {pet.nome} foi aprovada!'

        mensagem_texto = (
            f'Olá, {nome_adotante}!\n\n'
            f'Temos uma ótima notícia: sua solicitação para adotar {pet.nome} foi APROVADA!\n\n'
            f'O Termo de Adoção já está disponível para visualização na aba "Adoções" do sistema.\n'
            f'Entre em contato com o responsável ({nome_resp} - {contato_resp}) para combinar a entrega.\n\n'
            f'Equipe AdotePet'
        )

        conteudo_html = f"""
          <p style="margin: 0 0 12px 0;">Olá, <strong>{escape(nome_adotante)}</strong>! Temos uma ótima notícia: sua solicitação para adotar <strong style="color: #047857;">{escape(pet.nome)}</strong> foi <strong>aprovada</strong>!</p>

          <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #ecfdf5; border: 1px solid #a7f3d0; border-radius: 10px; margin: 12px 0;">
            <tr>
              <td style="padding: 12px 16px;">
                <div style="font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #047857; margin-bottom: 6px;">
                  Próximos Passos
                </div>
                <p style="margin: 0 0 8px 0; font-size: 13px; color: #1f2937;">
                  O <strong>Termo de Adoção</strong> já está disponível para visualização na aba <strong>"Adoções"</strong> do sistema.
                </p>
                <p style="margin: 0; font-size: 13px; color: #1f2937;">
                  <strong>Responsável:</strong> {escape(nome_resp)} &bull; <strong>Contato:</strong> {escape(contato_resp)}
                </p>
              </td>
            </tr>
          </table>

          <p style="margin: 12px 0 0 0; font-size: 13px; color: #4b5563;">
            Entre em contato com o responsável para combinar a entrega do seu novo amigo!
          </p>
        """

        mensagem_html = montar_layout_html(
            titulo=f'Parabéns! A adoção de {pet.nome} foi aprovada!',
            subtitulo='Seu termo de adoção já foi gerado na plataforma.',
            conteudo_html=conteudo_html,
            badge_texto='Adoção Aprovada',
            badge_bg='#ecfdf5',
            badge_cor='#047857',
        )
        enviar_email_seguro(assunto, mensagem_texto, mensagem_html, adotante.email)

    elif aplicacao.status == 'R':
        assunto = f'[AdotePet] Atualização sobre sua solicitação para {pet.nome}'

        mensagem_texto = (
            f'Olá, {nome_adotante}.\n\n'
            f'Informamos que sua solicitação de adoção para {pet.nome} não foi aprovada neste momento.\n\n'
            f'Continue acompanhando nosso catálogo — há muitos outros pets esperando por um lar!\n\n'
            f'Equipe AdotePet'
        )

        conteudo_html = f"""
          <p style="margin: 0 0 12px 0;">Olá, <strong>{escape(nome_adotante)}</strong>. Informamos que sua solicitação de adoção para <strong>{escape(pet.nome)}</strong> não foi aprovada neste momento.</p>

          <div style="background-color: #f8f9fb; border: 1px solid #e5e7eb; border-radius: 10px; padding: 12px 16px; margin: 12px 0; font-size: 13px; color: #4b5563;">
            Não desanime! Continue acompanhando nosso catálogo no <strong>AdotePet</strong> — há muitos outros pets esperando por um lar cheio de carinho.
          </div>
        """

        mensagem_html = montar_layout_html(
            titulo=f'Atualização sobre {pet.nome}',
            subtitulo='Status da sua solicitação de adoção.',
            conteudo_html=conteudo_html,
            badge_texto='Solicitação Não Aprovada',
            badge_bg='#fef2f2',
            badge_cor='#b91c1c',
        )
        enviar_email_seguro(assunto, mensagem_texto, mensagem_html, adotante.email)

def notificarCancelamento(aplicacao):
    pet = aplicacao.pet
    responsavel = pet.responsavel
    adotante = aplicacao.adotante
    nome_resp = responsavel.get_full_name() or responsavel.username
    nome_adot = adotante.get_full_name() or adotante.username

    assunto = f'[AdotePet] Solicitação de adoção cancelada para {pet.nome}'

    mensagem_texto = (
        f'Olá, {nome_resp}.\n\n'
        f'Informamos que {nome_adot} cancelou a solicitação de adoção para o pet {pet.nome}.\n\n'
        f'O status de {pet.nome} voltou automaticamente para "Disponível" no catálogo do AdotePet.\n\n'
        f'Equipe AdotePet'
    )

    conteudo_html = f"""
      <p style="margin: 0 0 12px 0;">Olá, <strong>{escape(nome_resp)}</strong>. Informamos que <strong>{escape(nome_adot)}</strong> cancelou a solicitação de adoção para o pet <strong style="color: #834db3;">{escape(pet.nome)}</strong>.</p>

      <div style="background-color: #f8f9fb; border: 1px solid #e5e7eb; border-radius: 10px; padding: 12px 16px; margin: 12px 0; font-size: 13px; color: #374151;">
        Caso não existam outras solicitações ativas, o pet <strong>{escape(pet.nome)}</strong> voltou automaticamente para o status <strong>Disponível</strong> no catálogo do AdotePet.
      </div>
    """

    mensagem_html = montar_layout_html(
        titulo=f'Solicitação cancelada para {pet.nome}',
        subtitulo='O interessado desistiu do pedido de adoção.',
        conteudo_html=conteudo_html,
        badge_texto='Pedido Cancelado',
        badge_bg='#fef2f2',
        badge_cor='#b91c1c',
    )

    enviar_email_seguro(assunto, mensagem_texto, mensagem_html, responsavel.email)