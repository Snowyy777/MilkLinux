# MilkLinux 0.2.0-alpha.1 · Unreleased / Não publicada

**English** · A candidate for native ARM64 Termux. The minor version reflects new management interfaces, editions and installation workflows. The [published tag](RELEASE-0.1.md) remains available. The project does not host a binary image or a public catalog of signed channels.

**Português** · Candidata para Termux ARM64 nativo. As novas interfaces de gerenciamento, edições e instalação motivam o avanço de versão menor. A [tag publicada](RELEASE-0.1.md) continua disponível. O projeto não hospeda imagem binária nem catálogo público de canais assinados.

## First use / Primeiro uso

Use a fresh checkout in private Termux storage with at least 3 GiB free recommended. Em uma pasta nova no armazenamento privado do Termux, recomendamos pelo menos 3 GiB livres.

```sh
pkg install git python proot curl gpgv tar gzip
git clone https://github.com/Snowyy777/MilkLinux.git
cd MilkLinux
./milk install
./milk login --name full
```

The installer selects the matching local image or builds one from signed packages. A rolling mirror may retire a pinned version. A repeat invocation keeps existing installations. To evaluate a second guest, use a fresh name in both commands. See [installation and migration](NEXT.md).

O instalador escolhe a imagem local correspondente ou a constrói com pacotes assinados. Um mirror pode retirar versões fixadas. Repetir o comando preserva as instalações. Para testar um segundo ambiente, use um nome novo nos dois comandos. Veja [instalação e migração](NEXT.md).

## Changes and limits / Mudanças e limites

- CLI and graphical controls share operations for profiles, Store, services and diagnostics. The Tk interface needs a working display. A central Tk usa as operações da CLI e exige um servidor gráfico.
- Seven editions share one base. Configuration snapshots cover host settings. Full exports contain private data. As sete edições usam uma base. Snapshots cobrem ajustes do host. Exportações completas contêm dados privados.
- Openbox started on one Termux:X11 setup. Software OpenGL and silent PCM were tested. See [compatibility](COMPATIBILITY.md) before selecting other desktops, GPU or audio options. Openbox iniciou em uma configuração. Os testes cobriram OpenGL por software e PCM silencioso.
- Android Manager builds in CI. Installation and interaction on a device remain unverified. O Manager compilou em CI e aguarda teste no aparelho.
- PRoot shares Android's application permissions. It provides no strong security isolation. O PRoot compartilha as permissões do aplicativo e não oferece isolamento forte.

## Staging / Preparação

The private source candidate contains a source archive, revision, package manifest, license inventory, CycloneDX SBOM and these notes. SHA256SUMS covers those six files. The local image has a separate manifest. Production signing, complete corresponding sources and [redistribution review](REDISTRIBUTION.md) are pending.

A candidata privada contém código-fonte, revisão, manifesto de pacotes, inventário de licenças, SBOM CycloneDX e estas notas. SHA256SUMS cobre os seis arquivos. A imagem local tem manifesto separado. Faltam assinatura de produção, fontes correspondentes completas e revisão de redistribuição.
