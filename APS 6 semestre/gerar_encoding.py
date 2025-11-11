import face_recognition
import os
import shutil

print("--- Assistente de Cadastro do Primeiro Usuário (Admin) ---")
print("Este script irá gerar um comando SQL para inserir o primeiro usuário no banco.")


arquivo_imagem = input("\nDigite o nome do arquivo da foto (ex: ministro.png): ")
nome_pessoa = input("Digite o nome completo para o banco (ex: Ministro Willian): ")

try:
    nivel_acesso = int(input("Digite o nível de acesso (deve ser 3 para o primeiro admin): "))
except ValueError:
    print("Erro: Nível deve ser um número. Saindo.")
    exit()


try:
    print(f"Carregando imagem '{arquivo_imagem}'...")
    imagem = face_recognition.load_image_file(arquivo_imagem)
    lista_encodings = face_recognition.face_encodings(imagem)

    if len(lista_encodings) == 0:
        print(f"ERRO: Nenhum rosto foi encontrado em '{arquivo_imagem}'.")
    elif len(lista_encodings) > 1:
        print(f"ERRO: Mais de um rosto foi encontrado em '{arquivo_imagem}'. Use uma foto com apenas uma pessoa.")
    else:

        encoding_array = lista_encodings[0]
        

        encoding_string = ",".join(str(e) for e in encoding_array)
        

        os.makedirs("imagens_cadastradas", exist_ok=True)
        nome_arquivo_seguro = nome_pessoa.lower().replace(" ", "_") + ".png"
        caminho_para_salvar_db = f"imagens_cadastradas/{nome_arquivo_seguro}"
        
        shutil.copy(arquivo_imagem, caminho_para_salvar_db)
        print(f"Foto de referência copiada para '{caminho_para_salvar_db}'")
        

        sql_command = f"""
INSERT INTO pessoas_autorizadas (nome, nivel_acesso, encoding_vetor, caminho_imagem)
VALUES 
(
  '{nome_pessoa}', 
  {nivel_acesso}, 
  '{encoding_string}', 
  '{caminho_para_salvar_db}'
);
"""
        print("\n" + "="*50)
        print(" SUCESSO! COMANDO SQL GERADO ")
        print("="*50)
        print("\nCopie e cole todo o comando abaixo na 'Query Tool' do seu PgAdmin:\n")
        print(sql_command)
        print("="*50)

except FileNotFoundError:
    print(f"ERRO: Arquivo '{arquivo_imagem}' não encontrado. Verifique se ele está na mesma pasta que este script.")
except Exception as e:
    print(f"Ocorreu um erro inesperado: {e}")