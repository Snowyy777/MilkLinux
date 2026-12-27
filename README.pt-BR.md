# MilkLinux

**Versão em desenvolvimento · 0.2.0-alpha.1** · [Notas da candidata](docs/RELEASE.md) · [Instalação e uso](docs/NEXT.md) · [Comandos](docs/COMMANDS.md) · [Integração Android](docs/BRIDGE.md) · [Matriz de testes](docs/COMPATIBILITY.md)

A instalação abaixo usa a tag pública. O desenvolvimento inclui central Tk, Store integrada ao Pacman, edições, supervisor de serviços e inicialização Openbox testada. Outros desktops e entrada física aguardam testes.

[English](README.md) · **0.1.0-alpha · pré-release de código-fonte · ARM64**

O MilkLinux oferece a quem desenvolve no Android um ambiente Linux com Bash, ferramentas opcionais e pacotes do Arch Linux ARM. Funciona no Termux com PRoot, sem desbloquear o aparelho nem obter root no Android.

O Arch Linux ARM fornece o Pacman e os pacotes assinados. O MilkLinux mantém a receita versionada da imagem, diagnóstico, perfis, configurações, histórico de atualizações e identidade visual. O PRoot-Distro gerencia várias distribuições. O instalador gerencia várias instâncias pelo PRoot na mesma pasta do projeto. Projeto independente.

## Instalação no Termux ARM64

Esta alfa é distribuída como código-fonte. O construtor baixa 114 pacotes com versões fixadas, verifica resumos e assinaturas do Arch Linux ARM e cria o rootfs no celular. A [revisão de redistribuição](docs/REDISTRIBUTION.md) explica por que não hospedamos uma imagem pronta.

Use Termux aarch64 com Python 3.11+ e armazenamento privado do aplicativo. Recomendamos pelo menos 3 GiB livres para construção, instalação e cache. Confira com `df -h .`. Um espelho rolling pode retirar versões antigas. Se a verificação falhar, interrompa a instalação e informe o nome do pacote.

```sh
pkg install git python proot curl gpgv tar gzip
git clone --branch v0.1.0-alpha https://github.com/Snowyy777/MilkLinux.git
cd MilkLinux
python3 -m builder.build && python3 -m scripts.check_image && ./milk install
./milk login --name full
```

Para sair do Bash, use `milk logout`. Se a imagem correspondente já estiver em dist/, execute apenas `./milk install`. O instalador confere SHA256SUMS e reutiliza a instalação existente quando a imagem é a mesma. A lista de resumos publicada cobre os arquivos públicos. O construtor gera outra lista local para a imagem.

## Gerenciar instâncias

| Comando no Termux | Resultado |
|---|---|
| `./milk list` | Lista instalações e marca a padrão |
| `./milk login` | Abre full se instalada ou a árvore original existente |
| `./milk install --name lab --user dev` | Cria lab com a conta Linux dev |
| `./milk run --name lab id -u` | Executa um comando em lab |
| `./milk doctor --name full --network` | Verifica dependências, DNS e espelhos |
| `./milk update --name full` | Sincroniza repositórios e atualiza pacotes |
| `./milk login --name original` | Abre a árvore anterior, quando disponível |

## Limitações da versão publicada v0.1.0-alpha

O login local seleciona uma identidade simulada sem senha. O PRoot compartilha o UID do Termux e não oferece isolamento de segurança. Execute apenas software confiável. O Android fornece o kernel e controla processos em segundo plano. Não há boot systemd. Os testes reais cobrem um aparelho com API 35 e páginas de 4 KiB. Outras versões do Android, páginas de 16 KiB, sessões gráficas, GPU e áudio continuam sem validação. O perfil C# opcional usa Mono.

## Referência

- [Instalação](docs/INSTALLATION.md) · [Comandos](docs/COMMANDS.md) · [Diagnóstico](docs/TROUBLESHOOTING.md) · [Perguntas](docs/FAQ.md)
- [Desenvolvimento](docs/DEVELOPMENT.md) · [Arquitetura](docs/ARCHITECTURE.md) · [Compatibilidade](docs/COMPATIBILITY.md)
- [Construção](docs/BUILDING.md) · [Pacotes](docs/PACKAGING.md) · [Segurança](docs/SECURITY.md) · [Roteiro](docs/ROADMAP.md)
- [Contribua](CONTRIBUTING.md) testando em uma árvore descartável e enviando diagnósticos sem dados pessoais. Consulte as [notas](docs/RELEASE-0.1.md) e o [progresso](docs/PROGRESS.md).

Código e arte originais sob [MIT](LICENSE). As demais licenças são preservadas. Créditos ao [Arch Linux ARM](https://archlinuxarm.org/), [Termux](https://github.com/termux/termux-app), [PRoot](https://github.com/termux/proot), [Termux:X11](https://github.com/termux/termux-x11), GNU e comunidade Linux. O Git não inclui a árvore pessoal.
