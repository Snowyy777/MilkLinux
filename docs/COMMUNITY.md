# Community kit / Comunidade

## First contribution / Primeira contribuição

Follow [CONTRIBUTING](../CONTRIBUTING.md). Choose one small task, state expected results and include a reproducible test. Siga o guia, escolha uma tarefa pequena e descreva teste reproduzível.

- Validate one profile on a disposable ARM64 installation. Valide um perfil em instalação descartável.
- Add a test for invalid monitor modes. Acrescente um teste para modos de vídeo inválidos.
- Check terminology and links in both languages. Revise links e terminologia nos dois idiomas.
- Report an actual 16 KiB page device test with redacted logs. Registre teste real em aparelho de páginas de 16 KiB sem dados pessoais.

## Draft listing / Descrição proposta

**English** — MilkLinux is a small Arch Linux ARM userspace for Android developers. It runs in Termux through PRoot and includes a CLI, diagnostics, optional toolchains and a verified package build process. The alpha candidate needs independent device testing.

**Português** — MilkLinux é um ambiente Arch Linux ARM para desenvolver no Android pelo Termux com PRoot. Inclui CLI, diagnóstico, ferramentas opcionais e construção a partir de pacotes verificados. A candidata alfa precisa de testes independentes em aparelhos reais.

Suggested topics / Tópicos sugeridos — `linux`, `android`, `termux`, `proot`, `archlinuxarm`, `aarch64`, `mobile-development`, `pacman`.

Potential communities / Comunidades para consulta — [Termux Discussions](https://github.com/termux/termux-app/discussions), [Arch Linux ARM Forum](https://archlinuxarm.org/forum/), [Android Developers Community](https://developer.android.com/community), [r/linux](https://www.reddit.com/r/linux/). Read local rules, request moderator permission where applicable and avoid implied endorsements. Respeite regras locais e não sugira endosso. Nothing has been posted. Nada foi publicado.

## Demo and real screenshots / Demonstração e capturas reais

Use a fresh test user on an actual device. Record version and API, then run these commands. Capture the real terminal using Android's screenshot controls. Label device, version and profile. Crop or redact account names, IPs, notifications, tokens and personal directories. Show failures accurately. Include X11 only after observing a working display.

Use conta de teste em aparelho real. Registre versão e API. Execute a sequência abaixo e capture pelo Android. Identifique versão, dispositivo e perfil. Remova dados pessoais e notificações. Mostre erros reais. Use imagens gráficas apenas após validar o display.

```sh
./milk info
./milk doctor
./milk dev python
./milk login
# Inside Bash / No Bash
milk version
id -u
milk logout
```

## Development demo / Demonstração da versão em desenvolvimento

Show `milk list`, `milk doctor --quick`, `milk store search nano` and a disposable `milk dev bash --new demo --task test`. Present a real Openbox window and stop it with `milk desktop stop`. Distinguish the public tag and the current branch. Announcements should link to the tag, explain the local build and avoid hardware acceleration claims.

Mostre as instâncias, o diagnóstico, a busca no Pacman e um projeto Bash em ambiente descartável. Apresente a sessão Openbox real, encerre-a e mostre a diferença entre a tag pública e o desenvolvimento. Cite o build local. Não prometa aceleração de hardware.

Run `python3 -m scripts.site` to prepare the static Pages directory. Capture only your own application window on a clean display using an authorized screenshot tool. Review the pixels and metadata. A locally approved dist/control-center.png is included when available. No fabricated screenshots, automatic publishing or tracking. Gere a prévia pelo comando acima. Use somente captura real e revisada da janela do aplicativo. Sem publicação automática ou rastreamento.
