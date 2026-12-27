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
