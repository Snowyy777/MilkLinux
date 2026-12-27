# Development / Desenvolvimento

Use a separate checkout for experiments. Host code requires Python 3.11+ and standard-library modules. Run the commands below at the source root. Conventional tests use temporary directories, mock selected subprocesses and never install over the private tree. The device smoke script expects an existing environment. The image test requires the build outputs, PRoot and native ARM64. It creates and removes a temporary tree.

Experimente em checkout separado. O controlador exige Python 3.11+ e biblioteca padrão. Os testes convencionais usam diretórios temporários e simulam alguns processos. O teste Termux exige uma instalação existente. O teste da imagem precisa dos artefatos, PRoot e ARM64 nativo e descarta a árvore temporária.

```sh
python3 -m unittest discover -s tests -v
shellcheck branding/milk.sh desktop/session.sh scripts/termux-smoke.sh
cc -Wall -Werror -fsyntax-only core/init.c
bash scripts/termux-smoke.sh
python3 -m tests.image_smoke
```

## Tools / Ferramentas

Preview with `./milk dev NAME`. Add `--apply` only when ready for a full Pacman upgrade and package installation. Login again for environment variables. Recipes below run inside Bash. Network listeners are never started by the installer. Use a non-sensitive empty directory for the local HTTP example.

Veja o plano com `./milk dev NOME`. Acrescente `--apply` para atualizar e instalar. Reabra o login para carregar variáveis. Os exemplos rodam no Bash. Nenhum serviço é iniciado pelo instalador. Use o servidor HTTP em pasta vazia sem dados privados.

| Profile | Example / Exemplo |
|---|---|
|minimal, lowmem|Bash, `make -j1` when installed / quando instalado|
|developer, git, editors|`git init`, `vim main.c`, `nano`|
|python|`source ~/.milk-venv/bin/activate` after dev --apply / após dev --apply|
|cpp|`cc main.c -o app`, `c++ main.cpp -o app`, `cmake -S . -B build -G Ninja`|
|assembly|`as main.s -o main.o` (AArch64)|
|csharp|`mcs Main.cs && mono Main.exe` (Mono, limited modern C# / C# moderno limitado)|
|rust, go|`cargo new demo`, `go mod init example.local/demo`|
|web|`node --version`, `npm init`|
|java|`javac Main.java && java Main`|
|database, server|`sqlite3 dev.db`, `python -m http.server --bind 127.0.0.1 8000`|
|fetch|`fastfetch --config /etc/xdg/fastfetch/config.jsonc`|

See profiles/index.json for exact dependency names. Add a profile there with packages and env. Prefer small sets. Run profile validation and check names with pacman -Si before review. A package being listed does not guarantee runtime compatibility.

A lista exata fica em profiles/index.json. Para criar um perfil, defina packages e env, valide e consulte pacman -Si. A presença no espelho não garante execução.
