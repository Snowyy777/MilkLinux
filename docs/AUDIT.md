# Initial inventory / Inventário inicial

Termux, Android API 35, Linux aarch64. df -h reported 4.4 GiB available, du -sh rootfs reported 12 MiB. Only rootfs/ existed. Git was initialized here with a denylist for runtime data. No host launcher or build metadata was present.

O rootfs atual contém Bash, ferramentas GNU, glibc 2.43, loader AArch64, duas contas, homes e um perfil PATH. Nenhum banco local do Pacman, pacman, shadow, serviço PAM configurado, módulo PAM, resolvedor configurado ou tzdata. A procedência de cada ELF não pode ser atestada só pelo nome. Não distribuir estes arquivos pessoais.

All inspected binaries and the loader had mode 0600. init.c includes sysltypes.h, forks into two shells, ignores fork failure and reports success after failed exec. The existing login links libpam and libpam_misc, but etc/pam.d is empty. Missing execute bits prevent even reaching PAM. Exit 1 alone cannot distinguish TTY, PAM or account errors. Preserve the program for diagnosis.

PRoot não estava no PATH. O CLI termux-x11 existe, sem evidência de servidor ativo. Foram extraídas ferramentas locais em .local/tools via índice Termux com InRelease validado por gpgv e SHA-256 dos debs. O endereço TLS os.archlinuxarm.org falhou por nome de certificado. Manter validação TLS e buscar espelho oficial verificável.
