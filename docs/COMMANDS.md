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
|upgrade --overlay|Save and apply trusted local MilkLinux files|Guarda os arquivos anteriores e aplica os do checkout confiável|
|upgrade --overlay --resume|Retry with the same reviewed overlay after an interruption|Retoma com os mesmos arquivos revisados após interrupção|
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

## Development CLI / CLI em desenvolvimento

[Walkthrough / Tutorial](NEXT.md) · [Android API](BRIDGE.md) · [Packaging / Pacotes](PACKAGING.md). Put global options before the subcommand. Coloque opções globais antes do comando. Use `milk help COMMAND` for exact argument order.

|Syntax / Sintaxe|English|Português|
|---|---|---|
|--verbose, --json, --dry-run|Diagnostic header, structured result or parsing only. Dry run does not resolve dependencies.|Cabeçalho, resultado estruturado ou apenas análise dos argumentos. Não calcula dependências na simulação.|
|menu, completion bash/zsh/fish|Interactive commands and shell scripts for command names|Menu e scripts de completions dos nomes de comandos|
|link [--bin DIR]|Create an optional non-overwriting command link in Termux|Cria atalho opcional sem substituir comando existente|
|install --build, --offline, --interactive, --non-interactive, --password|Local build or offline minimal install, questions and TTY password|Construção local ou mínima offline, perguntas e senha no terminal|
|install --catalog FILE --trust FILE --channel beta --version V|Use a signed channel manifest, no public channel yet|Manifesto de canal assinado, sem canal público ativo|
|sessions, logs --lines N|Live controller leases and Pacman log tail|Sessões ativas e fim do log Pacman|
|user list/default/sudo/unsudo, user add NAME --password|Inspect, change default, grant or revoke managed sudo after setting password|Consultar, selecionar padrão, conceder ou revogar sudo gerenciado após criar senha|
|group list/add/remove/join/leave GROUP [USER]|Manage non-system groups|Gerenciar grupos comuns|
|store, package|Actions search, categories, info, size, dependencies, installed, history, repos, check, update. Install/remove require --yes.|Consulta, categorias, informações, tamanho, dependências, instalados, histórico, repositórios e atualização. Instalar/remover exige --yes.|
|repo show/enable/disable [CHANNEL URL]|Select a signed HTTPS channel|Escolher canal HTTPS assinado|
|auto-update daily/off/status|Opt-in full upgrade at login after 24 h|Atualização integral opcional no login após 24 h|
|desktop install/check/logs/stop/password, desktop ENV [--backend x11/vnc]|Openbox, xfce, lxqt, mate, icewm, fluxbox, i3|Ambientes modulares, logs, senha VNC e encerramento|
|appearance --theme MilkDark --layout br --screen phone --pointer right|Theme, keyboard, scale and pointer preferences|Preferências de tema, teclado, escala e ponteiro|
|control, store gui|Host-side Tk on Termux:X11|Central Tk do host no Termux:X11|
|gpu info/check/set/bench/vulkan [BACKEND]|Inspect, probe, select or test a Mesa driver|Ver, testar ou selecionar Mesa|
|audio devices/test/select/volume/play|List outputs, silent PCM, select, volume 0–100 or guest audio file|Saídas, PCM silencioso, seleção, volume ou arquivo no convidado|
|dev PROFILE --check/--new NAME/--project NAME --task TASK|Probe packages, generate projects or run explicit tasks|Validar pacotes, criar projetos e executar tarefas|
|service list/start/stop/status/restart/logs/enable/disable/health NAME|Manage foreground programs. watch is the internal supervisor.|Processos em primeiro plano. watch é o supervisor interno.|
|android ACTION [VALUE] [--pipe ARGV]|One explicit bridge operation|Operação única na ponte|
|files status/mount/unmount/import/export/usage|Per-instance shared storage, largest files and space|Pasta compartilhada, maiores arquivos e uso|
|backup --scope full/home/config --estimate --exclude-cache, backup --verify PATH|Plan, copy or check private data|Planejar, copiar ou verificar dados privados|
|snapshot create/list/verify/rollback [ID]|Logical settings only|Apenas preferências do controlador|
|edition list/show/apply NAME, install --edition NAME|Compose profiles over a common base|Combinar perfis em base comum|
|performance [balanced/lightweight/performance/battery-saver]|Build parallelism and thread caps|Paralelismo e limites de threads|
|benchmark --samples N --machine|Host and guest timings in JSON|Tempos de host e convidado em JSON|
|doctor --quick/--full --scope SECTION --report, doctor --fix-dns|Local checks, redacted report or explicit DNS repair|Verificações locais, relatório reduzido ou correção explícita do DNS|

Use `milk extension check FILE` to validate a local manifest and `milk extension run FILE --sha256 HASH` for an explicit invocation. Consulte a [API de extensões locais](EXTENSIONS.md). Use apenas código revisado.
