# Packaging / Pacotes

Pacman owns Arch Linux ARM packages. The image contains core packages and selected extra dependencies. The controller compares pacman.conf and mirrorlist with the reviewed templates before changes. The [upstream signing policy](https://archlinuxarm.org/about/package-signing) signs packages while repository databases can be unsigned. The configured policy is Required DatabaseOptional. Package files, including local files, must be signed. Mirrors use HTTPS. Refresh trust with keys only after investigating a failure.

O Pacman controla os pacotes do Arch Linux ARM. A CLI compara a configuração e os espelhos com os modelos revisados. Pacotes locais e remotos exigem assinatura. O upstream pode fornecer bancos sem assinatura. Use HTTPS. Investigue erros antes de reconstruir a confiança com keys.

`./milk update` and `./milk upgrade` perform full -Syu transactions. Profiles use the same transaction with --needed. The controller saves small configuration snapshots and package lists under /var/lib/milk before changing packages. It does not snapshot home data or roll back packages automatically. Read logs, pending.json and pacman -Dk before retrying. Reapply a profile after interruption to ensure shell defaults were written.

Os dois comandos fazem atualização integral. Perfis usam --needed. Há cópias de configurações e inventário em /var/lib/milk, sem cópia do home ou reversão automática. Consulte logs, pending.json e pacman -Dk antes da retomada. Reaplique o perfil interrompido para gravar variáveis.

Obtain a separately authenticated source update before `./milk upgrade --overlay`. Review changes first. This command refreshes distributed shell, identity and desktop files and migrates host settings. It does not fetch code. It can overwrite local customization to those files. Previous files are retained in /var/lib/milk.

Verifique e revise o código novo antes de usar --overlay. A opção atualiza identidade, shell e arquivos gráficos a partir do checkout e migra a configuração. Personalizações desses arquivos podem ser sobrescritas. Versões anteriores ficam em /var/lib/milk.

## Local recipe / Receita local

```sh
python3 scripts/stage-package.py
cd dist/pkg
makepkg --verifysource
makepkg --cleanbuild
```

Use an unprivileged Arch build account with base-devel in a disposable environment. The script stages local inputs and hashes. The PKGBUILD packages assets under /usr/share/milklinux-branding, avoiding ownership of upstream files. This recipe has not been built on Android.

Use uma conta Arch sem privilégios com base-devel em ambiente descartável. A receita prepara recursos e resumos localmente, sem assumir arquivos de pacotes upstream. Compilação não validada no Android.

A future repository is feasible with signed makepkg outputs, signed repo-add metadata, an independently distributed public keyring, HTTPS, revocation practice and rollback retention. Use a separate repository below upstream repos and require signed databases. No private repository is enabled.

Para um repositório futuro, assine pacotes e banco repo-add, distribua o chaveiro público por canal independente e mantenha revogação, HTTPS e versões anteriores. Separe o repositório após os oficiais e exija assinatura do banco. Nenhum repositório próprio está ativo.

## License inventory / Inventário de licenças

`python3 -m scripts.licenses` reads .PKGINFO from cached inputs after verifying their pinned SHA-256 values. scripts.release runs this automatically. THIRD_PARTY.tsv records the declared license strings and upstream URLs. Check ambiguous identifiers and obligations for corresponding source, notices, modifications and attribution before redistribution. The MilkLinux source archive alone does not contain upstream sources.

O inventário lê .PKGINFO dos pacotes em cache após conferir os resumos fixados. A preparação da versão gera THIRD_PARTY.tsv com licenças declaradas e URLs dos projetos. Revise identificadores ambíguos e obrigações de fornecimento de fontes, avisos e atribuição antes de redistribuir. As fontes do MilkLinux não incluem todo o código upstream.

## Private repository / Repositório privado

On Arch with makepkg, repo-add, GnuPG, Bash, fakeroot and core build tools, run `python3 scripts/stage-package.py` then `bash dist/repository.sh nightly FINGERPRINT` as an ordinary user. Use a dedicated release signing key and a clean staging directory. The script signs both packages and the repository database and generates SHA256SUMS. The output stays in dist/repo/CHANNEL. No deployment is performed. CI uses an isolated, disposable Arch container and a disposable signing key to test two package revisions. Keep Termux-only controllers in the source distribution. Installing a second host CLI into the guest would conflict with its different job.

No Arch, use os comandos acima como usuário comum em área limpa, com ferramentas de compilação e uma chave dedicada. O script assina pacotes e índice e prepara as somas em dist/repo/CANAL, sem publicar. No CI, o contêiner e a chave são descartáveis. A CLI permanece no host. Antes de ativar um canal, verifique externamente a impressão digital do mantenedor e avalie o impacto de confiar na chave no Pacman.

Only after an independent key review, `milk repo enable beta https://example.org/repository` appends a strict channel with signed databases and packages. The URL illustrates syntax. No MilkLinux package server is active. Check `milk repo show`, run a full upgrade, then use `milk repo disable` to remove that channel. Never relax signature policy. A URL é ilustrativa. Não há servidor ativo. Confira a política, atualize por completo e desative o canal quando necessário. A confiança do chaveiro Pacman abrange outros repositórios.

## Source evidence and signatures / Fontes e assinaturas

After a verified local build, run `python3 -m scripts.compliance --fetch-recipes`. Review dist/review/bom.cdx.json and sources.json. To fetch patch and source files, pass `--inputs reviewed.json`, mapping exact PKGBUILD SHA-256 to arrays of objects with name, HTTPS url, sha256 and bytes. The collector requires a matched recipe. Verify each upstream tag, hash, notice, patch and required script independently. It does not evaluate packaging scripts. The current evidence is incomplete.

Depois da construção local, execute a verificação acima. Para fontes e patches, informe JSON associando cada SHA-256 exato de PKGBUILD a uma lista de arquivos com name, url HTTPS, sha256 e bytes. Revise tags, licenças, patches e scripts manualmente. O coletor não executa receitas. As evidências atuais não autorizam a imagem pronta.

`python3 -m scripts.sign FILE --key PRIVATE_KEY --trust ALLOWED_SIGNERS` uses OpenSSH detached signatures. Keep the owner-only key outside this project. Omit --key to verify only. The trusted file contains an independently obtained line in the form `milklinux ssh-ed25519 PUBLIC_KEY_BASE64`. Use a checksum manifest for large files. No official key is supplied. O arquivo de confiança deve ser obtido por canal independente. Mantenha a chave fora do projeto e omita --key para verificar. Não há chave oficial fornecida.

A catalog has schema 1, expires (Unix timestamp), channels (stable, beta or nightly) and an array per channel, newest first. Each record has arch (aarch64), version, url and sha256. Sign the JSON bytes to FILE.sig. Do not offer old images through a newer checkout unless tested. O catálogo assinado exige validade, canal e versão da base compatível. A primeira entrada é a padrão. Nenhum índice remoto é executado.
