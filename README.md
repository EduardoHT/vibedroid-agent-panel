# Painel de Agentes

Aplicativo Android para acompanhar agentes de IA executados em um computador. O painel reúne conversas, sessões, modelos, eventos de execução e indicadores de franquia disponibilizados pelo provedor.

O aplicativo é identificado como **VibeDroid** no Android. A conexão utiliza um servidor local autenticado e um túnel ADB entre o dispositivo e o computador.

[Baixar versões](https://github.com/EduardoHT/vibedroid-agent-panel/releases) · [Histórico de versões](CHANGELOG.md) · [Relatório de validação](VALIDATION.md)

## Funcionalidades

- Envio de mensagens e acompanhamento das respostas.
- Retomada da sessão atual e criação de novas sessões.
- Seleção entre os modelos retornados pelo agente.
- Histórico de conversas e eventos da sessão.
- Indicadores de franquia quando o provedor publica esses dados.
- Atualização periódica do estado e indicação de indisponibilidade da conexão.
- Servidor de demonstração com resposta de eco e adaptador para Antigravity ACP.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
| --- | --- |
| Kotlin 2.0.21 | Cliente Android, modelos e comunicação HTTP |
| Jetpack Compose e Material 3 | Interface nativa |
| ViewModel e Coroutines | Estado, operações de rede e atualização periódica |
| HttpURLConnection e JSON | Comunicação com o servidor local |
| Python 3.11 ou posterior | Servidor HTTP e adaptador ACP |
| ADB reverse | Túnel entre Android e o computador |
| Agent Client Protocol | Comunicação com a CLI Antigravity |
| unittest | Testes do contrato HTTP |
| Gradle 8.10.2 e Android Gradle Plugin 8.7.3 | Compilação e empacotamento |

O projeto utiliza Compose BOM 2024.12.01, JDK 17 e Android SDK 35.

## Requisitos

- Android 7.0 ou posterior.
- Computador com Python 3.11 ou posterior e ADB.
- Conexão USB com depuração autorizada ou emulador Android inicializado.
- JDK 17 e Android SDK 35 para compilar o aplicativo.
- CLI Antigravity instalada e autenticada para utilizar a integração com o provedor.

O servidor de demonstração utiliza bibliotecas da distribuição padrão do Python.

## Instalação e compilação

O APK de desenvolvimento está disponível na página de versões. Para compilar a partir das fontes:

```sh
git clone https://github.com/EduardoHT/vibedroid-agent-panel.git
cd vibedroid-agent-panel
./gradlew :app:assembleDebug
```

No Windows, utilize `gradlew.bat :app:assembleDebug`. O APK resultante fica em `app/build/outputs/apk/debug/app-debug.apk`.

Com o dispositivo conectado:

```sh
adb devices
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

O identificador do aplicativo é `org.vibedroid.panel`. Os APKs disponibilizados nesta fase utilizam assinatura de desenvolvimento.

## Primeiro uso

Execute o servidor na raiz do projeto:

```sh
python bridge/demo.py --port 4401
```

O processo apresenta um token temporário de acesso. Em outro terminal, estabeleça o túnel:

```sh
adb reverse tcp:4401 tcp:4401
```

Abra **VibeDroid** no Android e informe a porta `4401` e o token apresentado pelo servidor. A porta deve estar entre `1024` e `65535`.

No modo de demonstração, uma mensagem gera uma resposta identificada como **Eco local**. Esse modo permite exercitar o fluxo de sessões, conversas e eventos. Os indicadores de franquia ficam indisponíveis nesse provedor.

O servidor e o túnel precisam permanecer ativos durante o uso. Quando houver mais de um dispositivo conectado, utilize `adb -s SERIAL` para selecionar o dispositivo nos comandos.

## Integração com Antigravity

O adaptador utiliza a CLI previamente instalada e autenticada no computador:

```sh
python bridge/demo.py --port 4401 \
  --antigravity /caminho/agy \
  --workspace /caminho/workspace \
  --settings /caminho/settings.json
```

Substitua os caminhos pelo executável da CLI, por uma pasta de trabalho isolada e pelo arquivo de configurações utilizado pela instalação. Em PowerShell, execute o comando em uma linha ou utilize a continuação de linha própria do shell.

A configuração de créditos adicionais da CLI precisa estar desativada. O adaptador inicia a CLI com sandbox e rejeita solicitações de permissão ACP. As credenciais e a configuração da conta permanecem no computador.

Os modelos e as franquias exibidos dependem das informações retornadas pelo provedor. Uma seleção de modelo só é refletida no estado depois da confirmação da operação pelo agente.

## Arquitetura

```text
Interface Compose
       |
DashboardViewModel
       |
HTTP em 127.0.0.1
       |
Túnel ADB reverse
       |
Servidor local autenticado
       |
Provedor de eco ou Antigravity ACP
```

| Componente | Responsabilidade |
| --- | --- |
| `MainActivity.kt` | Conexão, conversas, modelos, eventos e franquias na interface |
| `DashboardConnection.kt` | Cliente HTTP, interpretação do estado e ViewModel |
| `bridge/demo.py` | Servidor autenticado e provedor de demonstração |
| `bridge/antigravity.py` | Adaptador da CLI por ACP |
| `bridge/test_demo.py` | Testes do contrato HTTP |

O cliente consulta o estado a cada 1,5 segundo. As requisições usam limites de tempo de conexão e leitura, recusam redirecionamentos e limitam o tamanho da resposta a 4 MB. A comunicação ACP é gerenciada pelo servidor.

## Contrato HTTP

As requisições devem incluir o cabeçalho `X-Local-Token` com o token temporário apresentado pelo servidor.

| Método e rota | Operação | Corpo |
| --- | --- | --- |
| `GET /api/state` | Consulta estado, modelos, sessão, conversas, eventos e franquias | Sem corpo |
| `POST /api/send` | Envia uma mensagem | JSON com `prompt` e `newSession` |
| `POST /api/model` | Solicita a troca de modelo | JSON com `modelId` |

O aplicativo utiliza o endereço `127.0.0.1` no Android. O túnel ADB encaminha a porta para o servidor do computador.

## Dados e segurança

O servidor escuta a interface loopback e valida o token de acesso. A configuração de rede Android limita a exceção de HTTP sem TLS ao endereço `127.0.0.1`. A autorização de depuração USB é controlada pelo Android.

O servidor de demonstração e o adaptador mantêm as sessões e as conversas na memória do processo. Encerrar o servidor elimina esse estado. A CLI do provedor pode manter histórico próprio.

## Testes e validação

```sh
python -m unittest discover -s bridge -v
./gradlew :app:assembleDebug
```

Os testes do servidor cobrem autenticação de leitura e escrita, validação de mensagens e modelos, envio, histórico e controle de sessões.

O relatório registra seis testes aprovados, uma verificação de integração ACP e a compilação e assinatura do APK. A execução ponta a ponta do aplicativo em Android permanece sem validação.

## Diagnóstico de conexão

| Sintoma | Verificação |
| --- | --- |
| Dispositivo ausente no ADB | Confira a conexão USB, a autorização de depuração e `adb devices` |
| Conexão indisponível | Confira se o servidor está ativo e se o túnel usa a mesma porta |
| Acesso negado | Confira o token apresentado pelo processo atual do servidor |
| Modelos ou franquias ausentes | Confira se o provedor retorna esses campos |
| Sessão indisponível após encerrar o servidor | Inicie uma nova sessão após reconectar |

## Escopo da versão

A versão 0.1.1 depende do servidor local e do túnel ADB. As respostas ACP são apresentadas ao término da solicitação, enquanto eventos e estado usam atualização periódica. O adaptador fornecido rejeita pedidos de permissão para ferramentas. A disponibilidade de modelos e franquias varia conforme o provedor e o plano utilizado.

## Referências técnicas

- [Antigravity CLI e Agent Client Protocol](https://antigravity.google/docs/cli/acp/)
- [Agent Client Protocol e opções de sessão](https://agentclientprotocol.com/protocol/v1/session-config-options)
- [Android Debug Bridge](https://developer.android.com/tools/adb)
