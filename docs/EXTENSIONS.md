# Local extensions / Extensões locais

Inspect the local JSON and its author before running anything. A checksum binds approval to reviewed bytes, not to a maintainer identity. No URL loading, plugin import or automatic startup occurs. PRoot shares the host UID. Treat any command as code with access to Termux. Use the example with MilkLinux 0.2.

Leia o JSON e verifique sua origem. O resumo protege os bytes revisados e não certifica autoria. Não há busca remota ou execução automática. Trate comandos como código com acesso ao Termux. O exemplo requer MilkLinux 0.2.

```sh
cat extensions/example.json
./milk extension check extensions/example.json
./milk extension run extensions/example.json --sha256 "$(sha256sum extensions/example.json | cut -d' ' -f1)"
```

For automated use pin an independently reviewed digest. For every local manifest provide `api` 1, `requires` matching the major.minor host version, a lowercase `id`, a three-part numeric `version`, `kind` and `data`. Use only the fields shown. Em automações fixe o resumo revisado. A versão exige três números, o id começa em letra minúscula e requires indica a série do controlador.

|kind|data|Operation / Operação|
|---|---|---|
|command|argv array|Guest executable and literal arguments / programa e argumentos literais|
|diagnostic|tool|Check /usr/bin / verificar ferramenta|
|profile|packages array|Signed Pacman transaction / transação Pacman|
|integration|action|One explicit status, device, battery or sensors request / consulta única|
|service|port|Foreground Python loopback HTTP server / HTTP local em primeiro plano|
|theme|theme, layout, pointer, screen|Apply existing palette and settings / combinar preferências existentes|
|template|file, content|Create one new project under the guest home / criar projeto novo no home|
