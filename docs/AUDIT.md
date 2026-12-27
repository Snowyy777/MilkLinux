# Initial inventory / Inventário inicial

Termux, Android API 35, Linux aarch64. df -h reported 4.4 GiB available, du -sh rootfs reported 12 MiB. Only rootfs/ existed. Git was initialized here with a denylist for runtime data. No host launcher or build metadata was present.

O rootfs atual contém Bash, ferramentas GNU, glibc 2.43, loader AArch64, duas contas, homes e um perfil PATH. Nenhum banco local do Pacman, pacman, shadow, serviço PAM configurado, módulo PAM, resolvedor configurado ou tzdata. A procedência de cada ELF não pode ser atestada só pelo nome. Não distribuir estes arquivos pessoais.

All inspected binaries and the loader had mode 0600. init.c includes sysltypes.h, forks into two shells, ignores fork failure and reports success after failed exec. The existing login links libpam and libpam_misc, but etc/pam.d is empty. Missing execute bits prevent even reaching PAM. Exit 1 alone cannot distinguish TTY, PAM or account errors. Preserve the program for diagnosis.

PRoot não estava no PATH. O CLI termux-x11 existe, sem evidência de servidor ativo. Foram extraídas ferramentas locais em .local/tools via índice Termux com InRelease validado por gpgv e SHA-256 dos debs. O endereço TLS os.archlinuxarm.org falhou por nome de certificado. Manter validação TLS e buscar espelho oficial verificável.

## Security review / Revisão de segurança

The host uses argv, drops inherited loader injection, restricts account names and configuration, and refuses to follow rootfs symlinks for mutations. The installer checks an independently supplied digest, optional detached signature, target absence, links, special files and unpacked size before activation. Package metadata is not signed upstream. Individual packages use SHA-256, pinned GPG material and signature verification. A compromised signed executable still runs with Termux app access. Do not run untrusted inputs. Archives need a private working directory. There is no hard resource isolation against hostile compression or concurrent writers with the app UID.

A triagem de nomes em https://security.archlinux.org/all.json encontrou coreutils AVG-2885, libxml2 AVG-2898, openssl AVG-2765 e AVG-2882, pam AVG-2901 e systemd AVG-2893. Versões indicadas no feed diferem das fixadas aqui. Confirmar correções por versão e arquitetura antes da publicação. O feed não comprova segurança nem exploração. O código próprio usa a biblioteca padrão. As licenças de pacotes, fontes correspondentes e redistribuição devem ser revistas antes da publicação. Não exportar .local, homes ou o Git pessoal.

14 regression tests passed in the initial run. First real temporary install and account lifecycle passed. A real full upgrade found no updates. Installing nano through the lowmem profile succeeded. Pacman -Qk exceeded a 90 second test timeout under concurrent extraction. This is distinct from the successful -Dk database check. Default group and directory-mode warnings led to provisioning sysusers during install and restoring 0755 on usr directories. No daemon or systemd boot is requested.

## Follow-up / Reteste

The second clean install passed with system users and groups. On a disposable ARM tree, a generated password was entered through a PTY into passwd, the shadow hash format was checked without logging it, and the test account was removed. A repeat of pacman -Qk completed with 115 packages and zero missing files, including nano. pacman -Si found every profile package after replacing the unavailable dotnet-sdk with Mono. SDK execution is still unverified.

Na base privada foram acrescentados somente arquivos ausentes de shadow, glibc e tzdata verificados pelo lock e pela assinatura. Ferramentas de contas, C.UTF-8 e arquivos regulares de fuso foram incluídos. O loader ganhou um link relativo em usr/lib. useradd, id e userdel passaram com /etc e /home temporários, preservando o home de teste. O login interativo, UID 1000 e milk logout passaram. Não se criou shadow para contas legadas nem um banco Pacman fictício.

## Advisory triage / Triagem por versão

The six name matches in the [Arch feed](https://security.archlinux.org/all.json) correspond to nine CVEs. The pinned versions fall outside the affected upstream version ranges in the records reviewed below. This checks version metadata only. It cannot rule out other vulnerabilities, downstream changes or incomplete feeds.

As seis correspondências por nome abrangem nove CVEs. As versões do lock estão fora das faixas upstream indicadas nos registros consultados. Trata-se de comparação de metadados. Ainda é necessário verificar alertas novos e alterações específicas do empacotamento.

| Locked version / Versão | Reviewed records / Registros consultados |
|---|---|
|coreutils 9.12-3|[CVE-2025-5278](https://www.cve.org/CVERecord?id=CVE-2025-5278)|
|pam 1.7.4-1|[CVE-2025-6020](https://www.cve.org/CVERecord?id=CVE-2025-6020)|
|systemd 263-1|[CVE-2025-4598](https://www.cve.org/CVERecord?id=CVE-2025-4598)|
|openssl 4.1.1-1|[CVE-2025-4575](https://www.cve.org/CVERecord?id=CVE-2025-4575), [CVE-2022-2068](https://www.cve.org/CVERecord?id=CVE-2022-2068)|
|libxml2 2.15.4-1|[CVE-2025-6170](https://www.cve.org/CVERecord?id=CVE-2025-6170), [CVE-2025-49794](https://www.cve.org/CVERecord?id=CVE-2025-49794), [CVE-2025-49795](https://www.cve.org/CVERecord?id=CVE-2025-49795), [CVE-2025-49796](https://www.cve.org/CVERecord?id=CVE-2025-49796)|
