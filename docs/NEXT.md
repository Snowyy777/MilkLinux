# Development branch / Versão em desenvolvimento

The [published alpha](https://github.com/Snowyy777/MilkLinux/releases/tag/v0.1.0-alpha) stays on its tag. This page covers the newer checkout. A alfa pública continua na tag. Os comandos abaixo são da versão em desenvolvimento.

## Start / Comece aqui

On a **new device** with recent ARM64 Termux, reserve 3 GiB or more. Work in the app home. Para um **aparelho novo**, use o diretório privado do Termux ARM64 e pelo menos 3 GiB livres.

```sh
pkg install git python proot curl gpgv tar gzip
git clone https://github.com/Snowyy777/MilkLinux.git
cd MilkLinux
./milk install
./milk login --name full
```

A fresh checkout builds and checks the image automatically if absent. Use `--build` to request a new build for a new installation. A bare retry on an older installation reports its actual version and login command. It does not migrate it. Use `--non-interactive` for scripts or `--interactive` to choose an instance, user, profile and optional password. The source builder caches signed inputs. Retry the same command after a download interruption. Select only one installer per checkout during a build. A failed signature is a stop condition. For a prepared local image and dist/SHA256SUMS, use `./milk install --offline --name lab`. Only minimal installs work fully offline. A local file from elsewhere needs an independently authenticated `--sha256`. Passwords require a terminal and are never accepted on argv.

Em uma pasta nova, o instalador constrói e verifica a imagem automaticamente se ela faltar. Use `--build` para solicitar outra construção para uma instalação nova. Repetir o comando simples em uma instalação anterior informa a versão e o comando de entrada, sem migrá-la. Para scripts use `--non-interactive`. Com `--interactive` escolha instância, conta, perfil e senha opcional. A construção reaproveita entradas verificadas. Em falha de rede, repita o comando. Evite duas construções simultâneas. Pare se falhar a assinatura. Para instalação mínima offline, deixe a imagem e o SHA256SUMS local em dist/ e execute `./milk install --offline --name lab`. Arquivo externo exige `--sha256` autenticado por outro canal. A senha exige TTY.

Already installed / Instalações existentes

```sh
./milk list
./milk doctor --full --report
./milk login --name full
```

No migration is automatic. Close sessions and services before writes. To migrate a reviewed checkout, first make a private `./milk backup --name full` and a `./milk snapshot create --name full`. Run `./milk config migrate --name full` then `./milk upgrade --overlay --name full` only after reviewing the files in core/overlay.py. This reapplies tracked defaults and changes guest branding. It leaves packages to Pacman. Use `./milk upgrade --resume` only after investigating a failed update. The daily update policy waits 24 hours after opt-in or success, then runs at login. Disable it if offline. Long-running services hold a shared lock. Stop them before an update.

Não há migração automática. Encerre sessões e serviços antes de alterar dados. Faça backup privado e snapshot de configuração. Revise core/overlay.py antes de usar os comandos acima de migração e atualização de identidade. A sobreposição regrava os padrões indicados e o Pacman gerencia os pacotes. Investigue o log antes de retomar uma atualização. A política diária executa uma atualização no login após 24 horas da ativação ou do último sucesso. Desative-a offline. Pare serviços antes de atualizar.

### Interrupted migration / Migração interrompida

Run `./milk doctor --name full --scope packages` to distinguish an unfinished Pacman transaction from an overlay migration. Review the pending record and the original checkout. For an interrupted **overlay** only, run `./milk upgrade --overlay --resume --name full` with the original files. MilkLinux saves pre-change files under `/var/lib/milk/<timestamp>/` inside the guest and preserves partial files in a separate retry directory. Inspect `./milk history --name full` afterwards. This is a forward retry. It cannot undo Pacman operations.

Use o Doctor acima para distinguir uma transação do Pacman de uma migração dos arquivos do MilkLinux. Revise o registro pendente e os arquivos do checkout. Retome a **sobreposição** com o comando acima e os mesmos arquivos originais. As cópias dos arquivos anteriores e dos parciais ficam em subpastas distintas em `/var/lib/milk/`. Confira o histórico ao terminar. A retomada conclui a operação e não reverte alterações do Pacman.

## Desktop, Store and audio / Desktop, loja e áudio

Install both components of [Termux:X11](https://github.com/termux/termux-x11). The dashboard requires Tk in the Termux Python environment. Run from separate Termux tabs for an active session and control commands. Instale as duas partes do Termux:X11. A central exige Tk no Python do Termux. Use abas separadas para sessão e gerenciamento.

```sh
./milk desktop install openbox
./milk appearance --theme MilkDark --screen phone --layout br
./milk desktop openbox
# another tab / outra aba
./milk desktop check
./milk desktop logs
./milk desktop stop
./milk control
./milk store gui
```

Use Super+Enter for a terminal and Super+Space for the menu. Right-click the desktop to end the session. Optional panel via `./milk profile apply panel`. Other environments are opt-in and untested. Use `./milk desktop install openbox --backend vnc`, `./milk desktop password` then `./milk desktop openbox --backend vnc` to try loopback VNC. Viewer port is 5900 + display number. VNC authentication has limitations. Never forward it. Use `./milk config set resolution 1280x720` and `./milk config set dpi 120`. The X server must support the selected mode. Qt uses Fusion and scale, GTK3 has custom colors. Some applications ignore system themes.

Super+Enter abre o terminal e Super+Espaço abre o menu. Clique direito para sair. O perfil panel adiciona tint2. Para VNC experimental use a sequência acima e conecte o cliente local à porta 5900 mais o número do display. Não encaminhe a porta. Ajuste resolução e DPI conforme os modos do servidor. O Qt recebe Fusion e escala, GTK3 usa cores próprias. Outros ambientes, atalhos físicos e ponteiro requerem validação adicional.

For audio, install Termux pulseaudio and the guest audio profile. Run `./milk audio test`, then `./milk config set audio pulse` before the desktop. Volume and device selection target a running private server. The multimedia profile adds mpv. Use only locally permitted media and codecs. No microphone module is requested. No PipeWire or direct hardware guarantee. Install the graphics profile before `./milk gpu check llvmpipe`. No implicit GPU passthrough. See [device results](COMPATIBILITY.md).

Para áudio, instale pulseaudio no Termux e o perfil audio no convidado. Teste e ative conforme acima. Volume e seleção de saída exigem servidor privado ativo. O perfil multimedia inclui mpv. Respeite as licenças de mídia e codecs. Não há captura de microfone configurada nem garantia de PipeWire ou hardware físico. Instale o perfil graphics para os testes Mesa.

## Development and services / Desenvolvimento e serviços

```sh
./milk dev python --apply
./milk dev python --new demo --task venv
./milk dev python --project demo --task test
./milk service start python
./milk service health python
./milk service logs python
./milk service stop python
```

Templates are local files. Test and format tasks execute code in the selected home. Only run trusted projects. Use the lint profile for Python or Bash checks. The Android profile provides JVM build tools only. The Python and files services serve /srv/milk/public on 8080 and 8081. Never place credentials or symlinks there. Review configs/services.json. Install the displayed package before starting. PostgreSQL needs initdb under /srv/milk/postgres. MariaDB needs initialized tables in /srv/milk/mysql. The supervisor does not provision authentication. Never use empty passwords. Android can stop processes even if autostart is enabled. Each watchdog tries up to three launches. A TCP probe does not check application credentials or query correctness.

Templates são locais. Teste e formatação executam o código do projeto no home. Use projetos confiáveis e o perfil lint para verificações. O perfil Android traz ferramentas JVM, sem SDK. Python e files servem /srv/milk/public nas portas 8080 e 8081. Evite dados privados e links. Confira configs/services.json. Instale antes o pacote indicado. Inicialize bancos separadamente nos diretórios acima e configure autenticação. O supervisor tenta no máximo três inicializações. A verificação TCP não valida consultas. O Android pode encerrar processos em segundo plano.

## Storage / Armazenamento

Grant Android storage access independently, then select an existing subdirectory, e.g. `./milk files mount Download/Milk`. New shells see /mnt/shared. This is read/write. Use `./milk files import sample.txt`, `./milk files export project/result.txt --to result.txt`, then `./milk files unmount`. Both copies reject links and occupied destinations. Do not share private archives. `backup --scope config` includes guest /etc with secrets. A snapshot stores host settings only. Full restore requires a new name, the private archive and its SHA-256. It does not restore host preferences. Local integrity checks do not authenticate third-party archives.

Conceda acesso pelo Android separadamente. Escolha uma subpasta existente. Novos shells verão /mnt/shared com leitura e escrita. Importação e exportação recusam links e destinos ocupados. Desmonte ao terminar. Não compartilhe arquivos privados. A cópia de configuração inclui /etc e segredos, o snapshot cobre apenas preferências do host. Para restaurar uma cópia completa, escolha uma nova instância e confirme o SHA-256. As preferências do host ficam separadas. Uma soma local não autentica cópias de terceiros.
