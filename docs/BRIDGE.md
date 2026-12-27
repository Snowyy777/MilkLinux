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

Use JDK 17, Gradle 8.9, Android SDK 35 and `gradle -p android :app:assembleDebug :app:lintDebug`. The [official command intent](https://github.com/termux/termux-app/wiki/RUN_COMMAND-Intent) requires a broad RUN_COMMAND grant and Termux external-app access. The manager never edits that setting. Only enable it for independently verified builds. The Activity ignores incoming command text and sends fixed actions to an explicit Termux component. Install the checkout in ~/MilkLinux. Output opens in Termux. No automatic notification background task. CI builds and checks the APK without uploading it.

Use as versões e o comando acima. A permissão RUN_COMMAND concede acesso amplo e depende da configuração de aplicativos externos no Termux. A Activity não modifica essa opção nem aceita comandos de aplicativos externos. Autorize apenas versões verificadas. O checkout deve estar em ~/MilkLinux. Resultados aparecem no Termux. Não há notificações automáticas. O CI testa a compilação sem enviar o APK.
