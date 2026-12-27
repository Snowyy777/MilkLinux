# Installation / Instalação

## English

Keep each checkout in private Termux home storage. Shared Android storage can reject Unix modes, links and execution. The installer requires native aarch64, a trusted controller checkout, Python 3.11+, PRoot, curl, gpgv, tar and at least 2 GiB free. On a new host with permission to install packages, prepare Termux with the commands below. No web installer is piped into a shell.

```sh
uname -m
df -h .
pkg install python proot curl gnupg tar
command -v gpgv
```

An existing tree needs no installation. Start with `./milk doctor --network` and `./milk login`. If the project is elsewhere, run its controller by absolute path. Prepare a clean checkout for new installs. Obtain the candidate image and independently authenticated SHA-256 from a trusted builder. Set IMAGE to its absolute path or HTTPS URL and TRUSTED_SHA256 to the lowercase digest. An adjacent .sig for a local file is checked. For remote images supply the detached signature as a local file with `--signature FILE --keyring TRUSTED.gpg`. This candidate has no project release signature. Never trust a checksum supplied only by an untrusted download location.

```sh
./milk install "$IMAGE" --sha256 "$TRUSTED_SHA256" --name dev --profile minimal
./milk run id -u
./milk doctor --network
./milk login
```

The installer verifies before launching guest code, initializes the local keyring and system users, creates the chosen account and tests Bash before activating the tree. The selected name must be lowercase. A matching completed install is reused. Other existing trees are refused. Retry the same URL after interruption to resume a partial download. Stale .milk-install-* folders from abrupt termination require manual inspection. Do not remove an active staging directory. A fresh minimal image may warn about absent sync databases until `./milk update`.

## Português

Use o armazenamento privado do Termux em ARM64, com pelo menos 2 GiB livres e as ferramentas acima. Armazenamento compartilhado pode impedir execução e links. Em uma instalação existente, comece com `./milk doctor --network` e `./milk login`. Para instalar em pasta nova, use o código verificado e defina IMAGE com caminho absoluto ou URL HTTPS e TRUSTED_SHA256 com o resumo em letras minúsculas autenticado por canal independente. A candidata local não possui assinatura própria. Para assinatura destacada informe `--signature ARQUIVO --keyring CHAVEIRO.gpg` com arquivos locais confiáveis. Um .sig vizinho da imagem local também exige chaveiro.

O instalador verifica a imagem, inicializa chaves e grupos, cria a conta em minúsculas e testa o Bash antes da ativação. Repetir a mesma instalação concluída é seguro. Outra árvore existente bloqueia a operação. Repita a URL para retomar um download. Após encerramento abrupto, verifique pastas .milk-install-* com cuidado. Não remova uma área ativa. Rode `./milk update` para sincronizar os bancos da imagem mínima.

## Private data / Dados privados

`./milk backup` creates an unencrypted, private tar in .local and prints its digest. Close sessions first. Keep the digest separately. `./milk restore "$PRIVATE_ARCHIVE" --sha256 "$PRIVATE_SHA256"` only restores into an absent rootfs. Preserve host settings separately. `./milk uninstall --deactivate` moves the full tree within .local. To reactivate, move that exact directory back to rootfs with no active session and no existing rootfs.

O backup é privado, sem criptografia, inclui homes e chaves e exclui conteúdo temporário de tmp, run, dev e proc. Não publique. Guarde o resumo e a configuração do host separadamente. A restauração só aceita destino ausente. Desativar preserva toda a árvore. Para reativar, devolva o diretório indicado a rootfs apenas sem sessões e sem destino existente.
