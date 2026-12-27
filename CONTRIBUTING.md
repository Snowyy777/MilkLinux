# Contributing / Contribuição

1. Read AGENTS.md, docs/PROGRESS.md and docs/DEVELOPMENT.md. Pick a small item from docs/COMMUNITY.md. Reproduce the symptom in a disposable tree.
2. Keep the change focused. Add a failing regression test, fix the problem and update English and Portuguese docs. No automatic services or signature bypasses.
3. Run unit tests and ShellCheck. For device work include Android API level, architecture, page size and actual commands. Clearly label untested paths.
4. Review git diff --cached for credentials and generated files. Propose one focused pull request. Do not attach an installed filesystem. Follow SECURITY.md for vulnerabilities.

1. Leia AGENTS.md, docs/PROGRESS.md e docs/DEVELOPMENT.md. Selecione uma tarefa em docs/COMMUNITY.md e reproduza o problema em ambiente descartável.
2. Faça uma mudança focada com teste de regressão e documentação nos dois idiomas. Preserve assinaturas. Evite serviços automáticos.
3. Execute testes e ShellCheck. Registre API Android, arquitetura, tamanho de página e comandos reais. Identifique o que não testou.
4. Confira git diff --cached antes de propor um PR. Não inclua credenciais nem rootfs. Use SECURITY.md para vulnerabilidades.

New original contributions are intended for the project MIT license. Preserve notices on third-party code. Contribuições originais seguem a licença MIT proposta. Preserve avisos de terceiros.
