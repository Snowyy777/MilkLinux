# Command reference / Comandos

Run `./milk` from Termux at the project root. Use `--help` on each subcommand. Inside interactive Bash only `milk info`, `milk version` and `milk logout` are guest shortcuts. Run Pacman itself only inside Linux. The controller performs package changes as simulated root.

Use `./milk` no Termux na raiz do projeto. Cada subcomando aceita `--help`. No Bash interativo, os atalhos são `milk info`, `milk version` e `milk logout`. O Pacman roda no convidado. A CLI usa root simulado para alterações.

| Termux | English | Português |
|---|---|---|
|help, version, info|CLI reference, version, host summary|Ajuda, versão e arquitetura|
|install [--name NAME] [--user USER] [--profile minimal]|Verify dist/SHA256SUMS and install the ARM64 image|Confere dist/SHA256SUMS e instala a imagem ARM64|
|list|List installations and the default|Lista as instâncias e a padrão|
|login, shell [--name NAME] [-u USER]|Open foreground login shell|Abre Bash interativo|
|run [--name NAME] [-u USER] [--] COMMAND ARGS|Run exact argv and propagate status|Executa argumentos literais e preserva retorno|
|doctor [--network]|Probe locally or add DNS, TCP and mirror checks|Diagnóstico, rede opcional|
|user add NAME|Create account, home and primary group|Cria conta, home e grupo primário|
|user passwd NAME|Use passwd on a terminal|Define senha no TTY com passwd|
|user groups NAME GROUPS|Append comma-separated supplementary groups|Acrescenta grupos separados por vírgulas|
|user remove NAME|Remove a non-default account, retain home|Remove conta secundária e mantém home|
|config show, set KEY VALUE, migrate|Inspect, validate, persist migration|Consulta, valida e grava migração|
|profile list, show NAME, apply NAME|Inspect or install with full upgrade|Mostra ou instala com atualização integral|
|dev NAME [--apply]|Show recipe or install profile|Mostra exemplo ou aplica perfil|
|keys|Initialize or populate the ARM keyring|Inicializa ou popula o chaveiro ARM|
|update, upgrade|Full noninteractive Pacman upgrade|Atualização integral sem perguntas|
|upgrade --resume|Retry interrupted transaction after review|Repete após revisar interrupção|
|upgrade --overlay|Apply trusted local MilkLinux files|Reaplica arquivos do checkout confiável|
|history|Show completed host-managed updates|Lista alterações concluídas pela CLI|
|desktop check, openbox, xfce, lxqt|Probe or launch X11|Testa ou inicia X11|
|clean [--apply]|Count cache or delete cached packages|Mede cache ou remove pacotes em cache|
|backup, restore IMAGE --sha256 HASH|Private archive, restore to absent tree|Arquivo privado e destino ausente|
|uninstall --deactivate|Retain data under .local|Desativa preservando os dados|

Use --name after the subcommand to choose the installation. For run, put it before the program name. The default is full when present, otherwise original. See [installation](INSTALLATION.md).

Use --name após o subcomando para escolher a instalação. No run, coloque a opção antes do programa. A padrão é full se instalada, senão original.

## Configuration / Configuração

Defaults in configs/default.json. Overrides in .local/instances/NAME/config.json (.local/config.json for original) are JSON, never evaluated as shell. Schema 1 uses tz, migrated to timezone in schema 2. Run `./milk config migrate` to persist. Save a private copy before manually editing. Restore individual defaults with set. Locale and timezone changes take effect at the next session. DNS rewrites the guest resolv.conf. Keep custom values before changing it.

Padrões em configs/default.json. Alterações em .local/instances/NOME/config.json ou .local/config.json para original. A versão 1 usa tz, convertido para timezone na versão 2. Grave com `./milk config migrate`. Guarde cópia privada antes de editar. Use set com o valor padrão para reverter. Locale e fuso valem na sessão seguinte. DNS regrava resolv.conf, portanto preserve configurações personalizadas antes.

|Key|Values / Valores|
|---|---|
|user|auto (UID 1000), root or existing Bash user / conta existente|
|locale|auto, C, C.UTF-8|
|timezone|UTC, America/Sao_Paulo or installed tzdata entry / fuso instalado|
|dns|termux or 1–3 comma-separated IPs / IPs separados por vírgula|
|display|:0 through :99 / local|
|resolution|1280x720 or another supported mode / modo disponível|
|dpi|72–400|
|audio|off, pulse|

```sh
./milk config set timezone America/Sao_Paulo
./milk run bash -c 'printf "%s\n" "$TZ"'
./milk config set timezone UTC
```
