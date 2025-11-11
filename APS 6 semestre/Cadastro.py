import cv2
import face_recognition
import psycopg2
import sys
import getpass  
import os
import numpy as np
from time import sleep
locais_dos_rostos = []
os.makedirs("imagens_cadastradas", exist_ok=True)
DB_CONFIG = {
    "host": "localhost",
    "database": "cofre_seguranca",
    "user": "postgres"
}
def cadastrar_rosto_no_bd(conn, nome, nivel, encoding, caminho_img):
    encoding_como_string = ",".join(str(e) for e in encoding)
    
    try:
        cursor = conn.cursor()
        sql = """
        INSERT INTO pessoas_autorizadas (nome, nivel_acesso, encoding_vetor, caminho_imagem)
        VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (nome, nivel, encoding_como_string, caminho_img))
        conn.commit()
        print(f"Pessoa '{nome}' cadastrada com sucesso!")
        
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Erro ao cadastrar: {error}")
        conn.rollback()



def deletar_usuario_do_bd(conn):
    print("\n--- [MODO DE REMOÇÃO DE USUÁRIO] ---")
    nome_para_deletar = input("Digite o nome exato do usuário que deseja REMOVER: ")
    if not nome_para_deletar:
        print("Remoção cancelada.")
        return

    try:
        cursor = conn.cursor()
        sql = "DELETE FROM pessoas_autorizadas WHERE nome = %s"
        cursor.execute(sql, (nome_para_deletar,))
        
        if cursor.rowcount == 0:
            print(f"Erro: Nenhum usuário com o nome '{nome_para_deletar}' foi encontrado.")
        else:
            conn.commit() 
            print(f"Usuário '{nome_para_deletar}' removido com sucesso!")
            
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Erro ao remover: {error}")
        conn.rollback()

def iniciar_cadastro_com_camera(conn):

    novo_nome = input("Digite o nome da pessoa a ser cadastrada: ")
    if not novo_nome:
        print("Cadastro cancelado.")
        return
        
    try:
        novo_acesso = int(input("Digite o nível de acesso (1, 2, ou 3): "))
        if novo_acesso not in [1, 2, 3]:
            print("Nível inválido. Deve ser 1, 2, ou 3. Cadastro cancelado.")
            return
    except ValueError:
        print("Nível inválido. Deve ser um número. Cadastro cancelado.")
        return
        
    print("\n[MODO DE CADASTRO DE ROSTO]")
    print("Posicione a nova pessoa na câmera...")
    print("Pressione 'R' para tirar a foto ou 'Q' para cancelar.")
    
    cap_cadastro = cv2.VideoCapture(0)
    if not cap_cadastro.isOpened():
        print("Erro! Não foi possível ligar a câmera de cadastro.")
        return

    frame_capturado = None
    
    while True:
        ret, frame = cap_cadastro.read()
        if not ret: 
            print("Erro de câmera no cadastro, tentando novamente...")
            sleep(0.1)
            continue
            
        cv2.imshow("Modo de Cadastro - Pressione 'R' para foto, 'Q' para sair", frame)
        key = cv2.waitKey(1)
        
        if key == ord('r'):
            frame_capturado = frame 
            print("Foto capturada! Confirmando...")
            cv2.imshow("Confirmar Foto? (S=Salvar, N=Tentar de Novo)", frame)
            
            while True:
                key_confirm = cv2.waitKey(1)
                if key_confirm == ord('s'):
                    print("Foto confirmada.")
                    break 
                if key_confirm == ord('n'):
                    frame_capturado = None 
                    cv2.destroyWindow("Confirmar Foto? (S=Salvar, N=Tentar de Novo)")
                    break 
                    
            if frame_capturado is not None:
                break 
        
        if key == ord('q'):
            print("Cadastro cancelado pelo usuário.")
            break 
            
    cap_cadastro.release()
    cv2.destroyAllWindows()
    
    if frame_capturado is not None:
        try:
            print("Processando imagem...")
            rgb_frame = cv2.cvtColor(frame_capturado, cv2.COLOR_BGR2RGB)
            encodings_do_rosto = face_recognition.face_encodings(rgb_frame)
            
            if len(encodings_do_rosto) == 1:
                encoding_final = encodings_do_rosto[0]
                
                
                os.makedirs("imagens_cadastradas", exist_ok=True)
                nome_arquivo = novo_nome.lower().replace(" ", "_") + ".png"
                caminho_salvo = f"imagens_cadastradas/{nome_arquivo}"
                cv2.imwrite(caminho_salvo, frame_capturado)
                
                
                cadastrar_rosto_no_bd(conn, novo_nome, novo_acesso, encoding_final, caminho_salvo)
            else:
                print("ERRO NA FOTO: Nenhum rosto (ou rostos demais) detectado.")
        except Exception as e:
            print(f"Erro ao processar a foto: {e}")
            

            
def atualizar_nivel_do_bd(conn):
    print("\n--- [MODO DE ATUALIZAÇÃO DE NÍVEL] ---")
    nome = input("Digite o nome exato do usuário que deseja ATUALIZAR: ")
    
    try:
        novo_nivel = int(input(f"Digite o NOVO nível de acesso (1, 2, ou 3) para '{nome}': "))
        if novo_nivel not in [1, 2, 3]:
            print("Nível inválido. Deve ser 1, 2, ou 3. Operação cancelada.")
            return
    except ValueError:
        print("Entrada inválida. Operação cancelada.")
        return

    try:
        cursor = conn.cursor()
        sql = "UPDATE pessoas_autorizadas SET nivel_acesso = %s WHERE nome = %s"
        cursor.execute(sql, (novo_nivel, nome))
        
        if cursor.rowcount == 0:
            print(f"Erro: Nenhum usuário com o nome '{nome}' foi encontrado.")
        else:
            conn.commit() 
            print(f"Nível de '{nome}' atualizado para {novo_nivel} com sucesso!")
        
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Erro ao atualizar: {error}")
        conn.rollback()

def listar_usuarios_do_bd(conn):
    print("\n--- [LISTA DE USUÁRIOS AUTORIZADOS] ---")
    try:
        cursor = conn.cursor()
        
        sql = "SELECT nome, nivel_acesso FROM pessoas_autorizadas ORDER BY nivel_acesso DESC, nome ASC"
        
        cursor.execute(sql)
        
        usuarios = cursor.fetchall()
        
        if not usuarios:
            print("Nenhum usuário cadastrado no banco de dados.")
            return

        print(f"Total de {len(usuarios)} usuários encontrados:")
        print("-" * 40)
        print(f"{'Nível':<10} | {'Nome':<30}")
        print("-" * 40)
        
        for (nome, nivel) in usuarios:
            print(f"Nível {nivel:<6} | {nome:<30}")
        
        print("-" * 40)

    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Erro ao listar usuários: {error}")

def abrir_painel_admin():
    print("\n--- [PAINEL DE ADMIN DO COFRE] ---")
    
    conn = None
    try:
        senha_admin = getpass.getpass("Digite a senha do banco de dados para iniciar a sessão de admin: ")
        
        conn = psycopg2.connect(
            host=DB_CONFIG["host"],
            database=DB_CONFIG["database"],
            user=DB_CONFIG["user"], 
            password=senha_admin
        )
        print("Conexão estabelecida. Sessão de admin iniciada.")

        while True:
            print("\nO que você deseja fazer?")
            print("  1 - Adicionar novo usuário (pela câmera)")
            print("  2 - Remover usuário existente")
            print("  3 - Atualizar nível de usuário")
            print("  4 - Listar todos os usuários")
            print("  (Digite 'q' para sair do painel de admin)")
            
            escolha = input("Sua escolha: ")
            
            if escolha == '1':
                iniciar_cadastro_com_camera(conn) 
            
            elif escolha == '2':
                deletar_usuario_do_bd(conn)
            
            elif escolha == '3':
                atualizar_nivel_do_bd(conn) 
            elif escolha == '4': 
                listar_usuarios_do_bd(conn)
            elif escolha.lower() == 'q':
                print("Saindo do painel de admin...")
                break 
            
            else:
                print("Escolha inválida. Tente novamente.")

    except psycopg2.OperationalError:
        print("\nERRO FATAL: Senha do banco incorreta. Sessão de admin não iniciada.")
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Erro na sessão de admin: {error}")
    finally:
        if conn is not None:
            conn.close()
            print("Sessão de admin encerrada.")