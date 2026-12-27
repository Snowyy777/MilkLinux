# Building / Construção

## English

Use a trusted source checkout on native aarch64 with Python 3.11+, curl, gpgv, GNU tar, gzip and a Termux-compatible PRoot supporting --kill-on-exit. Reserve 2 GiB or more before each stage. For a new source installation, run only the builder and image check below, then ./milk install. The tests and release tools are for contributors. Never use a personal filesystem as a build input. Run the following from the project root. The last step needs a clean tracked checkout and regenerates local release metadata only.

```sh
python3 -m builder.build
python3 -m scripts.check_image
python3 -m tests.image_smoke
python3 -m scripts.release
(cd dist && sha256sum -c SHA256SUMS)
```

builder/packages.lock.json pins package filenames, versions, SHA-256 and signatures. The builder caches packages under .local/build, verifies the [upstream keyring](https://github.com/archlinuxarm/PKGBUILDs/tree/master/core/archlinuxarm-keyring) against the embedded hash and requires the [ARM signing fingerprint](https://archlinuxarm.org/about/downloads) 68B3537F39A313B3E574D06777193F152BDBE6A6. Review any key rotation independently. Downloads use HTTPS and can resume. The bootstrap registers verified packages with Pacman --dbonly after extraction. It isolates install hooks while building, runs ldconfig and refreshes CA certificates. The build keyring lives outside the image. Device-specific keys and users are created at install time. No Android boot files are required.

The tar has sorted entries, numeric owner 0, epoch timestamps and gzip without a timestamp. Pacman install dates are normalized. Tool versions are recorded in build.json. Rebuilding from the same verified input set is supported. Identical bytes across versions or devices have not been demonstrated. Compare two independent builds, including generated CA and loader caches. Rolling mirrors may retire files. Retain verified package inputs for long-term rebuilding subject to licensing. If a package disappears, fail and review a new lock instead of silently substituting.

## Português

Em ARM64 use Python 3.11+, curl, gpgv, GNU tar, gzip e PRoot com --kill-on-exit. Reserve pelo menos 2 GiB por etapa. Execute a sequência acima com checkout confiável e limpo. Para instalar, basta executar o construtor e a verificação da imagem acima, seguidos de ./milk install. Os testes e o empacotamento são para contribuidores. A construção usa pacotes oficiais verificados em .local/build. Nunca lê a instalação pessoal. O lock fixa versões, arquivos, resumos e assinaturas. Confira a impressão digital publicada pelo Arch Linux ARM em qualquer rotação. O banco é registrado pelo próprio Pacman após extração, com hooks isolados nessa etapa. Chaves locais de construção ficam fora da imagem. O instalador provisiona contas e chaves do dispositivo.

O tar padroniza ordem, proprietário, horários e gzip. O build.json registra ferramentas. Não há confirmação de reprodução byte a byte. Compare duas construções independentes, inclusive caches de certificados e loader. Espelhos rolling podem remover pacotes. Preserve insumos verificados conforme suas licenças e revise mudanças no lock.

## Updating the lock / Atualizar o lock

Only maintainers updating the package set should run this sequence. Review the diff, package licenses, dependency closure and signatures before accepting. Apenas para renovar versões. Revise o diff, licenças, dependências e assinaturas antes de aceitar.

```sh
mkdir -p .local
for repo in core extra; do
  curl --proto '=https' -fsSL "https://fl.us.mirror.archlinuxarm.org/aarch64/$repo/$repo.db" -o ".local/$repo.db"
done
python3 -m builder.sources .local/core.db
git diff -- builder/packages.lock.json
```

This resolver selects candidates by name and virtual providers. Pacman must validate versions and conflicts. O resolvedor seleciona nomes e provedores. Pacman valida versões e conflitos.

## Candidate / Candidata

After the image checks, use a clean commit. Após verificar a imagem, use um commit sem alterações locais.

```sh
python3 -m scripts.release
python3 -m scripts.validate_release
(cd dist && sha256sum -c SHA256SUMS)
(cd dist/candidates/0.2.0-alpha.1 && sha256sum -c SHA256SUMS)
```

The local manifest covers the image. The separate candidate directory contains only source and metadata. See [source review](REDISTRIBUTION.md). Keep dist/ private. O manifesto local inclui a imagem. A candidata separada contém apenas fontes e metadados. Mantenha dist/ privado.
