# Compatibility / Compatibilidade

| Component | Evidence / Evidência |
|---|---|
|Android API 35, aarch64, 4 KiB|Real Termux shell, network and temporary image tests / sessão, rede e imagem testadas|
|Other Android versions, 16 KiB pages|Unverified / sem validação|
|ARMv7, x86, x86_64|No native image / sem imagem nativa|
|Ubuntu ARM64|Workflow prepared, unrun / CI preparada, sem execução|
|Termux:X11, PulseAudio, GPU|Integration code only / integração sem teste visual|

PRoot translates paths and simulates uid/gid using tracing. Android can restrict ptrace, /proc, netlink, seccomp and background processes. Supplementary groups in /etc/group do not grant Android permissions. There is no kernel replacement, daemon supervisor, Docker host or service manager. Use foreground programs. Large package operations and many small files incur overhead. Avoid Android shared storage. Database durability depends on free space and process survival.

O PRoot traduz caminhos e simula identidades. Android pode limitar ptrace, /proc, netlink, seccomp e processos em segundo plano. Grupos Linux não concedem permissões Android. Não há troca de kernel, Docker como host nem gerenciador de serviços. Use programas em primeiro plano. Operações com muitos arquivos são custosas. Verifique espaço antes de compilar ou atualizar.

## X11

Install both the [Termux:X11 Android app and companion command](https://github.com/termux/termux-x11). Close active shells before installing the chosen profile. Use the following example in Termux. Choose xfce or lxqt for both commands to try those desktops. Open the Android X11 app. Exit through the window manager or Ctrl-C. The controller stops only the server process it started. Reuse an existing server by choosing the matching display. Run desktop check against an active server. Connect a keyboard and mouse using Android, configure pointer and touch translation in the app.

Instale o aplicativo e o comando do Termux:X11. Feche shells antes de aplicar um perfil. Abra o aplicativo Android. Para XFCE ou LXQt use xfce ou lxqt nos dois comandos de perfil e sessão. Saia pelo menu ou Ctrl-C. Um servidor existente é preservado. Escolha o display correspondente e use desktop check com servidor ativo. Configure teclado, mouse e toque no Android e no aplicativo.

```sh
./milk profile apply desktop
./milk config set display :1
./milk config set dpi 120
./milk config set resolution 1280x720
./milk desktop openbox
```

The launcher binds the X11 socket directory only. Unsupported modes fall back with a warning. Openbox requests the original wallpaper. Other desktops may use their own settings. Optional audio needs the audio profile and an authorized local PulseAudio Unix socket at $TMPDIR/milk-pulse. Enable with `./milk config set audio pulse`. Disable with off. No TCP audio server. Software rendering is the baseline. VirGL/Turnip require compatible device drivers, Mesa and separate device-specific validation.

Apenas o diretório dos sockets X11 é compartilhado para vídeo. Modo indisponível gera aviso. Openbox solicita o papel de parede original. Outros ambientes podem manter ajustes próprios. Áudio opcional usa o perfil audio e socket Unix autorizado em $TMPDIR/milk-pulse. Selecione pulse ou off. Não há servidor de áudio TCP. Aceleração VirGL ou Turnip depende de drivers e Mesa compatíveis e exige teste específico.
