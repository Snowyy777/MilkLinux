# Troubleshooting / Diagnóstico

Start with `./milk info`, `./milk doctor` and optionally `./milk doctor --network`. The last command contacts Arch Linux ARM and the configured project mirrors. Nonzero status means a required check failed. Doctor applies no changes.

Comece por esses comandos. A opção de rede consulta o Arch Linux ARM e os espelhos do projeto. Código diferente de zero indica falha obrigatória. Doctor não altera arquivos para corrigir problemas.

| Symptom | Action / Ação |
|---|---|
|login exits 1|Check stdin with `test -t 0`, PAM policies/modules, account database and /dev/pts. Use `./milk login` for local identity. Verifique TTY, PAM e contas. A CLI seleciona a identidade local.|
|Bash missing despite file|Inspect ELF interpreter, owner execute bit and Termux LD_PRELOAD. Check `./milk run bash -c 'echo "$BASH_VERSION"'`. Confira loader e modo. Nunca use chmod recursivo.|
|DNS or TLS|Check Android connectivity, clock and `./milk config show`. If appropriate use `./milk config set dns termux`. Confira rede, relógio e resolvedores. Não desative TLS.|
|No Pacman or passwd|The original minimal tree has no full package database or shadow. Preserve it. Test a verified candidate separately. A base antiga é parcial. Não sobreponha outra imagem.|
|Invalid signatures|Check time, package hashes and trusted ARM keys before `./milk keys`. Revise chaves e horário. Nunca desative assinaturas.|
|Interrupted upgrade|Close sessions, inspect /var/log/pacman.log, pending.json under /var/lib/milk and lock owner. Use `./milk upgrade --resume` only when safe. Confira processos antes de retomar. Nunca apague trava automaticamente.|
|Low space|Run `df -h .`, then `./milk clean`. Deleting cache via --apply removes rollback files. A limpeza remove arquivos que podem ser úteis para reversão.|
|No X display|Verify app, socket and display. Use `./milk desktop check` with a running server. Confira aplicativo, socket e número do display.|
|Busy|Exit active shells and desktop processes. Encerre sessões pelo próprio shell. Não mate todos os processos Android.|

The original direct login returned 1 without a TTY. On a PTY the trace stopped at /dev/pts. Missing PAM policy and modules are separate blockers. The original cause cannot be inferred from status alone. See [audit](AUDIT.md).

O teste sem TTY reproduziu o código 1. Com PTY o rastreamento parou em /dev/pts. Também faltavam módulos e regras PAM. O retorno isolado não identifica a causa histórica.
