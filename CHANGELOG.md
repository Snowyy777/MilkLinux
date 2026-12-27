# Changelog / Alterações

## 0.2.0-alpha.1 · Unreleased / Não publicada

- Build automatically on first installation, retain installed versions and support offline local images. Construção automática inicial, preservação de versões e instalação offline com imagem local.
- Resume interrupted local overlay updates with the original verified file hashes. Retomada de migração interrompida com verificação dos resumos dos arquivos originais.
- Add CLI diagnostics, completions, editions, local extensions, services, development templates, configuration snapshots and Android integrations. Novos diagnósticos, autocompletar, edições, extensões locais, serviços, templates, snapshots e integração Android.
- Add optional desktops, Tk Control Center, Pacman Store, audio and graphics probes. Desktops opcionais, central Tk, loja Pacman e testes de áudio e gráficos.
- Stage a private SBOM and source candidate. Test signed package updates in CI. Preparação privada de SBOM e fontes, com atualização de pacotes assinados testada em CI.
- See [candidate notes](docs/RELEASE.md) and [device tests](docs/COMPATIBILITY.md). Consulte as notas e a matriz de testes antes de instalar.

## v0.1.0-alpha · Source pre-release / Pré-release de código-fonte

### English

- Launch Bash under Termux and PRoot on ARM64. Manage users, groups, homes and interactive passwords in the full environment.
- Build a local image from 114 signed Arch Linux ARM packages. Verify the manifest and SHA-256 before installing.
- Use `./milk install` to create or reuse full alongside an existing original tree. Select installations with `--name` and Linux accounts with `--user`. Each instance has separate settings and locks.
- Add diagnostics, 20 optional profiles, Pacman update history, private backups, a monochrome shell and bilingual guides.
- Termux:X11, audio and graphics remain experimental and unvalidated. Binary redistribution awaits corresponding-source and license review.

### Português

- Bash no Termux com PRoot em ARM64. Gerenciamento de usuários, grupos, homes e senhas interativas na instalação completa.
- Construção local com 114 pacotes assinados do Arch Linux ARM, verificação do manifesto e SHA-256.
- `./milk install` cria ou reutiliza full preservando original. Use `--name` para a instalação e `--user` para a conta Linux. Cada instância possui configuração e trava próprias.
- Diagnóstico, 20 perfis opcionais, histórico de atualizações do Pacman, backups privados, tema monocromático e documentação bilíngue.
- Termux:X11, áudio e vídeo ainda não foram validados. A redistribuição de binários depende da revisão das licenças e das fontes correspondentes.
