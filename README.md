# VibeDroid

Painel Android nativo para acompanhar agentes de IA executados em um computador. O aplicativo usa Kotlin e Jetpack Compose, com conexão local por USB, conversas, seleção de modelos, sessões, eventos e franquias quando o provedor publica esses dados.

## Requisitos

- Android 7.0 ou posterior.
- JDK 17, Gradle 8.10.2 e Android SDK 35 para compilar.
- Python 3.11 ou posterior para executar o servidor local.
- ADB e depuração USB ou emulador Android para estabelecer o túnel.

## Compilação e testes

```sh
./gradlew :app:assembleDebug
python -m unittest discover -s bridge -v
```

No Windows, execute `gradlew.bat :app:assembleDebug`.

O APK de depuração é gerado em `app/build/outputs/apk/debug/app-debug.apk`.

## Começar em modo local

Execute os comandos na raiz do projeto:

```sh
python bridge/demo.py --port 4401
adb reverse tcp:4401 tcp:4401
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Abra VibeDroid, informe a porta 4401 e o token apresentado pelo processo Python. O modo demonstração devolve um eco explícito da mensagem, gera sessões e eventos locais e deixa as franquias indisponíveis.

## Conectar ao Antigravity

O servidor oferece integração por ACP com a CLI Antigravity previamente instalada e autenticada:

```sh
python bridge/demo.py --port 4401 --antigravity /caminho/agy --workspace /caminho/workspace --settings /caminho/settings.json
```

Forneça o executável, uma pasta de trabalho isolada e o arquivo de configurações da CLI. O processo usa o sandbox da CLI e recusa pedidos de permissão ACP. A opção de créditos adicionais precisa estar desativada. O aplicativo nunca recebe a configuração de conta da CLI.

O próprio aplicativo também é compatível com um painel local que implemente o contrato HTTP abaixo. Informe o token emitido por esse painel, se compatível.

## Arquitetura

```text
Compose UI -> ViewModel -> HTTP loopback
                              |
                          ADB reverse
                              |
                     servidor local autenticado
                     |                       |
                 Eco local            Antigravity ACP
```

O cliente solicita o estado a cada 1,5 segundo, sem reconectar a sessão ACP a cada consulta. O servidor controla a execução, sessões e os modelos publicados pelo fornecedor. A troca de modelo depende de confirmação do agente.

| Rota | Operação |
|---|---|
| GET /api/state | Estado, modelo, sessão, histórico, eventos e franquias |
| POST /api/send | Corpo JSON com prompt e newSession |
| POST /api/model | Corpo JSON com modelId |

O cabeçalho X-Local-Token contém o token temporário gerado pelo servidor. Não há credenciais incorporadas nas fontes. Redirecionamentos HTTP estão desativados. O Android restringe HTTP sem TLS a 127.0.0.1, e o servidor escuta somente a interface loopback. Os dados do servidor ficam em memória no modo de demonstração e no adaptador ACP fornecido. A CLI pode manter seu próprio histórico.

## Limites

- O aplicativo depende de um servidor local ativo e do túnel USB. Não oferece acesso remoto pela internet.
- Respostas ACP são exibidas ao término da solicitação; eventos e estado são atualizados por consulta periódica.
- As franquias só são exibidas quando retornadas pelo comando de uso do provedor.
- As sessões são mantidas no processo do servidor. Uma nova sessão pode adotar o modelo padrão informado pelo agente.
- O aplicativo não concede autorização para ferramentas solicitadas pelo agente. O servidor rejeita pedidos de permissão ACP.
- O modo de demonstração é um provedor determinístico para validar o fluxo local sem IA ou cobrança.

## Referências técnicas

- [Antigravity CLI — Agent Client Protocol](https://antigravity.google/docs/cli/acp/)
- [Agent Client Protocol — opções de sessão](https://agentclientprotocol.com/protocol/v1/session-config-options)
- [Android — ADB](https://developer.android.com/tools/adb)
