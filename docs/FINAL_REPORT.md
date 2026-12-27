# MilkLinux 0.2.0-alpha.1 · Relatório técnico / Technical report

**Candidata local, sem nova release.** A tag pública continua em [v0.1.0-alpha](https://github.com/Snowyy777/MilkLinux/releases/tag/v0.1.0-alpha). O código foi desenvolvido no mesmo projeto. A instalação original e a full foram preservadas. A versão do controlador pode ser diferente da versão Linux instalada. Para entrar na full existente pelo Termux, use `cd ~/MilkLinux && ./milk login --name full`.

**Local candidate, no new release.** The published version remains v0.1.0-alpha. Both original and full were preserved. The host controller and the installed guest have independent versions. Use [the current guide](NEXT.md) for a fresh installation or a separate named test.

## Evidência / Evidence

- **Termux ARM64.** Android API 35, páginas de 4 KiB. A CLI 0.2.0-alpha.1 abriu a full 0.1.0-alpha em PTY com UID 1000, no home, e saiu com código zero. DNS, TCP e dois mirrors responderam. Doctor amplo com 26 verificações aprovadas e quatro opcionais ausentes nessa instância (Termux:X11 com utilitários convidados, GLX, VNC e Termux:API). The full guest passed a real PTY login, home, version, networking and clean exit checks. The four optional checks are instance-specific.
- **Imagem / Image.** O construtor conferiu assinaturas e hashes de 114 pacotes fixados. Inspeção de 11 arquivos personalizados, 114 registros e ausência de credenciais de usuário na imagem. Instalação temporária repetida, shell, senha via PTY, grupo, remoção de conta com preservação de arquivo e `pacman -Dk` passaram. Bancos de sincronização ausentes antes da primeira atualização. The disposable installation passed local database, account and home preservation checks. The remote sync databases are initially empty.
- **Migração / Migration.** Os 57 testes locais passaram, incluindo falha injetada e bloqueio de destinos redirecionados. Uma segunda instalação temporária offline usou a imagem nova com os arquivos de personalização da tag anterior e configuração de teste no esquema 1. Interrompemos a migração, retomamos com o mesmo conteúdo e verificamos conta, arquivo no home, versão na sessão e Pacman. This exercised overlay recovery on a disposable guest with tagged files. Neither existing installation was migrated. The test did not change the base package versions.
- **CI.** [0ce2bae on Linux and native ARM64](https://github.com/Snowyy777/MilkLinux/actions/runs/52161784564) passed with 57 tests in the checkout and extracted source archive, 46% combined branch and statement coverage in the selected modules, signed Pacman package installation, upgrade and removal, image construction and private staging. [Android Manager](https://github.com/Snowyy777/MilkLinux/actions/runs/52124097803) passed debug build and lint. Sem upload do APK ou teste de instalação do Manager no aparelho. Linux CI does not establish Android compatibility.
- **Dados / Data.** O pacote de fontes foi comparado com uma segunda execução de git archive, conferido contra a lista do Git e testado após extração. As duas listas de somas passaram pela verificação com chave Ed25519 descartável e rejeitaram alterações. Test-only signatures confer no project identity. No production key was generated. See [release notes](RELEASE.md).
- **Gráficos e áudio / Graphics and audio.** Openbox abriu em Termux:X11 a 1280×1024 no laboratório. O painel tint2 registrou erro de socket. A central Tk e a Loja abriram em português a 990×640 e exibiram a versão da instância e a busca real por Bash. O servidor X11 encerrou ao final. Houve um aviso de leitura de parâmetro do driver Mali. Mesa usou llvmpipe por software. PulseAudio aceitou PCM silencioso com avisos de D-Bus. The Tk interface retrieved system information and Pacman search results. Software rendering and silent PCM do not establish GPU acceleration or audible playback. See [device matrix](COMPATIBILITY.md).
- **Desenvolvimento / Development.** Sete edições compartilham uma base. O laboratório executou Python, Bash, Assembly AArch64, SQLite em memória, instalação e remoção do Nano pela Store e serviço Python local com HTTP 200, reinício e parada. Seven editions share one base. Other database and server adapters, full toolchains and alternative desktop sessions require additional tests.
- **Desempenho / Performance.** A mediana de cinco inicializações pela rota curta mudou de 708,9 ms para 631,9 ms, e o pico de RSS dos filhos passou de 17.436 para 17.572 KiB. São amostras pequenas. These measurements do not demonstrate energy or memory savings. See [measurements](PROGRESS.md).

## Limites / Open gates

- O SBOM CycloneDX registra 114 pacotes. Das 105 receitas distintas, três conferiram com os registros de compilação. Quatro arquivos de duas receitas foram obtidos e verificados. Não há liberação para redistribuir a imagem. [Source review](REDISTRIBUTION.md) remains open for 102 recipe mismatches, further patches, notices and package-specific obligations. The [security review](SECURITY.md) covers the nine CVEs identified by the name-based scan only.
- A imagem permanece local, sem promessa de reprodução byte a byte. Canais exigem catálogo assinado e confiança fornecidos separadamente. O repositório de pacotes foi testado em laboratório. Site gerado localmente. No binary release, public package server, official signing key, Pages deployment, APK or automated community posts.
- Continuam pendentes os testes do aplicativo Android, API com permissões, VNC, outros desktops, entrada física, áudio audível e aceleração Mali. Sem suporte validado a ARMv7, x86_64 ou Box64. PRoot compartilha as permissões do Termux. **PRoot does not provide strong isolation.**

---

# MilkLinux v0.1.0-alpha · Relatório técnico / Technical report

## Publicação / Publication

[GitHub pre-release v0.1.0-alpha](https://github.com/Snowyy777/MilkLinux/releases/tag/v0.1.0-alpha) · [94a4941](https://github.com/Snowyy777/MilkLinux/commit/94a4941c9221244aecd5a67653245d7e22ff6623) · [Linux](https://github.com/Snowyy777/MilkLinux/actions/runs/52119275365) · [Linux + ARM64](https://github.com/Snowyy777/MilkLinux/actions/runs/52119276206) · [Tag](https://github.com/Snowyy777/MilkLinux/actions/runs/52119593404)

**Português.** A pré-release distribui o código sob MIT e os metadados dos 114 pacotes. Os três workflows acima passaram. A reconstrução no Termux e o CI ARM64 passaram pela instalação temporária, Pacman, senha, grupos, remoção de conta e preservação do home. Os 23 testes passaram no projeto e no arquivo de fontes extraído. Os seis anexos públicos foram idênticos entre o aparelho, o CI e o download pelo GitHub. O SHA-256 do arquivo de fontes é `225cc90d44d7c0524632e9580cea5f148f7d298ca8ff1978592d515453602c7e`. A imagem local reconstruída teve resumo diferente da candidata anterior. Não há garantia de reprodução binária. A [revisão de redistribuição](REDISTRIBUTION.md) mantém o rootfs fora da publicação. Assinatura do projeto, gráficos e áudio continuam pendentes.

**English.** The source pre-release ships original MIT material and metadata for 114 packages. All three linked runs passed. Temporary installation, Pacman, password, group, account removal and home preservation checks passed on Termux and on ARM64 CI. All 23 tests passed in the checkout and from the extracted source archive. All six attachments matched across device, CI and public downloads. The local image hash differed from the earlier candidate. Byte-for-byte image reproducibility is unproven. The [redistribution review](REDISTRIBUTION.md) excludes the rootfs. Project signing, graphics and audio validation remain open.

## Candidata anterior / Earlier local candidate

**Registro histórico da validação local anterior à publicação.** Não houve push, publicação, tag, reinstalação ou substituição da base privada. Os commits registram as etapas de trabalho. Um commit não certifica todos os critérios de uma fase.

## Resultado no aparelho

- Termux, Android API 35, AArch64, páginas de 4096 bytes. Havia somente uma árvore de aproximadamente 12 MiB, sem Git, lançador, Pacman, shadow, módulos PAM ou permissões de execução adequadas. Não havia histórico verificável de pacotes. Inicializado Git local com exclusões. O diretório rootfs continua privado.
- PRoot 5.1.107.106 e ferramentas de verificação foram extraídos em .local, com índice do Termux autenticado e SHA-256 conferido. Não houve instalação global. A CLI prefere o PRoot do PATH. A árvore original recebeu permissões de execução para binários e loader, configuração de nome, resolução, shell e identidade. Foram acrescentados arquivos ausentes de glibc, tzdata e shadow verificados. Nenhuma conta ou home existente foi alterado.
- O init.c original podia criar dois shells e devolver sucesso após falha. O fonte foi corrigido. O ELF legado permanece inativo. A sessão inicia Bash no PRoot e repassa o código de saída. O login tradicional retornou 1 sem TTY. O teste com PTY ficou em /dev/pts e foi interrompido. Faltavam regras e módulos PAM. A conclusão está limitada a esses fatos. O login da CLI seleciona uma identidade sem solicitar senha. Um processo do Termux pode selecionar root simulado.
- Testes reais na base privada confirmaram Bash 5.3.9, UID 1000, diretório inicial, UTF-8, versão, saída 23, login em PTY e logout. DNS, TCP e os dois espelhos HTTPS passaram. Criação e remoção de conta usaram binds temporários para /etc e /home. O diagnóstico da árvore privada retorna 1 por Pacman ausente, chaveiro indisponível e suporte incompleto a senhas. Há aviso gráfico. Não se fabricou banco de pacotes nem se converteu a base pessoal.
- Cinco execuções de inicialização mediram mediana de 669,3 ms e máximo de RSS de filhos de 17.820 KiB na árvore de 17.904 KiB. É uma amostra de um dispositivo. Consulte [medições](PERFORMANCE.md).

## Evidência por fase

| Fase | Implementação e evidência | Pendência de aceitação |
|---|---|---|
|0|Inventário, arquitetura, Git, continuidade e auditoria|Inventário inicial registrado|
|1|Sessões, grupos, senha e home exercitados em árvore descartável|PAM e Pacman incompletos na árvore original|
|2|Versão, logo, MOTD, tema e identificação testados no Bash|Renderização Fastfetch e gráfica|
|3|CLI, 20 perfis, migração e diagnóstico|Aplicar todos os perfis em aparelhos diversos|
|4|Construtor, lock, download retomável, verificação e instalação temporária|Comparar dois builds independentes do mesmo código e testar interrupção real de rede|
|5|Chaves, política assinada, atualização, histórico e receita local|makepkg, atualização com troca de versões e recuperação real pós-interrupção|
|6|Pacman -Si encontrou as dependências declaradas. lowmem instalou Nano 9.4|Executar todas as toolchains. C# usa Mono|
|7|Código para X11, Openbox, XFCE, LXQt, DPI e áudio via socket|Sessões visuais, teclado, áudio e GPU em hardware|
|8|Medições reais e perfil lowmem|Outras versões Android, aparelhos e páginas de 16 KiB|
|9|17 testes, auditoria estática, inventário e triagem dos avisos|Revisão independente e cobertura contínua|
|10|Workflow Linux e ARM, lint e smoke local|Execução real no GitHub Actions|
|11|Referência em inglês e português, licença MIT proposta para material original|Ratificação da licença e revisão por leitores|
|12|Templates, roteiro de demonstração, manutenção e processo de lançamento|Habilitar canal privado e revisar materiais antes de publicar|
|13|Artefatos locais e instruções de verificação|Assinatura do projeto, revisão de fontes correspondentes e autorização explícita|

## Testes e regressões

Os testes convencionais executam a CLI, validam migração, argumentos, conta protegida, locks, desativação, preservação de home, restauração, hashes e arquivos maliciosos. Alguns subprocessos são simulados. Passaram Ruff, ShellCheck, compilação sintática C, actionlint via entrada padrão com linters externos separados, sintaxe do PKGBUILD, XML, JSON, links internos e git fsck. O teste gráfico não foi executado. O actionlint Linux falhou ao buscar um executável externo no Android. O lint do workflow foi repetido com essa busca desativada e o ShellCheck foi executado diretamente.

Na árvore ARM descartável, pacman-key gerou confiança local, pacman -Syu sincronizou três bancos sem atualizações disponíveis e o perfil lowmem instalou um pacote assinado. Pacman -Dk passou. O primeiro -Qk excedeu 90 segundos sob carga. A repetição completou 115 pacotes com zero arquivos ausentes. useradd, usermod, passwd via pseudoterminal e userdel foram exercitados sem registrar senhas. O instalador foi corrigido para provisionar os grupos do sistema, ajustar diretórios sob /usr e preservar o prompt.

Riscos remanescentes incluem mudanças de mirrors rolling, custo de ptrace, restrições Android, UID real compartilhado e perda de processos em segundo plano. A cópia pré-atualização cobre configurações e inventário, sem reversão automática de pacotes. Backups privados incluem dados sensíveis e não são criptografados. A [auditoria](AUDIT.md) detalha limites e triagem das dependências.

## Artefatos

A imagem limpa tem 210.950.711 bytes e SHA-256 `fb7fa1f7470547378b8353c6370f14353df11a45bae0a14b283b861129836d76`. O verificador confirmou os nove arquivos de personalização, 114 registros de pacotes, manifesto e as políticas de dados privados examinadas. A imagem não é uma cópia do rootfs existente. O instalador cria as chaves locais e a conta após extração. As assinaturas dos pacotes são upstream. A candidata não tem assinatura do mantenedor.

Consulte [notas de lançamento](RELEASE-0.1.md), [instalação](INSTALLATION.md) e [processo de manutenção](MAINTENANCE.md). O diretório dist contém a candidata local. Use `(cd dist && sha256sum -c SHA256SUMS)` para verificar integridade. Confirme o resumo por canal independente. Não publique sem aprovação.

## English summary

The private Termux environment was preserved and repaired in place. The original unattended login issue was reproduced without a TTY and a separate PTY test stalled. The launcher directly selects a simulated user and starts Bash. The original tree still lacks Pacman and complete password support. No safe automatic conversion from untracked binaries was attempted.

A separate ARM64 candidate was built from 114 individually verified packages. The host controller, profile index, installer, diagnostic tools, update log and code for optional desktops are present. Seventeen conventional tests passed. On a disposable device tree we tested account management, PTY password changes, preservation of home files, a full repository sync, signed Nano installation and package database consistency. The benchmark covers the legacy shell on one API 35 device only.

The candidate remains unpublished. Open gates include real graphics and audio, other Android configurations, full toolchain testing, CI execution, independent rebuild comparison, redistribution and corresponding-source review, trusted project signatures and authorization. See [release notes](RELEASE-0.1.md) for files and limits.

## Final device run / Execução final

The complete builder and matching image smoke test returned zero on this ARM64 device. The final archive passed the controller installation twice in a disposable workspace, including idempotent reuse, pacman -Dk, UID and home validation, account creation, interactive password setting, supplementary group change, account removal and preservation of a test file. No project signing key was generated.

O construtor completo e a instalação da imagem final passaram no dispositivo. A segunda chamada reutilizou a árvore descartável. Foram verificados banco Pacman, UID, home, senha, grupos, remoção da conta e conservação de arquivo. Não foi criada chave de assinatura de versão. O inventário THIRD_PARTY.tsv contém as licenças declaradas dos 114 pacotes.

## Named installations / Instalações nomeadas

Follow-up on the same Termux device. The controller now uses the matching ARM64 release and SHA256SUMS in dist/ automatically. The full image is installed under .local/instances/full/rootfs/. The original rootfs remained unchanged. The default login opens full. Use `./milk login --name original` for the earlier tree. The new regression suite passed all 23 tests.

A correção do instalador foi validada no mesmo aparelho. `./milk install` criou full ao lado de original e uma segunda execução preservou a instalação. `./milk login --name full` abriu a sessão interativa do usuário milk em /home/milk. Os três repositórios foram sincronizados e os 114 pacotes passaram pela verificação de consistência do banco. Criação de conta temporária, grupo, login, senha interativa e remoção passaram. A árvore original permaneceu com o mesmo resumo agregado dos arquivos. O diagnóstico da instância full passou com aviso de X11 opcional.
