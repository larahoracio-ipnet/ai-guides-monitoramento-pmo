# AI Guides | Monitoramento PMO

Aplicação web para registrar monitoramentos mensais da adoção do AI Guides, projetos apresentados pelos GPs, feedbacks e ações do PMO.

## Publicação no Render
1. Crie um banco PostgreSQL no Render.
2. Copie a URL de conexão do banco (DATABASE_URL).
3. Crie um Web Service conectado ao repositório GitHub `ai-guides-monitoramento-pmo`.
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn app:app`
6. Configure as variáveis de ambiente:
   - `DATABASE_URL`: URL do PostgreSQL
   - `SECRET_KEY`: chave longa, aleatória e secreta
   - `LARA_USERNAME` e `LARA_PASSWORD`: credenciais individuais da responsável pelo PMO
   - `LUCIANO_USERNAME` e `LUCIANO_PASSWORD`: credenciais individuais da liderança do PMO
7. Faça o deploy.

O `render.yaml` é um modelo de configuração do serviço web; o banco PostgreSQL deve ser criado separadamente.

## Segurança
- Mantenha o repositório privado.
- Nunca coloque senhas ou URLs privadas no GitHub.
- Restrinja o acesso ao serviço e ao banco.
- Antes de inserir dados reais de clientes/projetos, confirme com TI/Segurança da Informação se a hospedagem externa está autorizada.
- Configure backups compatíveis com a política de retenção da empresa.

O app cria os 11 GPs iniciais automaticamente no primeiro início do banco.
