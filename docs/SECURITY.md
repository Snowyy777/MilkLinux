# Security model / Modelo de segurança

The trust boundary is the Android application sandbox. PRoot does not isolate files or credentials from hostile guest code. A simulated root process and a simulated regular user share a real UID. Do not give strangers a shell. Avoid exposing Android shared storage or forwarding SSH agents. Use trusted source, package signatures and a separately authenticated release digest. Keep credentials out of shell history. passwd reads a TTY. It does not protect milk login.

A barreira real é a sandbox do aplicativo Android. Um programa convidado malicioso pode acessar dados do Termux. Não ofereça shell a terceiros nem compartilhe diretórios ou agentes SSH indiscriminadamente. Confira procedência, assinaturas e resumo por canal independente. Use passwd no terminal sem gravar senhas no histórico. A senha não protege milk login.

The installer restricts paths, links, member count, byte budget and target activation. A signed archive can still contain hostile programs. Stay in private storage. Keep .local and backups out of bug reports. Redact tokens, names, paths, IP addresses, screenshots, pacman logs and command arguments. Services should bind only to loopback. Other apps may access loopback. X11 clients on the same display may observe each other.

O instalador restringe caminhos, links, quantidade, tamanho e ativação. Arquivos assinados ainda podem conter programas maliciosos. Mantenha os dados privados. Remova nomes, IPs, tokens, caminhos e argumentos de relatórios. Outros aplicativos podem alcançar serviços locais. Clientes X11 do mesmo display podem observar uns aos outros.

For the open findings see [AUDIT](AUDIT.md). For confidential reporting see [SECURITY](../SECURITY.md). Consulte ambos antes de distribuir.

## New interfaces / Novas interfaces

Use `milk doctor --full --report` for predefined check statuses. Inspect any other JSON or log before sharing. The Android bridge is an explicit one-shot call. Grant Termux RUN_COMMAND only to trusted apps. Never include clipboard, device, session, account or network output in issues. Service health checks only test loopback TCP. Other Android apps may reach loopback. Empty the public service directory before testing. Do not create links to private files there. The manager does not grant Android privileges. Service and desktop logs remain private.

Use apenas os resultados fixos de `milk doctor --full --report` para compartilhar diagnósticos após revisão. Outros comandos podem incluir contas, rede ou caminhos. A permissão RUN_COMMAND é ampla. Revise o aplicativo antes de conceder acesso. A pasta montada no Android permite escrita e os clientes X11 podem observar outras janelas. A porta local não autentica clientes. As cópias completas contêm dados privados, hashes de senha e chaves. Proteja o armazenamento. SHA-256 local detecta alterações acidentais e não substitui uma assinatura independente.

The Arch advisory feed matched the same six advisory groups as the previous version review. The package lock is unchanged. This name-based check cannot rule out additional issues. O rastreio por nome não substitui auditoria de versões nem cobre todos os pacotes opcionais.

### 0.2.0-alpha.1 · Lock review / Triagem por versão

The [Arch feed](https://security.archlinux.org/all.json) returned six open groups by package name. We compared the locked versions to the CNA records linked below. These versions fall outside the listed affected ranges for those nine CVEs. This is a version comparison only. Check ARM packaging changes separately and repeat on each lock or advisory update.

O feed do Arch retornou seis grupos por nome. As versões fixadas ficam fora dos intervalos afetados indicados nos nove registros consultados. Essa comparação não abrange alterações específicas dos pacotes ARM ou falhas sem avisos. Repita a análise após mudanças de versões ou alertas.

| Group / Grupo | Lock | CNA record / Registro |
|---|---|---|
|AVG-2885|coreutils 9.12-3|[CVE-2025-5278](https://www.cve.org/CVERecord?id=CVE-2025-5278)|
|AVG-2898|libxml2 2.15.4-1|[6170](https://www.cve.org/CVERecord?id=CVE-2025-6170), [49796](https://www.cve.org/CVERecord?id=CVE-2025-49796), [49795](https://www.cve.org/CVERecord?id=CVE-2025-49795), [49794](https://www.cve.org/CVERecord?id=CVE-2025-49794)|
|AVG-2765|openssl 4.1.1-1|[CVE-2022-2068](https://www.cve.org/CVERecord?id=CVE-2022-2068)|
|AVG-2882|openssl 4.1.1-1|[CVE-2025-4575](https://www.cve.org/CVERecord?id=CVE-2025-4575)|
|AVG-2901|pam 1.7.4-1|[CVE-2025-6020](https://www.cve.org/CVERecord?id=CVE-2025-6020)|
|AVG-2893|systemd 263-1|[CVE-2025-4598](https://www.cve.org/CVERecord?id=CVE-2025-4598)|
