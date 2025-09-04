# Sistema de Agendamento para Salão de Cabeleireiro

Sistema completo de agendamento para salões de cabeleireiro unissex, desenvolvido em Flask e Jinja2 com banco de dados SQLite.

## 🚀 Funcionalidades

### 👨‍💼 Painel do Administrador
- **Login:** usuário: `gael`, senha: `123456`
- Gerenciamento completo de comerciantes
- Visualização de estatísticas globais
- Controle de usuários do sistema
- Dashboard com métricas importantes

### 🏪 Painel do Comerciante
- Dashboard personalizado com estatísticas do negócio
- **Gerenciamento de Funcionários:**
  - Cadastrar, editar e excluir funcionários
  - Definir especialidades de cada funcionário
- **Gerenciamento de Serviços:**
  - Criar, editar e excluir serviços
  - Definir preços e duração
  - Categorizar serviços
- **Controle de Agendamentos:**
  - Visualizar todos os agendamentos
  - Confirmar, concluir ou cancelar agendamentos
  - Filtrar por data e status
- **Criação de Contas de Cliente:**
  - Criar contas para clientes diretamente
- **Perfil do Negócio:**
  - Editar informações do salão

### 👤 Painel do Cliente
- **Acesso Restrito ao Salão:** Cliente só acessa o salão onde foi cadastrado
- **Visualizar Serviços do Seu Salão:**
  - Ver serviços disponíveis do salão associado
  - Filtrar por categoria
  - Ver preços e duração
- **Sistema de Agendamento:**
  - Escolher serviço desejado
  - Selecionar funcionário preferido do salão
  - Escolher data e horário disponível
  - Adicionar observações
- **Meus Agendamentos:**
  - Visualizar agendamentos futuros
  - Cancelar agendamentos
  - Filtrar por status
- **Histórico:**
  - Ver serviços já realizados no salão

## 🔐 Sistema de Autenticação

### Login Inteligente
- **Uma única tela de login** que identifica automaticamente o tipo de usuário
- Redirecionamento automático para o painel correspondente
- Sessões seguras com controle de acesso

### Recuperação de Senha
- Opção "Esqueceu sua senha?" na tela de login
- Sistema de token para redefinição segura
- Tokens com expiração de 1 hora

## 🗄️ Banco de Dados

O sistema utiliza **SQLite** com as seguintes tabelas:

- **users** - Usuários do sistema (admin, merchant, client)
- **merchants** - Informações dos comerciantes/salões
- **employees** - Funcionários dos salões
- **services** - Serviços oferecidos
- **employee_services** - Relação funcionário-serviço
- **appointments** - Agendamentos

## 🛠️ Instalação e Execução

### Pré-requisitos
- Python 3.11+
- pip

### Passos para Instalação

1. **Clone ou baixe o projeto:**
```bash
cd salon-booking
```

2. **Ative o ambiente virtual:**
```bash
source venv/bin/activate
```

3. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

4. **Execute o sistema:**
```bash
python src/main.py
```

5. **Acesse o sistema:**
   - Abra seu navegador
   - Vá para: `http://localhost:5000`

## 👥 Usuários Padrão

### Administrador
- **Usuário:** `gael`
- **Senha:** `123456`
- **Acesso:** Painel administrativo completo

### Criando Outros Usuários
- **Comerciantes:** Criados pelo administrador
- **Clientes:** Criados APENAS pelo comerciante (não há auto-cadastro)

## 📱 Interface

### Design Responsivo
- Interface moderna e responsiva
- Compatível com desktop e mobile
- Tema escuro elegante
- Ícones Font Awesome
- Bootstrap 5

### Navegação Intuitiva
- Sidebar com navegação clara
- Breadcrumbs e indicadores de status
- Alertas e notificações em tempo real
- Modais para ações importantes

## 🔧 Estrutura do Projeto

```
salon-booking/
├── src/
│   ├── main.py              # Aplicação principal
│   ├── models/              # Modelos do banco de dados
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── merchant.py
│   │   ├── employee.py
│   │   ├── service.py
│   │   └── appointment.py
│   ├── routes/              # Rotas da aplicação
│   │   ├── auth.py          # Autenticação
│   │   ├── admin.py         # Rotas do admin
│   │   ├── merchant.py      # Rotas do comerciante
│   │   ├── client.py        # Rotas do cliente
│   │   ├── user.py          # Rotas gerais de usuário
│   │   └── web.py           # Rotas das páginas web
│   ├── templates/           # Templates HTML
│   │   ├── base.html        # Template base
│   │   ├── login.html       # Página de login
│   │   ├── admin_dashboard.html
│   │   ├── merchant_dashboard.html
│   │   ├── client_dashboard.html
│   │   └── reset_password.html
│   └── database/            # Banco de dados SQLite
│       └── app.db
├── venv/                    # Ambiente virtual
├── requirements.txt         # Dependências
└── README.md               # Esta documentação
```

## 🚀 Funcionalidades Técnicas

### Backend (Flask)
- **Arquitetura MVC** bem estruturada
- **SQLAlchemy ORM** para banco de dados
- **Blueprints** para organização de rotas
- **Sessões seguras** com controle de acesso
- **CORS habilitado** para integração frontend
- **Middleware de autenticação** personalizado

### Frontend (Jinja2 + Bootstrap)
- **Templates Jinja2** com herança
- **Bootstrap 5** para responsividade
- **jQuery** para interações dinâmicas
- **Chart.js** para gráficos e estatísticas
- **Font Awesome** para ícones
- **AJAX** para comunicação assíncrona

### Segurança
- **Hashing de senhas** com Werkzeug
- **Tokens de recuperação** com expiração
- **Controle de sessão** robusto
- **Validação de dados** no frontend e backend
- **Proteção contra CSRF**

## 📊 Recursos Avançados

### Dashboard Inteligente
- **Estatísticas em tempo real**
- **Gráficos interativos** com Chart.js
- **Métricas de negócio** importantes
- **Indicadores visuais** de performance

### Sistema de Agendamento
- **Verificação de disponibilidade** em tempo real
- **Prevenção de conflitos** de horário
- **Notificações de status** automáticas
- **Histórico completo** de agendamentos

### Gerenciamento Completo
- **CRUD completo** para todas as entidades
- **Filtros e busca** avançados
- **Paginação** para grandes volumes
- **Exportação de dados** (futuro)

## 🔄 Fluxo de Uso

### Para Administradores
1. Login com credenciais de admin
2. Criar comerciantes no sistema
3. Monitorar estatísticas globais
4. Gerenciar usuários

### Para Comerciantes
1. Login com credenciais fornecidas pelo admin
2. Configurar perfil do salão
3. Cadastrar funcionários e serviços
4. Gerenciar agendamentos
5. Criar contas para clientes

### Para Clientes
1. Receber conta criada pelo comerciante
2. Login com credenciais fornecidas
3. Acessar apenas o salão onde foi cadastrado
4. Visualizar serviços do salão
5. Fazer agendamentos
6. Acompanhar status dos agendamentos
7. Ver histórico de serviços

## 🛡️ Segurança e Boas Práticas

- **Senhas criptografadas** com salt
- **Tokens seguros** para recuperação
- **Validação rigorosa** de entrada
- **Controle de acesso** por roles
- **Logs de auditoria** (futuro)
- **Backup automático** (futuro)

## 🚀 Deploy e Produção

### Configurações Recomendadas
- Use **PostgreSQL** em produção
- Configure **SMTP** para emails reais
- Implemente **SSL/HTTPS**
- Configure **logs** adequados
- Use **servidor WSGI** (Gunicorn)

### Variáveis de Ambiente
```bash
FLASK_ENV=production
DATABASE_URL=postgresql://...
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=seu-email
SMTP_PASSWORD=sua-senha
SECRET_KEY=sua-chave-secreta
```

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique esta documentação
2. Consulte os logs da aplicação
3. Teste em ambiente de desenvolvimento

## 🎯 Próximas Funcionalidades

- [ ] Sistema de notificações por email/SMS
- [ ] Integração com calendário Google
- [ ] Sistema de avaliações e comentários
- [ ] Relatórios financeiros avançados
- [ ] App mobile (React Native)
- [ ] Sistema de fidelidade
- [ ] Integração com pagamentos online

---

**Sistema desenvolvido com ❤️ usando Flask, Jinja2 e Bootstrap**



## 🔄 Mudanças na Lógica do Sistema

### Alterações Implementadas:

#### 1. **Remoção do Auto-Cadastro de Clientes**
- ❌ **Antes:** Clientes podiam criar suas próprias contas na tela de login
- ✅ **Agora:** Apenas comerciantes podem criar contas de clientes
- **Impacto:** Maior controle sobre quem acessa o sistema

#### 2. **Acesso Restrito do Cliente**
- ❌ **Antes:** Cliente podia buscar e acessar qualquer salão
- ✅ **Agora:** Cliente só acessa o salão onde foi cadastrado
- **Impacto:** Cada comerciante tem seus próprios clientes exclusivos

#### 3. **Associação Cliente-Comerciante**
- **Novo campo:** `merchant_id` na tabela de usuários
- **Relacionamento:** Cada cliente está vinculado a um comerciante específico
- **Validação:** Sistema verifica se cliente pertence ao salão antes de permitir ações

#### 4. **Interface Modificada**
- **Login:** Removida opção "Criar Conta"
- **Painel do Cliente:** Removida seção "Encontrar Salões"
- **Dashboard do Cliente:** Mostra informações do salão associado

### Benefícios das Mudanças:

1. **Maior Controle:** Comerciantes têm controle total sobre seus clientes
2. **Segurança:** Reduz acesso não autorizado
3. **Organização:** Cada salão mantém sua base de clientes separada
4. **Privacidade:** Clientes só veem informações do seu salão
5. **Gestão:** Facilita o gerenciamento de clientes por salão


