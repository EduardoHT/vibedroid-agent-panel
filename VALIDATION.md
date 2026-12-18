# Validação do servidor

## 18/12/2026

Testes automatizados do contrato HTTP local (Python 3.11):

- autenticação de leitura e de escrita;
- validação de mensagem e de modelo;
- envio e histórico da conversa;
- retomada e criação de sessões.

Resultado: 6 testes aprovados.

Prova de integração Antigravity ACP em workspace de teste separado:

- handshake e sessão confirmados;
- 19 opções de modelo retornadas pelo agente;
- 4 registros de franquia retornados pelo comando de uso;
- mensagem de teste "Responda apenas OK." concluída com resposta "OK";
- 4 eventos registrados na sessão de teste.

A disponibilidade dos modelos e das franquias varia conforme o provedor e o plano em uso.

### Build Android

Gradle 8.10.2, Android Gradle Plugin 8.7.3, Kotlin 2.0.21, JDK 17 e Android SDK 35. A tarefa `:app:assembleDebug` terminou com sucesso, executando 35 tarefas; o Gradle Wrapper foi gerado.

O pacote APK de depuração tem 8.757.005 bytes. A assinatura foi verificada pelo apksigner; a atividade principal e o pacote Android foram verificados pelo aapt.

SHA-256: 86279E5B00382C227DBFDD555CFB55896EBFF7192451EACA59A6B7DDA7F05C3E

### Execução Android

O AVD Android 35 foi criado e reconhecido pelo ADB. O emulador informou ausência de acelerador de hardware. Duas tentativas de emulação por software (com renderização e sem janela) permaneceram offline no ADB, impedindo a instalação e a validação visual do APK. A compilação, a assinatura e os testes do servidor foram concluídos; o teste ponta a ponta em dispositivo Android não foi executado.
