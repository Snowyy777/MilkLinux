# Compatibility / Compatibilidade

| Component | Evidence / Evidência |
|---|---|
|Android API 35, aarch64, 4 KiB|Real Termux shell, network and temporary image tests / sessão, rede e imagem testadas|
|Other Android versions, 16 KiB pages|Unverified / sem validação|
|ARMv7, x86, x86_64|No native image / sem imagem nativa|
|Ubuntu ARM64|Native image built and checked in CI / imagem construída e verificada em CI nativa|
|Termux:X11|Openbox confirmed by EWMH on API 35 / Openbox identificado por EWMH na API 35|

PRoot translates paths and simulates uid/gid using tracing. Android can restrict ptrace, /proc, netlink, seccomp and background processes. Supplementary groups in /etc/group do not grant Android permissions. Android supplies the kernel. Docker hosting and systemd boot are unsupported. Use foreground programs or the opt-in [Milk service supervisor](NEXT.md). Large package operations and many small files incur overhead. Avoid Android shared storage. Database durability depends on free space and process survival.

O PRoot traduz caminhos e simula identidades. Android pode limitar ptrace, /proc, netlink, seccomp e processos em segundo plano. Grupos Linux não concedem permissões Android. O kernel é do Android. Não há boot com systemd nem suporte a Docker como host. Use programas em primeiro plano ou o [supervisor opcional](NEXT.md). Operações com muitos arquivos são custosas. Verifique espaço antes de compilar ou atualizar.

The guest shares the host's /proc. If a guest UID matches an active host process, userdel can refuse removal. Avoid forced deletion. The CI test uses a separate account in its disposable tree to avoid this collision.

O convidado compartilha /proc com o host. Se o UID coincidir com o de um processo ativo no host, userdel pode recusar a remoção. Evite remoção forçada. O teste de CI reserva o UID em uma conta separada na árvore descartável quando necessário.

## X11

Install both the [Termux:X11 Android app and companion command](https://github.com/termux/termux-x11). Close active shells before installing the chosen profile. Use the following example in Termux. Choose xfce or lxqt for both commands to try those desktops. Open the Android X11 app. Exit through the window manager or Ctrl-C. The controller stops only the server process it started. Reuse an existing server by choosing the matching display. Run desktop check against an active server. Connect a keyboard and mouse using Android, configure pointer and touch translation in the app.

Instale o aplicativo e o comando do Termux:X11. Feche shells antes de aplicar um perfil. Abra o aplicativo Android. Para XFCE ou LXQt use xfce ou lxqt nos dois comandos de perfil e sessão. Saia pelo menu ou Ctrl-C. Um servidor existente é preservado. Escolha o display correspondente e use desktop check com servidor ativo. Configure teclado, mouse e toque no Android e no aplicativo.

```sh
./milk desktop install openbox
./milk config set dpi 120
./milk config set resolution 1280x720
./milk desktop openbox
```

The launcher binds the X11 socket directory only. Unsupported modes fall back with a warning. Openbox requests the original wallpaper. Other desktops may use their own settings. Optional audio needs the audio profile and Termux PulseAudio. The launcher binds the private socket at /tmp/milk-pulse inside the guest. Enable with `./milk config set audio pulse`. Disable with off. No TCP audio server. Software rendering is the baseline. VirGL/Turnip require compatible device drivers, Mesa and separate device-specific validation.

Apenas o diretório dos sockets X11 é compartilhado para vídeo. Modo indisponível gera aviso. Openbox solicita o papel de parede original. Outros ambientes podem manter ajustes próprios. O áudio opcional usa o perfil audio e PulseAudio no Termux. A sessão mapeia o socket privado em /tmp/milk-pulse no convidado. Selecione pulse ou off. Não há servidor de áudio TCP. Aceleração VirGL ou Turnip depende de drivers e Mesa compatíveis e exige teste específico.

## Observed application matrix / Matriz de aplicações

Scope is one ARM64 Termux device and a disposable installation. Working covers the operation shown. A classificação vale apenas para a operação observada em um aparelho.

|Application|Status|Probe / Evidência|
|---|---|---|
|Bash 5.3.20, Pacman 7.1|Working|Login, package operations and local database check / login, pacotes e banco|
|passwd, sudo|Working|PTY prompts, password-required rule checked by visudo, sudo id -u returned simulated 0, rule revoked / senha, validação, UID simulado e revogação|
|Python 3.14.10, SQLite|Working|Template launch and in-memory SQL returned 42 / template e SQL em memória|
|GNU as, ld|Working|AArch64 program assembled, linked and run / programa montado e executado|
|Nano 9.4|Partially working|Install, version, removal only / instalação, versão e remoção|
|Openbox, Termux:X11|Working|1280×1024, X11 query, EWMH and stop / identificação X11 e encerramento|
|Control Center, Store|Working|Tk in Portuguese on Termux:X11, system info and Pacman search for Bash / central e loja em português, informações e busca real por Bash|
|tint2|Partially working|Panel loaded, socket error logged / painel carregou com erro de socket|
|Mesa GLX llvmpipe|Working|Software OpenGL, two glxgears samples / OpenGL por software|
|PulseAudio|Partially working|Silent PCM accepted, D-Bus warnings / PCM silencioso aceito, avisos de D-Bus|
|Manager Android|Partially working|Debug build and lint on CI only / compilação e lint, sem teste no aparelho|
|VNC, XFCE, LXQt, MATE, IceWM, i3, Fluxbox|Not tested|Optional / opcionais|
|Firefox, Chromium, LibreOffice, mpv, GCC, Clang, VSCodium, code-server|Not tested|No runtime claim / sem validação de execução|
|systemd PID 1|Unsupported|Android kernel and PRoot. Use foreground services / serviços em primeiro plano|

The Android supervisor can terminate background processes. The graphical probe does not establish touch, TV, physical input, 3D hardware or audio compatibility. A sonda gráfica não comprova entrada física, toque, TV, aceleração ou reprodução audível.

## Architecture gates / Critérios por arquitetura

- **aarch64** is the sole native target. The repository URL, package lock, ELF loader and assembly example are specific to ARM64. Only one 4 KiB Android device was exercised. A única arquitetura nativa é ARM64. Um dispositivo foi validado.
- **ARMv7** requires separate [upstream platform](https://archlinuxarm.org/platforms) selection, userspace ABI, lock, loader, signature and 32-bit device tests. A 64-bit-only Android device cannot validate it. Exige ABI de 32 bits, pacotes e aparelho próprios.
- **x86_64** needs another upstream source and trust root. The x86_64 Actions runner tests host logic only. A execução de CI convencional não valida um rootfs x86.
- [Box64](https://github.com/ptitSeb/box64) translates x86_64 applications on compatible hosts. This would be a separate opt-in runtime. Validate library wrappers, memory page size, dynamic translation under Android and PRoot, and per-application licenses before packaging. Não distribuído ou testado. Emulação não significa suporte nativo.
