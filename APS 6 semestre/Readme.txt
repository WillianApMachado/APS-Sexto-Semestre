Sistema de Segurança de Cofre com Reconhecimento Facial
Este projeto implementa um sistema de segurança biométrica em tempo real. Ele utiliza OpenCV para captura de vídeo, a biblioteca face_recognition para identificação, e o PostgreSQL como banco de dados para persistir os dados dos usuários.

O sistema autentica usuários com base em três níveis de permissão (Nível 1, 2 e 3) e inclui um sistema anti-spoofing (detecção de vivacidade por piscada) para prevenir fraudes com fotos.

1. Dependências de Sistema (Pré-requisitos)
Antes de configurar o Python, é obrigatório que as seguintes ferramentas de sistema estejam instaladas e configuradas:

PostgreSQL: O servidor de banco de dados. (Recomendado: v14 ou superior).

CMake: Necessário para a compilação da biblioteca dlib (uma dependência do face_recognition).


Git: Utilizado pelo pip para baixar dependências de compilação.

2. Configuração do Ambiente Python
Navegue até a pasta do projeto e crie um ambiente virtual:

Bash

python -m venv venv
Ative o ambiente:

Bash

# Windows (PowerShell)
.\venv\Scripts\activate
3. Instalação das Bibliotecas
Com o ambiente virtual (venv) ativado, instale todas as bibliotecas do projeto usando o arquivo requirements.txt:

Bash

pip install -r requirements.txt
Nota: Esta etapa pode demorar vários minutos. O pip precisará baixar e compilar o dlib localmente usando o CMake.

4. Configuração do Banco de Dados
Abra o PgAdmin (ou psql) e conecte-se ao seu servidor PostgreSQL local.

Crie um novo Banco de Dados (Database) com o nome exato: cofre_seguranca.

Abra a "Query Tool" para este novo banco e execute os seguintes comandos SQL para criar as tabelas:

SQL

-- Tabela para armazenar dados biométricos e permissões
CREATE TABLE pessoas_autorizadas (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    nivel_acesso INTEGER NOT NULL,
    encoding_vetor TEXT NOT NULL,
    caminho_imagem TEXT
);

-- Tabela para o log de auditoria de acessos
CREATE TABLE logs_de_acesso (
    log_id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    nome_detectado VARCHAR(100),
    nivel_detectado INTEGER,
    status_acesso VARCHAR(50)
);
5. Cadastro do Administrador Inicial (Bootstrap)
O sistema apresenta um paradoxo: é necessário ser Nível 3 para cadastrar novos usuários, mas o banco de dados começa vazio. Para resolvê-lo, o primeiro usuário (Ministro) deve ser inserido manualmente.

Adicione uma foto nítida do administrador à pasta do projeto (ex: ministro.png).

Use o script gerar_encoding.py para processar esta foto e gerar o comando SQL.
	
Bash

# (Com o venv ativado)
python gerar_encoding.py
O script irá gerar um comando INSERT INTO ... completo no terminal.

Copie e execute este comando SQL na "Query Tool" do PgAdmin para cadastrar o primeiro usuário Nível 3.

6. Execução e Utilização do Sistema
Iniciar o Monitoramento: Com o venv ativado, execute o script principal:

Bash

python Captura_de_video.py
A câmera de segurança será ativada e começará a identificar rostos, aplicando as regras de anti-spoofing e exibindo o status de acesso.

Abrir o Painel de Admin (CRUD):

Seja reconhecido pela câmera como um usuário de Nível 3.

Enquanto o sistema o reconhece, pressione a tecla 'w'.

A câmera de segurança será desligada e o painel de administração será iniciado no terminal.

Usar o Painel de Admin (Terminal):

Você deverá autenticar-se com a senha do banco de dados (a que você definiu para o usuário postgres).

Siga as instruções do menu no terminal para Adicionar, Remover, Atualizar ou Listar usuários.

A opção "Adicionar" iniciará um sub-sistema de câmera para o registro biométrico ao vivo.

Sair:

Pressione 'q' no painel de admin para retornar à câmera de segurança.

Pressione 'q' na janela da câmera para encerrar o programa.