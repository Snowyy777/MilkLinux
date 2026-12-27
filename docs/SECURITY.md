# Security model / Modelo de segurança

The trust boundary is the Android application sandbox. PRoot does not isolate files or credentials from hostile guest code. A simulated root process and a simulated regular user share a real UID. Do not give strangers a shell. Avoid exposing Android shared storage or forwarding SSH agents. Use trusted source, package signatures and a separately authenticated release digest. Keep credentials out of shell history. passwd reads a TTY. It does not protect milk login.

A barreira real é a sandbox do aplicativo Android. Um programa convidado malicioso pode acessar dados do Termux. Não ofereça shell a terceiros nem compartilhe diretórios ou agentes SSH indiscriminadamente. Confira procedência, assinaturas e resumo por canal independente. Use passwd no terminal sem gravar senhas no histórico. A senha não protege milk login.

The installer restricts paths, links, member count, byte budget and target activation. A signed archive can still contain hostile programs. Stay in private storage. Keep .local and backups out of bug reports. Redact tokens, names, paths, IP addresses, screenshots, pacman logs and command arguments. Services should bind only to loopback. Other apps may access loopback. X11 clients on the same display may observe each other.

O instalador restringe caminhos, links, quantidade, tamanho e ativação. Arquivos assinados ainda podem conter programas maliciosos. Mantenha os dados privados. Remova nomes, IPs, tokens, caminhos e argumentos de relatórios. Outros aplicativos podem alcançar serviços locais. Clientes X11 do mesmo display podem observar uns aos outros.

For the open findings see [AUDIT](AUDIT.md). For confidential reporting see [SECURITY](../SECURITY.md). Consulte ambos antes de distribuir.
