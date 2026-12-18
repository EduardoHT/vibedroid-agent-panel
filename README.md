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

## Avaliação independente

O painel não funciona como um agente autônomo no telefone. O avaliador executa o servidor incluído neste repositório no próprio computador. O modo Eco local dispensa conta, credenciais e instalação de uma CLI de IA. A integração Antigravity é opcional e exige a instalação e autenticação do próprio avaliador.

Nenhum caminho, token, banco de dados ou serviço privado do autor é necessário. As ferramentas de desenvolvimento são instaladas pelo avaliador; as dependências Gradle são baixadas de repositórios públicos na primeira compilação. O uso das funcionalidades Android ainda requer validação em dispositivo ou emulador, conforme [VALIDATION.md](VALIDATION.md).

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

### Instalar o APK publicado, sem compilar

1. Na [release 0.1.1](https://github.com/EduardoHT/vibedroid-agent-panel/releases/tag/v0.1.1), abra **Assets** e baixe `painel-agentes-0.1.1-debug.apk`.
2. No Android compatível, abra o arquivo e autorize a instalação por essa origem quando o sistema solicitar. Alternativamente, use o ADB do Android SDK Platform-Tools, com depuração USB autorizada:

```sh
adb devices
adb install -r "painel-agentes-0.1.1-debug.apk"
```

Execute o comando na pasta do download e confira que o dispositivo aparece como `device`, não `unauthorized`. Depois abra **VibeDroid** na lista de aplicativos. O arquivo `SHA256SUMS.txt` da release permite conferir a integridade do download.

Se aparecer `INSTALL_FAILED_UPDATE_INCOMPATIBLE`, existe uma instalação assinada com outra chave, como um build feito por outra pessoa. Use outro dispositivo/perfil ou remova a instalação anterior antes de instalar; a remoção apaga os dados locais. `-r` não permite trocar a chave de assinatura.

### Preparar a compilação a partir das fontes

Instale Git, JDK 17 e as ferramentas Android. No SDK Manager do Android Studio, instale **Android SDK Platform 35**, **Android SDK Build-Tools 35.0.0** e **Android SDK Platform-Tools** e aceite as licenças apresentadas. Consulte o [SDK Manager oficial](https://developer.android.com/studio/intro/update#sdk-manager).

Configure `JAVA_HOME` para o JDK 17. Configure `ANDROID_HOME` para a pasta do SDK e adicione `platform-tools` ao `PATH` se usar ADB no terminal. Como alternativa à variável do SDK, crie `local.properties` na raiz do clone com `sdk.dir=/caminho/do/seu/sdk`; no Windows, prefira barras `/`, por exemplo `sdk.dir=D:/Android/Sdk`. Esse arquivo é específico de cada ambiente e não é distribuído.

No PowerShell, execute `java -version`, confirme a versão 17 e invoque o wrapper com `./gradlew.bat` (ou `.\gradlew.bat`). No Linux/macOS, use `./gradlew`; se extrair um ZIP e perder a permissão de execução, use `chmod +x gradlew`. É necessário acesso à internet para baixar a distribuição Gradle e as dependências na primeira execução; não é necessário instalar Gradle separadamente.

O APK de desenvolvimento está disponível na página de versões. Para compilar a partir das fontes:

```sh
git clone https://github.com/EduardoHT/vibedroid-agent-panel.git
cd vibedroid-agent-panel
./gradlew :app:assembleDebug
```

No PowerShell, utilize `.\gradlew.bat :app:assembleDebug`. O APK resultante fica em `app/build/outputs/apk/debug/app-debug.apk`.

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

### Verificação da demonstração

Use Python 3.11 ou posterior: confirme com `python --version`. No macOS/Linux, o executável pode ser `python3`; no Windows, `py -3.11`. Substitua `python` nos comandos se necessário. Nenhum `pip install` é necessário.

1. Mantenha `python bridge/demo.py --port 4401` aberto e copie o token mostrado por esse processo.
2. Execute `adb reverse tcp:4401 tcp:4401` e confira o encaminhamento com `adb reverse --list`.
3. Abra o aplicativo, preencha porta e token e toque em **Conectar**. O estado esperado é **Painel atualizado**, com o modelo **Eco local**.
4. Na aba **Conversa**, envie `teste de avaliação`. O resultado esperado é `Eco local: teste de avaliação` e estado **Concluído**.
5. Confira os registros em **Eventos**. Marque **Nova sessão** e envie outra mensagem: o identificador da sessão deve mudar. O histórico permanece na memória do processo, sem separação em listas por sessão.
6. Em **Franquias**, o modo de demonstração deve indicar indisponibilidade. Ele não simula créditos nem respostas de um modelo de IA.
7. Encerre o servidor com Ctrl+C: o aplicativo deve indicar indisponibilidade. Reiniciar gera outro token e apaga o histórico; desconecte e informe o token novo para reconectar.

O roteiro é uma orientação para avaliação manual. A execução completa no Android ainda não foi validada. Para encerrar o túnel, use `adb reverse --remove tcp:4401`.

## Integração com Antigravity (opcional)

Essa integração depende de software e conta do provedor, além do conteúdo deste repositório. O modo Eco local é o caminho independente para avaliar o painel. A disponibilidade da CLI, autenticação, modelos, limites e compatibilidade ACP deve ser confirmada na instalação do avaliador.


O adaptador utiliza a CLI previamente instalada e autenticada no computador:

```sh
python bridge/demo.py --port 4401 \
  --antigravity /caminho/agy \
  --workspace /caminho/workspace \
  --settings /caminho/settings.json
```

Instale e autentique a CLI seguindo o [guia oficial](https://antigravity.google/docs/getting-started/). Antes de iniciar o adaptador, confira `agy --help` e o suporte a `acp --stdio --sandbox` na versão instalada. Use o arquivo JSON real de configurações da sua instalação; o adaptador lê a chave `useG1Credits` e recusa valor diferente de `false`. Não use arquivos ou credenciais de outra pessoa.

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
