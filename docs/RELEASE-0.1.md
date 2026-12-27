# MilkLinux v0.1.0-alpha

**ARM64 source pre-release for Termux.** Build the rootfs on your device from 114 individually verified Arch Linux ARM packages. The prebuilt image is withheld pending [redistribution review](https://github.com/Snowyy777/MilkLinux/blob/main/docs/REDISTRIBUTION.md). The project has not signed these assets. SHA256SUMS covers the five attached source and metadata files, excluding GitHub-generated archives.

**Pré-release de código-fonte ARM64 para Termux.** A imagem é construída no aparelho com 114 pacotes verificados individualmente. A distribuição do rootfs segue pendente da [revisão de licenças](https://github.com/Snowyy777/MilkLinux/blob/main/docs/REDISTRIBUTION.md). Os arquivos não possuem assinatura do projeto. SHA256SUMS cobre os cinco anexos de fontes e metadados, excluindo os arquivos gerados pelo GitHub.

## Install / Instalar

Use native ARM64 Termux and private storage. At least 3 GiB free recommended. Use Termux ARM64 nativo e armazenamento privado. Recomendamos pelo menos 3 GiB livres.

```sh
pkg install git python proot curl gpgv tar gzip
git clone --branch v0.1.0-alpha https://github.com/Snowyy777/MilkLinux.git
cd MilkLinux
python3 -m builder.build && python3 -m scripts.check_image && ./milk install
./milk login --name full
```

Run `./milk list` in Termux to see named installations. Use `milk logout` inside Bash. The installer preserves the original tree. For another installation, use `./milk install --name lab --user dev`. Local builds create their own dist/SHA256SUMS.

Use `./milk list` no Termux para consultar as instâncias e `milk logout` no Bash para sair. A árvore original é preservada. Para criar outra instância, use `./milk install --name lab --user dev`. A construção gera seu próprio dist/SHA256SUMS.

## Limitations / Limitações

PRoot uses the Android kernel and shares the Termux UID. It is not a security boundary. Local login selects a simulated identity without checking a password. No systemd boot. One API 35 device with 4 KiB pages was tested. Graphics, audio, GPU, other page sizes and most optional toolchains are unverified. Rolling mirrors may retire pinned packages. Never bypass signature checks.

O PRoot compartilha o UID do Termux e o kernel Android. Não oferece isolamento de segurança. O login seleciona identidade simulada sem autenticar senha. Sem boot systemd. Testes em um aparelho API 35 com páginas de 4 KiB. Gráficos, áudio, GPU, outros tamanhos de página e a maioria dos compiladores opcionais ainda precisam de validação. Espelhos podem retirar versões antigas. Preserve a verificação de assinaturas.

## Assets / Anexos

| File | Contents / Conteúdo |
|---|---|
| milklinux-0.1.0-alpha-source.tar.gz | Source, recipes, guides and tests / fontes, receitas, guias e testes |
| packages.tsv | Locked binary package versions and hashes / versões e resumos dos pacotes |
| THIRD_PARTY.tsv | Declared licenses and upstream URLs / licenças declaradas e URLs |
| REVISION | Exact Git commit / commit exato |
| RELEASE.md | These notes / estas notas |
| SHA256SUMS | Integrity checks / verificação de integridade |
