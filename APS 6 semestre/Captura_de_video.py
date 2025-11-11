import cv2
import face_recognition 
import psycopg2
import numpy as np
from Cadastro import abrir_painel_admin
from scipy.spatial import distance as dist


cap = cv2.VideoCapture(0)
locais_dos_rostos = []
status_dos_rostos = []
frame_counter = 0
cores_dos_rosto = []
nivel_autorizacao_atual = 0
nomes_dos_rostos = []
contagem_piscadas_pessoas = {}
frames_olho_fechado_pessoas = {}


def carregar_rostos_do_bd():
    
    conn = None
    
    
    encodings_conhecidos = []
    nomes_conhecidos = []
    niveis_conhecidos = []
    rostos_conhecidos = []

    try:
        conn = psycopg2.connect(
            host="localhost",
            database="cofre_seguranca",
            user="postgres",  
            password="user"  
        )
        
        cursor = conn.cursor()
        

        cursor.execute("SELECT nome, nivel_acesso, encoding_vetor, caminho_imagem FROM pessoas_autorizadas")
        

        for (nome, nivel, encoding_string, caminho_img) in cursor.fetchall():
            

            encoding_array = np.array([float(n) for n in encoding_string.split(",")])
            
            encodings_conhecidos.append(encoding_array)
            nomes_conhecidos.append(nome)
            niveis_conhecidos.append(nivel)
            rostos_conhecidos.append (caminho_img)

            
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Erro ao carregar rostos do banco: {error}")
    finally:
        if conn is not None:
            conn.close()
            
    return encodings_conhecidos, nomes_conhecidos, niveis_conhecidos, rostos_conhecidos
print("Carregando rostos autorizados do banco de dados...")
encodings_conhecidos, nomes_conhecidos, niveis_conhecidos, caminhos_conhecidos = carregar_rostos_do_bd()
print(f"Carregados {len(encodings_conhecidos)} rosto(s) autorizados.")
nivel_autorizacao_atual = 0

def calcular_ear(olho):
    A = dist.euclidean(olho[1], olho[5])
    B = dist.euclidean(olho[2], olho[4])
    
    C = dist.euclidean(olho[0], olho[3])
    ear = (A + B) / (2.0 * C)
    return ear 

while True:
    ret, frame = cap.read(  )
    
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    small_frame = cv2.resize(rgb_frame, (0, 0), fx=0.25, fy=0.25)
    cv2.imshow("camera", frame)
    if frame_counter % 10 == 0: 

        nomes_dos_rostos.clear()
        status_dos_rostos.clear()   
        cores_dos_rosto.clear()
        locais_dos_rostos = face_recognition.face_locations(small_frame )
        encodings_do_rosto = face_recognition.face_encodings(small_frame, locais_dos_rostos)
        pontos_do_rosto = face_recognition.face_landmarks(small_frame)
        for (local, imp_digital, pontos_atuais) in zip(locais_dos_rostos, encodings_do_rosto, pontos_do_rosto): 
            resultados = face_recognition.compare_faces(encodings_conhecidos, imp_digital, tolerance= 0.5)
            nome_da_pessoa = "DESCONHECIDO"
            nivel_da_pessoa = 0
            caminho_da_foto = ""


            if True in resultados:
                indice = resultados.index(True)
                nome_da_pessoa = nomes_conhecidos[indice]
                nivel_da_pessoa = niveis_conhecidos[indice]
                caminho_da_foto = caminhos_conhecidos[indice]   
                nivel_autorizacao_atual = nivel_da_pessoa
                FRAMES_CONSECUTIVOS_PARA_PISCADA = 2    
                if nome_da_pessoa not in contagem_piscadas_pessoas:
                    contagem_piscadas_pessoas[nome_da_pessoa] = 0
                    frames_olho_fechado_pessoas[nome_da_pessoa] = 0
                    
                olho_direito = pontos_atuais['right_eye']
                olho_esquerdo = pontos_atuais['left_eye']
                ear_media = (calcular_ear(olho_direito) + calcular_ear(olho_esquerdo)) / 2.0
                LIMIAR_PISCADA = 0.19
                FRAMES_CONSECUTIVOS_PARA_PISCADA = 1
                
                
                if ear_media < LIMIAR_PISCADA:
                    frames_olho_fechado_pessoas[nome_da_pessoa] += 1
                else:
                    if frames_olho_fechado_pessoas[nome_da_pessoa] >= FRAMES_CONSECUTIVOS_PARA_PISCADA:
                        contagem_piscadas_pessoas[nome_da_pessoa] += 1 
                    frames_olho_fechado_pessoas[nome_da_pessoa] = 0 
                
                if nome_da_pessoa != "DESCONHECIDO" :
                    if contagem_piscadas_pessoas[nome_da_pessoa] >= 1:
                        
                        match nivel_da_pessoa:
                            case 1:
                                verde = (0, 255, 0)
                                cores_dos_rosto.append(verde)
                                status = "Autorizado"
                                status_dos_rostos.append(status)
                                nomes_dos_rostos.append(nome_da_pessoa)
                                print("\n[ACESSO NÍVEL 1 CONCEDIDO]")
                            case 2:
                                laranja = (0, 165, 255)
                                cores_dos_rosto.append(laranja)
                                status = "Autorizado"
                                status_dos_rostos.append(status)
                                nomes_dos_rostos.append(nome_da_pessoa)
                                print("\n[ACESSO NÍVEL 2 CONCEDIDO]")
                        
                            case 3:
                                magenta = (255, 0, 255)
                                cores_dos_rosto.append(magenta)
                                status = "Autorizado"
                                status_dos_rostos.append(status)
                                print("\n[ACESSO NÍVEL 3 CONCEDIDO]")
                                nomes_dos_rostos.append(nome_da_pessoa)
                        
                            
                        
                        
                            case _:
                                branco = (255, 255, 255)
                                cores_dos_rosto.append(branco)
                                status = "Nao autorizado"
                                status_dos_rostos.append(status)
                                nomes_dos_rostos.append("DESCONHECIDO")
                                print ("AVISO! Nivel de acesso invalido")
                        
                    
                    else:
                        status = "Nao autorizado (SPOOF)"
                        cor = (0, 0, 255)
                        cores_dos_rosto.append(cor)
                        status_dos_rostos.append(status)
                        cores_dos_rosto.append(cor)
                        nomes_dos_rostos.append(nome_da_pessoa)
                        print(f"\n[ALERTA DE SPOOFING! Rosto: {nome_da_pessoa}]")

            else:
                status = "Nao autorizado"
                vermelho = (0, 0, 255)
                cores_dos_rosto.append(vermelho)
                status_dos_rostos.append(status)
                nomes_dos_rostos.append("DESCONHECIDO")
                print("\n[ACESSO NEGADO]")

                
                nivel_autorizacao_atual = 0
        
    
    for local,cor,status, nome_texto in zip(locais_dos_rostos, cores_dos_rosto,status_dos_rostos, nomes_dos_rostos  ):

        top, right, bottom, left = local
        cv2.rectangle(frame, (left * 4, top * 4), (right * 4, bottom * 4), (cor), 4)
        cv2.putText(frame, nome_texto + " - " + status, (left * 4, bottom * 4,), cv2.FONT_HERSHEY_TRIPLEX, 1, cor, 1)
    
    frame_counter += 1
    
    cv2.imshow("camera", frame)
        
    


    
    
    key = cv2.waitKey(1)
    if key == ord('w') and nivel_autorizacao_atual == 3:
        cap.release()
        cv2.destroyAllWindows()
        print("\n[GATILHO NÍVEL 3 ATIVADO! INICIANDO CADASTRO...]")
        abrir_painel_admin()
        cap = cv2.VideoCapture(0)
        print("Cadastro concluído. Recarregando rostos do banco...")
        encodings_conhecidos, nomes_conhecidos, niveis_conhecidos, caminhos_conhecidos = carregar_rostos_do_bd()
        print(f"Carregados {len(encodings_conhecidos)} rosto(s) autorizados.")
    if key == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()