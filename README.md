# Central de Notificações (Django)

Sistema web de notificações em tempo real com Django, Django Channels (WebSocket),
Celery + Redis como fila de processamento. Administradores podem criar usuários,
definir permissões e enviar alertas para um ou vários destinatários. Cada usuário
acessa apenas as suas próprias notificações.

Este projeto é o equivalente em Django do projeto Laravel "Notification-Laravel".

## ✨ Recursos

- Login por e-mail e senha
- Primeira conta administradora criada por comando local no terminal
- Interface em português do Brasil
- Papéis `admin` e `usuario`
- Cadastro de novos usuários somente por administradores dentro do sistema
- Envio de notificações para destinatários selecionados
- Atualização instantânea no sino via Django Channels (WebSocket)
- Histórico de notificações e marcação como lida
- SQLite para desenvolvimento local
- Proteções de segurança: bloqueio de força bruta no login (django-axes),
  cookies HttpOnly/SameSite, isolamento de dados por usuário, validação de senha,
  CSRF em todos os formulários, WebSocket autenticado por sessão

## 🛠️ Tecnologias

- Django 5.1
- Python 3.11+
- SQLite
- Django Channels + Daphne (ASGI)
- Redis (channel layer do Channels + broker do Celery)
- Celery (fila de processamento)
- django-axes (bloqueio de tentativas de login)

## ✅ Requisitos

- Python 3.11 ou superior
- Redis instalado e rodando (`redis-server`)
- pip / virtualenv

## 🚀 Instalação

Na raiz do projeto:

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
python - c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
# copie a chave gerada para SECRET_KEY dentro do .env
```

Edite o `.env` gerado (equivalente ao `.env` do Laravel):

```
SECRET_KEY=<cole-a-chave-gerada-aqui>
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
REDIS_URL=redis://127.0.0.1:6379/0
CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0
```

Finalize a preparação:

```bash
python manage.py migrate
```

## ▶️ Executando localmente

Abra três terminais na raiz do projeto e mantenha os três processos ativos
(mesmo espírito do setup do Laravel com `serve` + `reverb:start` + `queue:work`):

```bash
# Terminal 1 — Redis (camada de canais do Channels + broker do Celery)
redis-server

# Terminal 2 — worker do Celery (processa o envio das notificações em fila)
celery -A config worker -l info

# Terminal 3 — servidor Django (HTTP + WebSocket, via Daphne/ASGI)
python manage.py runserver 127.0.0.1:8000
```

Acesse: http://127.0.0.1:8000

> O worker do Celery é obrigatório: `send_notification_task` roda em fila, então
> a notificação fica pendente se o worker não estiver rodando — igual ao
> `NovoAlerta implements ShouldQueue` do projeto Laravel.
>
> O Redis também precisa estar ativo para o alerta aparecer sem atualizar a página
> (é o que faz o papel do `reverb:start`).

## 👤 Primeiro acesso

1. Crie a conta administrativa localmente via terminal:

```bash
python manage.py shell
from accounts.models import User
User.objects.create_superuser(email='admin@gmail.com', password='admin')
```

2. Inicie o projeto e acesse a tela de login.
3. Acesse a área de usuários dentro do sistema para criar novos usuários.
4. Use **Enviar notificação** (`/notificacoes/nova/`) para escolher destinatários
   e publicar um alerta.

## Rotas principais

Administradores podem acessar:

- `/admin/usuarios/` — usuários e permissões
- `/admin/usuarios/novo/` — cadastro de usuário
- `/notificacoes/nova/` — envio de notificações
- `/django-admin/` — painel nativo do Django (leitura de notificações, gestão avançada)

Usuários comuns podem acessar:

- `/dashboard/` — painel principal
- `/notificacoes/` — histórico próprio

## 🔄 Fluxo de uma notificação

1. O administrador envia o formulário em `/notificacoes/nova/`.
2. A view cria a notificação no banco e dispara a task assíncrona para o Celery.
3. O worker do Celery processa a task e grava os registros por destinatário.
4. O worker publica o evento no grupo privado `user_<id>` via `channel_layer.group_send`.
5. O `NotificationConsumer` (Channels) envia a mensagem pelo WebSocket.
6. O JavaScript no `base.html` atualiza o sino no navegador — sem recarregar a página.

## 🔐 Segurança implementada

- Senhas com hash (PBKDF2, padrão do Django) e validadores de senha forte
- `django-axes`: bloqueia o login após 5 tentativas erradas por 1 hora
- Cookies de sessão `HttpOnly`, `SameSite=Lax`, e `Secure` configurável via `.env`
- CSRF ativo em todos os formulários (`{% csrf_token %}`)
- WebSocket só aceita conexão de usuário autenticado (`AuthMiddlewareStack`) e
  valida a origem da conexão (`AllowedHostsOriginValidator`)
- Cada usuário só enxerga/edita as próprias notificações (queries sempre
  filtradas por `recipient=request.user`, nunca por ID vindo da URL sem checagem)
- Cadastro de novos usuários restrito a administradores após a primeira conta
- `SECRET_KEY` e credenciais nunca versionadas — tudo via `.env` (`python-decouple`)

## 🧪 Comandos úteis

```bash
python manage.py showmigrations
python manage.py check --deploy   # checklist de segurança para produção
celery -A config inspect active   # ver tasks em execução no worker
```

## ⚠️ Observações

- Nunca versionar o arquivo `.env` ou credenciais reais.
- Em produção, defina `DEBUG=False`, configure `ALLOWED_HOSTS`,
  `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True`,
  `SECURE_SSL_REDIRECT=True` e sirva atrás de HTTPS.
- O SQLite foi configurado para desenvolvimento local; em produção, considere
  PostgreSQL para melhor concorrência de escrita.
- Rode `python manage.py collectstatic` antes de subir para produção.
