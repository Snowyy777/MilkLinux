# MilkLinux

[English](README.md) · **0.1.0-alpha · candidata local · ARM64**

O MilkLinux oferece a quem desenvolve no Android um ambiente Linux com Bash, ferramentas opcionais e pacotes do Arch Linux ARM. Funciona no Termux com PRoot, sem desbloquear o aparelho nem obter root no Android.

O Arch Linux ARM fornece o Pacman e os pacotes assinados. O MilkLinux mantém a receita versionada da imagem, diagnóstico, perfis, configurações, histórico de atualizações e identidade visual. O PRoot-Distro gerencia várias distribuições. O instalador gerencia várias instâncias pelo PRoot na mesma pasta do projeto. Projeto independente.

## Primeiros passos

Use Termux aarch64 com Python 3.11+, PRoot, curl, gpgv e GNU tar. Reserve pelo menos 2 GiB no armazenamento privado para instalar e espaço extra para perfis. Testado em um aparelho com Android API 35. Outros aparelhos, especialmente os com páginas de 16 KiB, ainda precisam de validação.

Com a imagem ARM64 confiável e SHA256SUMS em dist/, execute na pasta do projeto.

```sh
./milk install
./milk list
./milk login --name full
```

O instalador verifica a imagem automaticamente. A árvore anterior continua disponível com `./milk login --name original`. Use `./milk install --name lab --user dev` para criar outra instância. Consulte o [guia de instalação](docs/INSTALLATION.md).

O Android controla kernel, memória e processos em segundo plano. Os usuários simulados compartilham o UID do aplicativo. O PRoot não isola segredos. O login local seleciona a identidade sem autenticação por senha. Não há boot por systemd, aceleração garantida ou servidores iniciados automaticamente. Vídeo experimental. A árvore mínima original não possui Pacman nem PAM completo. A imagem nova inclui gerenciamento de pacotes.

## Referência

- [Instalação](docs/INSTALLATION.md) · [Comandos](docs/COMMANDS.md) · [Diagnóstico](docs/TROUBLESHOOTING.md) · [Perguntas](docs/FAQ.md)
- [Desenvolvimento](docs/DEVELOPMENT.md) · [Arquitetura](docs/ARCHITECTURE.md) · [Compatibilidade](docs/COMPATIBILITY.md)
- [Construção](docs/BUILDING.md) · [Pacotes](docs/PACKAGING.md) · [Segurança](docs/SECURITY.md) · [Roteiro](docs/ROADMAP.md)
- [Contribua](CONTRIBUTING.md) testando em uma árvore descartável e enviando diagnósticos sem dados pessoais. Consulte as [notas](docs/RELEASE.md) e o [progresso](docs/PROGRESS.md).

Código e arte originais sob [MIT](LICENSE). As demais licenças são preservadas. Créditos ao [Arch Linux ARM](https://archlinuxarm.org/), [Termux](https://github.com/termux/termux-app), [PRoot](https://github.com/termux/proot), [Termux:X11](https://github.com/termux/termux-x11), GNU e comunidade Linux. O Git não inclui a árvore pessoal.
