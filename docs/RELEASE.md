# MilkLinux v0.1.0-alpha

**Local ARM64 candidate. Unpublished and unsigned by the project.**

This build provides a Bash environment for Termux, a 114-package Arch Linux ARM image, signed package verification, a host controller, user and session management, diagnostic checks, optional profiles and experimental Termux:X11 integration. It uses the Android kernel. PRoot gives no security isolation. Local login selects a simulated account without authenticating a password.

Use the matching source archive and the installation guide in the source tree (docs/INSTALLATION.md). Verify SHA256SUMS against an independently authenticated copy first. Run ./milk install in the current checkout to create full alongside original. Select it with ./milk login --name full. The normal CLI entry point is ./milk. First synchronization may show missing database warnings until ./milk update finishes.

**Known limits** — A single Android API 35 device has been used. X11 desktops, GPU, audio, other kernel/page sizes, CI and most optional compilers still need testing. There is no in-place conversion of the legacy rootfs, no systemd boot, no project package repository and no remote self-update. C# uses Mono. Review package availability on rolling mirrors. Independent reproducibility, license and corresponding-source review, trusted release signatures and publication approval are pending.

## Português

**Candidata ARM64 local, sem publicação ou assinatura do projeto.**

Inclui Bash para Termux, imagem de 114 pacotes Arch Linux ARM, verificação de assinaturas de pacotes, CLI, usuários, sessões, diagnóstico, perfis opcionais e integração experimental com Termux:X11. O kernel é do Android. O PRoot não isola dados. Login local seleciona uma conta simulada sem exigir senha.

Use o pacote de fontes correspondente e consulte docs/INSTALLATION.md dentro dele. Verifique SHA256SUMS com uma cópia autenticada por canal independente. Execute ./milk install na pasta atual para criar full ao lado de original. Entre com ./milk login --name full. Use ./milk no Termux. Os bancos de repositórios podem gerar avisos até a primeira execução de ./milk update.

**Limitações conhecidas** — Testado em um aparelho com API 35. Ainda faltam testes de desktops, GPU, áudio, outros kernels e páginas de memória, CI e a maioria das ferramentas opcionais. Sem conversão automática do protótipo, boot systemd, repositório próprio ou autoatualização remota. C# usa Mono. A disponibilidade dos espelhos muda. Faltam reprodução independente, revisão de licenças e fontes correspondentes, assinatura própria e autorização para publicar.

## Files / Arquivos

| File | Contents / Conteúdo |
|---|---|
|milklinux-0.1.0-alpha-aarch64.tar.gz|Clean rootfs seed / base limpa|
|milklinux-0.1.0-alpha-source.tar.gz|Controller, recipes, documentation and tests / código, receitas, documentação e testes|
|packages.tsv|Package versions, repositories, SHA-256 / versões, repositórios e resumos|
|THIRD_PARTY.tsv|Declared licenses and upstream URLs / licenças declaradas e URLs|
|build.json|Build tools, package lock, image and overlay hashes / metadados e integridade|
|REVISION|Local Git revision / revisão local|
|RELEASE.md|These notes / estas notas|
|SHA256SUMS|File integrity / integridade dos arquivos|
