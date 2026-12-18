# Validação da versão 0.1.1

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

Gradle 8.10.2, Android Gradle Plugin 8.7.3, Kotlin 2.0.21, JDK 17 e Android SDK 35. A tarefa `:app:assembleDebug` terminou com sucesso, com 35 tarefas, sendo 7 executadas e 28 atualizadas. A versão do aplicativo é 0.1.1, com código de versão 2.

O pacote APK de depuração tem 8.757.005 bytes. A assinatura foi verificada pelo apksigner; a atividade principal e o pacote Android foram verificados pelo aapt.

SHA-256: 7e8323e1fea1377210a494ef23656c39b2fc60bb10ebe46cac3d62f1472f7f20

### Execução Android

O AVD Android 35 foi criado e reconhecido pelo ADB. O emulador informou ausência de acelerador de hardware. Duas tentativas de emulação por software (com renderização e sem janela) permaneceram offline no ADB, impedindo a instalação e a validação visual do APK. A compilação, a assinatura e os testes do servidor foram concluídos; o teste ponta a ponta em dispositivo Android não foi executado.
