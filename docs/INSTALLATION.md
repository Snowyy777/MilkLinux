# Installation / Instalação

## Development branch / Em desenvolvimento

On native ARM64 use private Termux storage. We recommend 3 GiB free. The installer builds locally when necessary. Use a different name to test alongside a previous checkout's installation. No existing guest is migrated. Read [the guide](NEXT.md) for offline use and updates.

No Termux ARM64 nativo use armazenamento privado. Recomendamos 3 GiB livres. A construção local é automática quando necessária. Use outro nome para testar junto de uma instalação anterior. Não há migração automática. Consulte [o guia](NEXT.md) para instalação offline e atualização.

```sh
pkg install git python proot curl gpgv tar gzip
git clone https://github.com/Snowyy777/MilkLinux.git
cd MilkLinux
./milk install
./milk login --name full
```

## Published tag / Tag publicada v0.1.0-alpha

Build the image locally from the source release. The public assets do not include a prebuilt filesystem. Use a new private Termux directory with at least 3 GiB free recommended. Para a primeira instalação, construa a imagem localmente. Use uma pasta privada do Termux. Recomendamos pelo menos 3 GiB livres.

```sh
pkg install git python proot curl gpgv tar gzip
git clone --branch v0.1.0-alpha https://github.com/Snowyy777/MilkLinux.git
cd MilkLinux
python3 -m builder.build && python3 -m scripts.check_image && ./milk install
./milk login --name full
```

### Local v0.1.0-alpha image / Imagem local v0.1.0-alpha

```sh
./milk install
./milk list
./milk login --name full
```

**English** — Run these commands from the MilkLinux project in private Termux storage on native ARM64. Keep the trusted ARM64 image and its SHA256SUMS in dist/. The installer selects milklinux-0.1.0-alpha-aarch64.tar.gz for this version, checks the exact manifest entry, extracts in private staging, provisions system accounts, keys and the Linux user, then tests Bash before activation. It never replaces the original rootfs. A missing, ambiguous or mismatched checksum stops installation. The checksum verifies integrity. Obtain the manifest from a trusted source. The candidate has no project signature.

**Português** — Execute os comandos na pasta do projeto no armazenamento privado do Termux ARM64. Com a imagem confiável e SHA256SUMS em dist/, o instalador seleciona milklinux-0.1.0-alpha-aarch64.tar.gz, verifica a entrada exata no manifesto e extrai em uma área privada. Configura contas, chaves e usuário e testa o Bash antes da ativação. A árvore original é preservada. Resumo ausente, duplicado ou incorreto interrompe a instalação. O resumo confirma a integridade. Obtenha o manifesto de uma fonte confiável. A candidata não possui assinatura própria.

## Installations / Instâncias

| Command / Comando | English | Português |
|---|---|---|
| `./milk install` | Create full with the milk user, or reuse it | Cria full com o usuário milk ou reutiliza a instalação |
| `./milk list` | Show installations and mark the default with * | Lista as instalações e marca a padrão com * |
| `./milk login` | Enter full when present, otherwise original | Entra em full se disponível, senão em original |
| `./milk login --name original` | Enter the pre-existing rootfs | Entra na árvore anterior |
| `./milk install --name lab --user dev` | Create another instance with a separate account | Cria outra instância com uma conta separada |
| `./milk run --name lab id -u` | Run in lab | Executa em lab |
| `./milk update --name full` | Synchronize and upgrade full | Sincroniza e atualiza full |

Use lowercase letters, numbers, underscores or hyphens, starting with a letter or digit, up to 32 characters. The reserved name original points to rootfs/. Other roots and settings live under .local/instances/NAME/. Each has its own package database, homes and session lock. They share the Termux application UID. Repeating install with the same image preserves existing users and settings. Use profile apply to add packages. A different image needs an unused name. Exit Bash with `milk logout`.

Use até 32 caracteres com letras minúsculas, números, sublinhado ou hífen, começando por letra ou número. O nome reservado original aponta para rootfs/. As demais instalações ficam em .local/instances/NOME/, cada uma com configuração, banco de pacotes, homes e trava de sessão próprios. Todas compartilham o UID do Termux. Repetir install com a mesma imagem preserva contas e ajustes. Acrescente pacotes com profile apply. Para uma imagem diferente use um nome livre. Saia do Bash com `milk logout`.

## Dependencies and external images / Dependências e imagens externas

On a new device, ensure Python 3.11+, PRoot, curl, gpgv and GNU tar are available. Allow at least 2 GiB free before each installation. Extra profiles need more space. Shared Android storage may prevent execution or links. No segundo aparelho ou em um ambiente novo, confira essas dependências e reserve pelo menos 2 GiB livres para cada instalação. Perfis adicionais exigem mais espaço. O armazenamento compartilhado do Android pode impedir execução e links.

```sh
uname -m
df -h .
pkg install python proot curl gpgv tar gzip
command -v gpgv
```

For a different path or HTTPS URL use `./milk install "$IMAGE" --sha256 "$TRUSTED_SHA256" --name lab` with an independently authenticated digest. Retry the same URL and name to resume. For a detached signature supply `--signature FILE --keyring TRUSTED.gpg`. An adjacent .sig on a local image requires a trusted keyring. First synchronization may warn about missing databases until update finishes.

Para outro caminho ou URL HTTPS use o comando acima com resumo autenticado de forma independente. Repita a URL e o nome para retomar o download. Para assinatura destacada informe os arquivos locais com --signature e --keyring. Uma assinatura .sig vizinha à imagem local exige chaveiro confiável. O primeiro update pode avisar sobre bancos ausentes até concluir a sincronização.

## Private data / Dados privados

`./milk backup --name full` writes an unencrypted private archive under the instance state directory. Keep its digest and host settings separately. `./milk restore "$PRIVATE_ARCHIVE" --sha256 "$PRIVATE_SHA256" --name recovered` needs an absent target. `./milk uninstall --name lab --deactivate` moves that rootfs under .local/ and prints its location. Close its sessions first.

O backup privado não tem criptografia e pode conter homes e chaves. Não publique. Guarde o resumo e as configurações do host separadamente. A restauração exige destino ausente. A desativação move a árvore selecionada para .local/ e informa o caminho. Feche as sessões da instância antes da operação.
