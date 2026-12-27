# Android bridge and Manager / Ponte Android e Manager

The Termux host invokes one known executable with argument arrays. A guest can consume one authorized result via stdin. There is no shell server, persistent shared secret or automatic polling. The command is initiated in Termux. Install matching [Termux:API](https://github.com/termux/termux-api) and termux-api tools only for features you want. `status` checks executable presence without reading personal values. A missing permission or timeout is an error.

O host chama um executável conhecido por operação. O convidado recebe um único resultado autorizado pela entrada padrão. Não há servidor de shell ou consulta contínua. Inicie a operação pelo Termux. Instale aplicativo Termux:API e ferramentas compatíveis apenas para as funções desejadas. status verifica os executáveis sem ler dados privados. Recusa de permissão ou timeout resulta em erro.

```sh
./milk android status
./milk android device --pipe python -c 'import json,sys; print(json.load(sys.stdin)["ro.product.cpu.abi"])'
```

|Action|Contract / Contrato|
|---|---|
|device|JSON with SoC, ABI and API only / apenas SoC, ABI e API|
|battery, network|Termux JSON including charging or Wi-Fi status / bateria, carregamento ou Wi-Fi|
|sensors|List available sensors / lista os sensores|
|paste, copy TEXT|Clipboard read or explicit write / leitura ou escrita da área de transferência|
|pick PATH, share PATH|New guest home file or explicit Android share dialog / seleção ou compartilhamento via Android|
|notify TEXT, vibrate, url URL|One notification, short vibration or HTTPS URL / uma notificação, vibração curta ou endereço HTTPS|

The `--pipe` option accepts guest argv after a read action. Text and URLs supplied on the command line may remain in shell history. Do not use secrets. A opção --pipe recebe o comando convidado após uma operação de leitura. Textos e URLs podem ficar no histórico. Não passe segredos.

## Manager

Use JDK 17, Gradle 8.9, Android SDK 35 and `gradle -p android :app:testDebugUnitTest :app:assembleDebug :app:lintDebug`. The [official command intent](https://github.com/termux/termux-app/wiki/RUN_COMMAND-Intent) requires a broad RUN_COMMAND grant and Termux external-app access. The manager never edits that setting. Only enable it for independently verified builds. The Activity ignores incoming command text and sends fixed actions to an explicit Termux component. Install the checkout in ~/MilkLinux. Interactive actions and logs open in Termux. No automatic notification background task. CI builds and checks the APK without uploading it.

Use as versões e o comando acima. A permissão RUN_COMMAND concede acesso amplo e depende da configuração de aplicativos externos no Termux. A Activity não modifica essa opção nem aceita comandos de aplicativos externos. Autorize apenas versões verificadas. O checkout deve estar em ~/MilkLinux. Sessões interativas e logs abrem no Termux. Não há notificações automáticas. O CI testa a compilação sem enviar o APK.

### Query results / Resultados

Use Termux 0.109 or later for [command results](https://github.com/termux/termux-app/wiki/RUN_COMMAND-Intent). Tap Instances and select an existing installation. The Manager shows short answers to system, sessions, diagnostics, profiles, integration and update policy queries. It accepts one outstanding request via a one-shot explicit PendingIntent sent to a private receiver. Results are limited to 8192 characters. Only validated instance names can populate the selector. Starting another request, leaving the Activity permanently or a 30-second timeout invalidates the callback. This does not terminate a running command. On rotation, request the result again. A missing response does not mean success.

Use Termux 0.109 ou superior. Toque em Instâncias e escolha o ambiente. Consultas de sistema, sessões, diagnóstico, perfis, integração e política de atualização exibem até 8192 caracteres no aplicativo. O receptor privado aceita uma resposta por solicitação, sem gravá-la em disco. Nova consulta, encerramento da tela ou 30 segundos invalidam a resposta pendente, sem encerrar o processo do Termux. Após girar a tela, consulte novamente. A falta de resposta não confirma sucesso. O programa não instala o APK, concede permissões ou modifica as preferências do Termux automaticamente.
