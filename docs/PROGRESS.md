# Development log / Registro

Read the last entry first. Leia a última entrada para retomar. Entries record work, not blanket acceptance.

## 0 · Inventário concluído
- AGENTS.md, .gitignore, docs/{AUDIT,ARCHITECTURE,ROADMAP,PROGRESS}.md. Git local iniciado. rootfs privado preservado.
- df, du, file, readelf, inspeção PAM, PATH e contas. 4,4 GiB livres. Sem Pacman ou PRoot global. PRoot e ShellCheck locais verificados. Falha TLS no host os.
- Próxima ação: reparar os bits de execução dos ELF identificados, testar login com e sem TTY e iniciar Bash via PRoot.

## 1 · Core parcial
- core/runtime.py, core/init.c, configs/{mirrorlist,pacman.conf}. Corrigido init.c local, sem substituir o ELF inativo. chmod u+x em bin e loader, sh relativo, hosts, nsswitch, resolv e configuração Pacman no rootfs. Sem LD_PRELOAD do Termux.
- clang -Wall -Werror -fsyntax-only passou. PRoot local 5.1.107.106 abriu Bash 5.3.9 com UID 1000, locale C e propagou saída 23. DNS + TCP para archlinuxarm.org:443 passou. login sem TTY retornou 1, com PTY parou em /dev/pts e foi encerrado após 39s. Sem prova de causa histórica única. Bash direto seleciona identidade, não autentica.
- Pendentes shadow, PAM, Pacman e tzdata ausentes na base privada. Próximo: identidade e shell interativo.

## 2 · Identidade aplicada
- branding/*, core/overlay.py, perfil local estendido sem remover o PATH. Bash -lc confirmou ID e versão. ShellCheck do tema. Fastfetch pendente por ausência do binário.
- Próximo: CLI, configurações, diagnóstico e perfis.

## 3 · CLI parcial
- milk, cli/*, core/{config,doctor}.py, configs/default.json, profiles/index.json. Migração 1→2. doctor --network confirmou DNS, inicialização e ambos espelhos HTTPS. Retorno 1 esperado por falta de Pacman, useradd e keyring. printf é apenas builtin nesta base, bash -c preservou argumento literal.
- Perfil apply e ciclo de vida dependem das fases 4–5. Próximo: construir imagem separada a partir do core assinado, sem copiar rootfs.

## 4 · Construção em validação
- builder/* e installer/*, cli/main.py. 114 pacotes (107 MiB de cache) obtidos de fl.us por HTTPS, validados por SHA-256 e gpgv com fingerprint oficial. Core/extra consultados separadamente. Chave ASCII verificada antes de converter para gpgv. .local/stage é área de teste limpa, .local/build.log registra execução. Tentativa de install com arquivo inexistente recusada antes da leitura pela presença do rootfs.
- Imagem só aceita após bootstrap e teste de instalação. Próximo: implementar transações Pacman e resolver eventuais erros de bootstrap.

## 5 · Transações implementadas, validação pendente
- core/packages.py, cli/main.py, packages/milklinux-branding/PKGBUILD, scripts/stage-package.py. Atualização integral -Syu, trava e retomada explícita, registros e cópias de configurações pequenas. Overlay lê checkout confiável, sem baixar código. Repositório próprio desligado.
- milk update recusou corretamente ausência do Pacman. O estágio ainda extrai pacotes. Próximo: assistente e perfis de desenvolvimento.

## 6 · Perfis opcionais
- profiles/index.json, core/development.py, cli/main.py. milk dev python e server exibiram planos sem instalar ou iniciar serviços. Disponibilidade de cada SDK no espelho ARM e execução de compiladores ainda pendentes.
- Próximo: X11 opcional sem publicar sockets TCP.

## 7 · X11 parcial
- desktop/*, profiles/index.json, core/overlay.py, cli/main.py. Sessões opcionais, papel de parede vetorial original, DPI e resolução. ShellCheck passou. milk desktop check informou perfil ausente na instalação pessoal.
- Próximo: medir custo de sessões e acompanhar bootstrap. Sem comprovação de vídeo, áudio ou GPU.

## 8 · Medições locais
- scripts/benchmark.py, docs/PERFORMANCE.md, cli/main.py. Medianas de 766,0 e 658,3 ms na árvore mínima. Sem extrapolação. builder/build.py corrigido após Pacman rejeitar --nohooks. Hooks isolados por bind só durante o bootstrap com --dbonly.
- Próximo: validar banco gerado e escrever testes de regressão e segurança.

## 9 · Testes e segurança, revisão aberta
- tests/*, scripts/audit.py, docs/AUDIT.md, core/runtime.py, cli/main.py, installer/* e branding/milk.sh. 14 testes passaram. Imagem produzida, banco de 114 pacotes validado. Smoke real inicial passou. Pacman -Syu, perfil lowmem, nano 9.4 e -Dk passaram em .local/stage. -Qk excedeu 90 s. Seis avisos por nome requerem triagem.
- Ajustes de sysusers, permissões e logout interativo. Repetição em .local/smoke2.log. Próximo: CI ARM64 separada dos testes Termux e verificação final.

## 10 · Automação local e CI preparada
- .github/workflows/ci.yml, scripts/release.py, scripts/termux-smoke.sh. Pipeline Linux e disparo manual ARM com commits fixados, sem publicação. Termux smoke e ShellCheck passaram. GitHub Actions não executado.
- Próximo: documentar uso e restrições em dois idiomas, acompanhar smoke2.log.

## 9–10 · Reteste no dispositivo antes da documentação
- docs/AUDIT.md, docs/PERFORMANCE.md, tests/{image_smoke,password_probe}.py, profiles/index.json e core/development.py. Segunda instalação passou. Senha em PTY verificada separadamente em conta descartável. -Qk passou com 115 pacotes. Mono substituiu dotnet-sdk indisponível. -Si confirmou todos os pacotes declarados.
- Base pessoal agora com UTF-8, fusos e ferramentas useradd/usermod/userdel ausentes, sem substituir arquivos. UID e logout com TTY passaram. Próximo: concluir manuais bilíngues, repetir smoke integrado e preparar candidata.

## 11 · Documentação bilíngue
- README.md, README.pt-BR.md, LICENSE, CONTRIBUTING.md, CODE_OF_CONDUCT.md, SECURITY.md, CHANGELOG.md e docs/{INSTALLATION,COMMANDS,DEVELOPMENT,COMPATIBILITY,TROUBLESHOOTING,BUILDING,PACKAGING,SECURITY,FAQ}.md.
- MIT proposta só para material original. Receita local preparada e bash -n passou. makepkg ainda não executado. Próximo: templates, comunicação e processo público. Teste integrado em .local/final-smoke.log.

## 12 · Materiais preparados
- .github/ISSUE_TEMPLATE/*, .github/PULL_REQUEST_TEMPLATE.md, docs/{COMMUNITY,MAINTENANCE}.md. Comunidades verificadas, proposta de descrição, demonstração e captura de telas reais. Nenhuma publicação ou contato. O smoke integrado com senha passou.
- Próximo: conferir segurança e consistência, executar testes disponíveis e preparar os artefatos locais da fase 13.

## 13 · Candidata em construção
- builder/build.py, core, cli, installer, desktop, scripts/check_image.py, scripts/release.py, .github/workflows, .gitignore, ruff.toml e tests. Validação de identidade da imagem, manifesto, credenciais, lock, licença e checksums. Formatação Python revisada. 17 testes passaram, Ruff, ShellCheck, cc, actionlint via stdin e probes Termux passaram. doctor --network informa Pacman e senhas incompletos na base pessoal.
- Reconstrução final a partir de cache assinado em .local/final-build.log. Teste após construção em .local/artifact-smoke.log. A árvore descartável anterior foi removida. Próximo: conferir ambos logs, rodar python3 -m scripts.check_image, registrar evidências e gerar pacote de fontes a partir de HEAD.

## 13 · Candidata local v0.1.0-alpha, aceitação pública pendente
- docs/{FINAL_REPORT,RELEASE,AUDIT,PACKAGING}.md e scripts/{release,licenses}.py. Licenças declaradas de 114 pacotes inventariadas. Nove CVEs triadas por versão. Build e instalação final com senha, grupos, idempotência e home preservado passaram no aparelho. Logs em .local/{final-build,artifact-smoke,tests,doctor-final}.log. Foram removidos apenas estágios de teste criados nesta execução. Cache de pacotes verificados mantido para reconstrução. Git local sem publicação.
- Imagem final fb7fa1f7470547378b8353c6370f14353df11a45bae0a14b283b861129836d76. Verificação do arquivo confirmou nove personalizações, metadados, credenciais ausentes nas contas e 114 registros de pacotes. O pacote de fontes e os resumos são produzidos com python3 -m scripts.release após o commit para evitar referência circular.
- Ao retomar, confira primeiro (cd dist && sha256sum -c SHA256SUMS) e compare dist/REVISION com git rev-parse HEAD. Se faltar apenas o pacote de fontes, execute python3 -m scripts.release em checkout limpo com o cache verificado. Não reinstale a árvore privada.
- Próxima ação de aceitação: testar em checkout descartável com aplicativo Termux:X11 disponível, aplicar somente o perfil desktop e validar desktop openbox, DPI, entrada, saída e logs. Pendências adicionais em docs/FINAL_REPORT.md. Não publicar sem autorização explícita, revisão de licenças e assinatura do responsável.

## Correção pós-candidata · Instalações nomeadas validadas no Termux
- core/instances.py, core/runtime.py, core/doctor.py, cli/main.py, desktop/__init__.py e installer/lifecycle.py. A proteção do rootfs foi mantida. install seleciona full quando nenhum nome é informado, confere dist/SHA256SUMS e publica a árvore após os testes de inicialização. --name escolhe a instalação e --user a conta. As configurações e travas de sessão ficam separadas. README nos dois idiomas e docs/{ARCHITECTURE,COMMANDS,FAQ,INSTALLATION,RELEASE,FINAL_REPORT}.md atualizados.
- ./milk install executado com a imagem fb7fa1f7… em .local/instances/full/rootfs. Repetição idempotente. ./milk list exibe original e full. ./milk login --name full em PTY abriu milk com UID 1000 em /home/milk. Logout retornou 0. Pacman -Syu sincronizou core/extra/alarm, sem atualizações pendentes. -Dk não apontou erros. 114 pacotes. Conta temporária UID 1001 criada, adicionada ao grupo users, login e senha interativa testados. Conta removida, preservação do home conferida e dados temporários do teste limpos. Hash agregado dos arquivos da árvore original permaneceu igual. ./milk run --name original id -u devolveu 1000.
- tests/{image_smoke,test_instances,test_milk}.py. 23 testes passaram, incluindo instâncias adicionais em diretórios temporários, proteção contra symlinks, configuração e locks independentes e rejeição de hashes alterados. Ruff, ShellCheck e smoke Termux passaram. doctor --name full --network retornou 0, com aviso apenas de X11 opcional. A árvore pessoal continua sem Pacman. Não há instalação ou migração pendente para entrar em full.
- Próxima ação de validação opcional: testar X11 em outra instância de teste quando o aplicativo estiver disponível. Não publicar sem autorização. A imagem permanece igual e o arquivo de fontes em dist é gerado a partir do commit da correção.

## v0.1.0-alpha · Preparação pública / Public preparation

- Autorizada publicação do código e dos artefatos aprovados. Auditoria dos 17 commits iniciais, 78 arquivos rastreados e 151 conteúdos históricos. Os dois alertas do Gitleaks correspondem ao resumo SHA-256 público do chaveiro verificado em builder/sources.py. A verificação complementar identificou o prompt literal em tests/password_probe.py. Nenhum segredo identificado. Autoria pública com endereço noreply, sem reescrever histórico. Exclusões ampliadas em .gitignore.
- README.md, README.pt-BR.md, CHANGELOG.md, CONTRIBUTING.md, docs de instalação, construção, manutenção e lançamento, docs/REDISTRIBUTION.md, scripts/release.py e CI atualizados. MIT confirmada para o material original. Inventário dos 114 pacotes não substitui fontes correspondentes. A pré-release e o CI excluem o rootfs. Upload limitado a fontes e metadados de dist/public/.
- Verificações locais passaram em 23 testes, Ruff, ShellCheck, sintaxe C, actionlint e sessão Termux. Gráficos pendentes. Repositório público Snowyy777/MilkLinux criado com origin, descrição e tópicos. Próxima ação: acompanhar o CI e concluir o teste da imagem local antes da pré-release de fontes. Conferir a execução real no GitHub, sem inferir suporte Android a partir do CI.

## CI · Sondas do Termux / Termux probes

- A imagem ARM64 local reconstruída (6ec0be0e… em dist/) passou pela verificação das nove personalizações e dos 114 pacotes. O teste temporário de instalação, repetição, Pacman, senha, grupos e preservação de home passou. As instalações existentes foram mantidas.
- As execuções 52082123342 e 52082128429 pararam no SC2016. scripts/termux-smoke.sh documenta a expansão das variáveis pelo Bash convidado e restringe a exceção às três sondas. ShellCheck e as sondas no Termux passaram. Próxima ação: repetir CI Linux e ARM e conferir o arquivo de fontes antes de publicar. Imagem e gráficos ainda fora da divulgação como recursos validados para distribuição.

## CI · PRoot ARM64

- Linux passou em 52118603806 e 52118604524. Na execução ARM64 o download e a verificação dos 114 pacotes passaram, mas o primeiro comando do convidado terminou com sinal 7 no PRoot compilado com GCC. O mesmo teste no aparelho passou. Os 79 arquivos no pacote de fontes conferiram com o Git e os 23 testes passaram em extração temporária.
- .github/workflows/ci.yml passa a compilar o PRoot com Clang, como nos testes ARM64 do próprio Termux, e testa a execução de Bash e a identidade simulada antes do download. Próxima ação: conferir o bootstrap, a instalação temporária e os anexos no runner ARM64.

## CI · UID e /proc

- Em 52118887518 o PRoot compilado com Clang passou pelo Bash, construção, inspeção da imagem, instalação, Pacman e senha. A remoção da conta descartável falhou porque userdel encontrou um processo com o mesmo UID em /proc. O PRoot compartilha essa informação do host.
- tests/image_smoke.py reserva o UID do executor em uma conta auxiliar se coincidir com o próximo UID na árvore temporária. O teste continua exigindo userdel sem força, verificação do home e UID distinto. Sem alteração no gerenciador de contas. docs/COMPATIBILITY.md atualizado. Ruff passou. Próxima ação: comparar os testes no Termux e no runner ARM64 e verificar os seis arquivos públicos antes da publicação autorizada.

## Publicação / Publication · v0.1.0-alpha

- [Pré-release pública de fontes](https://github.com/Snowyy777/MilkLinux/releases/tag/v0.1.0-alpha) na revisão 94a4941. CI Linux 52119275365, Linux e ARM64 52119276206 e tag 52119593404 passaram. Instalação temporária no Android repetida com sucesso. As 21 revisões da tag foram auditadas. O pacote de fontes contém os 79 arquivos rastreados e passou nos 23 testes em extração limpa.
- Clone da tag e downloads públicos verificados. Os seis anexos conferiram com Termux e Actions. docs/FINAL_REPORT.md e este registro documentam o resultado após a tag. dist/public/REVISION identifica a tag publicada e deve permanecer nessa revisão. O histórico de 17 commits anteriores à preparação foi preservado. Sem migração de dados ou substituição de instâncias.
- Próxima ação para uma futura versão binária: reunir as fontes exatas, receitas, patches e avisos por versão de pacote em THIRD_PARTY.tsv conforme docs/REDISTRIBUTION.md. Manter a imagem privada enquanto faltar comprovação. X11 e áudio exigem testes separados. A publicação desta alfa de fontes foi concluída.

## Ciclo seguinte · 01 Distribuição (parcial)

- scripts/compliance.py, scripts/sign.py, installer/{catalog,archive,lifecycle}.py, cli/main.py e tests/test_delivery.py. SBOM em dist/review/bom.cdx.json, 114 pacotes, 105 receitas. A busca encontrou três hashes exatos e 102 divergências. Não executar receitas candidatas. Fontes adicionais exigem mapa revisado e o rootfs continua privado. Chaves efêmeras em testes, nenhuma chave oficial criada. Catálogo assinado para canais privados, instalação offline/interativa, link opcional e atualização diária opt-in. Sem canais públicos criados.
- 26 testes passaram, incluindo assinatura alterada. Consultas de perfil e configuração usam trava compartilhada para permitir leituras com sessão aberta. Próxima ação: expandir a CLI e validar a instalação offline em árvore temporária. Evidências locais em .local/next-test.log e .local/compliance.log. Ver git log --oneline para commits desta série.

## 02 · CLI e contas

- 1ae7ba2 iniciou a entrega. cli/{main,interface}.py, core/accounts.py implementam menu, sugestões, ajuda por tópico, completions dos comandos, JSON, verbose, simulação de parsing, logs, listagem de contas, grupos e seleção de usuário por instância. Senha opcional por TTY na criação. Sem expansão pelo shell.
- 26 testes, Ruff e ShellCheck passaram. Consultas locais JSON, ajuda e completions executadas. Próxima ação: testar contas e auditoria PAM no laboratório temporário iniciado por .local/lab.py. Comandos adicionais entram nas fases dos respectivos componentes.

## 03 · Sessões e PAM (parcial)

- 78490f8 adicionou controles de contas. Instalação offline em diretório temporário concluída. .local/lab-check.log confirma PTY, duas entradas de senha, retorno zero sem erro de auditoria, grupo, conta padrão, home 700 UID 1001 e remoção. Erro anterior não reproduzido. PAM intacto. /etc/sudoers atual passou visudo -cf. core/accounts.py requer hash de senha e valida novas regras via visudo. core/{runtime,session}.py e cli/main.py acompanham sessões por trava e encaminham sinais. 26 testes passaram.
- Próxima ação: instalar apenas Openbox e utilitários de teste na árvore temporária indicada por .local/next-lab. Validar o servidor X11 e o controle de sessão. Sem alterações nas instâncias pessoais. systemd como PID 1 permanece indisponível.

## 04 · Desktop (validação parcial em Android)

- 9d7601c antecede desktop/{__init__.py,session.sh}, profiles/index.json, core/runtime.py e cli/main.py. Sessões com logs e encerramento coordenado, instalação modular, modos MATE, IceWM, Fluxbox e i3 adicionais, VNC local com senha. KDE não qualificado. Nenhum ambiente extra instalado em instâncias pessoais.
- Em laboratório descartável: Pacman instalou Openbox com 66 pacotes, -Dk passou. .local/xsession.log registra Termux:X11, xdpyinfo 1280x1024, identificação Openbox por _NET_SUPPORTING_WM_CHECK e _NET_WM_NAME, encerramento 0. Warnings de fonte e autostart Python. 26 testes passaram. VNC, demais sessões e interação física pendentes. Próxima ação: resolver fonte e autostart, aplicar tema e repetir a sonda.

## 05 · Aparência

- 9fe14ab iniciou a integração gráfica. desktop/style.py e arquivos de tema, papel de parede claro, menu, atalhos, painel tint2 opcional, branding/milk.svg e Fastfetch, perfis e CLI. GTK3 com cores próprias, Qt Fusion e escala, sem garantia de cores para todos os aplicativos Qt. Tema escuro Openbox confirmado em .local/xsession-theme.log. A segunda sessão abriu e encerrou sem avisos de fonte ou autostart. O aviso de teclado levou à inclusão de xkeyboard-config e xkbcomp. Painel separado por custo das dependências GTK. ShellCheck, Ruff e 26 testes passaram.
- Próxima ação: validar a central Tk no display temporário, concluir teste do painel e do teclado. Não capturar janelas pessoais.

## 06 · Control Center

- d4ab333 adicionou a aparência. desktop/control.py, cli/main.py e core/instances.py oferecem central Tk no host com instâncias, contas, diagnósticos, perfis, aparência, logs, cópia de segurança e configuração via CLI com confirmação de alterações. CPU apenas do processo, RAM e espaço do dispositivo. O Python local não dispõe de getloadavg.
- .local/center.log confirmou Tk 990×640 e resposta real de info com código zero. 26 testes passaram. Próxima ação: integrar a Store e serviços sem reaproveitar stdout do convidado como comandos.

## 07 · Store

- 7a7296d iniciou a central. core/store.py, core/packages.py, cli/main.py e desktop/control.py integram consultas, tamanho estimado, dependências, categorias, instalação completa e remoção explícita via Pacman. desktop/panel.conf corrigido após aviso do tint2. A sessão com painel e teclado confirmou Openbox e saída zero. Tint2 registrou falha de socket, funcionalidade total do painel pendente.
- Em laboratório .local/lab-store.log: consulta de nano, estimativa 637652 bytes, instalação, nano --version 9.4, remoção e -Dk sem erros. 26 testes passaram. Próxima ação: investigar Mesa no Exynos 850 com mesa-utils, sem opções Adreno.

## 08 · Gráficos

- 5c6f7a2 integrou a Store. desktop/gpu.py, desktop/__init__.py, cli/main.py e profiles/index.json adicionam sondas e seleção Mesa com fallback. No Exynos 850, mesa-utils em laboratório confirmou llvmpipe (LLVM 23.1.7, 128 bits). glxgears no X11 deu 161,492 e 202,903 FPS em duas janelas de 5 s (.local/gpu-bench.log). Software, sem medida de jogos ou taxa do painel físico. O driver emitiu aviso sobre arquivo de parâmetros Mali inacessível. Sem Turnip, sem acesso privilegiado. VirGL, Zink e Vulkan sem validação.
- 26 testes passaram. Próxima ação: testar servidor PulseAudio privado com saída Android, sem fonte de microfone ou porta TCP.

## 09 · Áudio

- d802ac6 adicionou os diagnósticos Mesa. desktop/audio.py, desktop/__init__.py, profiles/index.json e cli/main.py usam PulseAudio por socket privado e cookie privado por instalação, sem TCP ou módulo de entrada. A configuração pulse da sessão abre o servidor quando necessário. mpv é opcional.
- .local/audio-test.log registrou AAudio_sink estéreo 48 kHz e aceitação de PCM silencioso, com avisos D-Bus. Não se aferiu som audível, microfone, vídeo ou PipeWire. Ruff, ShellCheck e 26 testes passaram. Próxima ação: ampliar toolchains e templates, sem instalar conjuntos completos.

## 10 · Milk Dev

- 8bd2a40 e anteriores passaram no CI Linux 52122834508. core/development.py, cli/main.py e profiles/index.json adicionam perfis e 16 templates, tarefas explícitas de teste, formatação, lint e venv. Testes reais dev bash --new quickstart --task test e dev assembly --new helloarm --task test passaram no laboratório. Ruff, ShellCheck e 26 testes passaram.
- Consulta ARM não encontrou code, code-server ou vscodium. Não há binário externo instalado. Perfil Android cobre JDK/Kotlin/Gradle, sem SDK. Próxima ação: criar o supervisor de serviços e testar com servidor Python de loopback.

## 11 · Serviços

- e052282 adicionou o gerador. configs/services.json, core/services.py, cli/main.py e desktop/control.py implementam processos em primeiro plano supervisionados, rotação, dependências, health check TCP, limite de reinício e opt-in para login. tests/test_controls.py cobre ciclos, rotação, sessões, Store e aparência.
- 31 testes passaram. Teste real em árvore temporária: serviço Python ligado em 127.0.0.1:8080, HTTP 200, reinício, health e parada com porta indisponível depois. Dev Python executado. Bancos exigem inicialização explícita. Outros adaptadores pendentes. Próxima ação: testar makepkg, repo-add e assinaturas em laboratório.

## 12 · Repositório privado

- 28665eb introduziu os serviços. scripts/{stage-package.py,repository.sh}, packages/, core/{packages,repository}.py, cli/main.py e tests/test_controls.py. Canal HTTPS opcional com SigLevel Required e validação estrita. Sem servidor público ou chave permanente.
- Teste ARM em ambiente temporário: makepkg construiu branding e themes, gpg assinou, repo-add indexou e assinou, SHA-256 conferiu, Pacman com banco assinado instalou, -Qk 10 e 16 arquivos sem ausências, consulta de atualização sem nova versão, remoção e -Dk passaram. .local/{repo-test,repo-smoke}.log. 32 testes passaram. Pendem upgrade entre versões e infraestrutura de confiança pública. Próxima ação: integrar Termux:API por solicitações explícitas.

## 13 · Android Bridge

- 14938e0 preparou a política de pacotes. core/android.py e cli/main.py implementam operações explícitas e passagem única de resultado ao stdin de programa convidado. status detectou apenas getprop e abertura de URL, sem Termux:API neste aparelho. device --pipe validou os três campos públicos em Python na instância full. Nenhuma área de transferência ou rede pessoal lida. 32 testes passaram.
- Próxima ação: construir o cliente Kotlin de comandos fixos com permissão RUN_COMMAND opcional e teste de compilação em CI, sem upload.

## 14 · Manager Android experimental

- android/ e .github/workflows/android.yml adicionam Activity Kotlin bilíngue com ações fixas, instância validada, resultados no terminal e permissão explícita com.termux.permission.RUN_COMMAND. .gitignore exclui APK, SDK e chaves. XML e actionlint locais passaram. Não há SDK Android local.
- Próxima ação: verificar assembleDebug e lint no CI. Nenhum upload. A abertura no aparelho requer consentimento no Termux, não modificado aqui. Sem notificações automáticas de atualização nesta etapa.

## 15 · Arquivos

- Manager feb7290 em compilação. core/files.py, cli/main.py e tests/test_data.py implementam diretório compartilhado explícito por instância nas próximas sessões, importação/exportação sem sobrescrever e relatório de uso. Nenhum acesso a armazenamento pessoal foi solicitado. Testes em pastas temporárias com links, traversal e preservação passaram, total 34. CI Linux 52123795046 passou.
- Próxima ação: snapshots de configurações e cópias parciais, somente em ambiente temporário. Acompanhar Manager 52123795088.

## 16 · Cópias e snapshots

- b84bd84 adicionou transferências. core/snapshots.py, installer/lifecycle.py, cli/main.py e tests/test_data.py adicionam cópias de home ou /etc, estimativa, exclusão de cache, SHA-256, snapshot de configurações e rollback com cópia anterior. Sem leitura de backups reais ou restauração nas instalações existentes. Cópias privadas e não criptografadas. Incrementais ainda pendentes.
- O Python do Termux não expõe os.link. Reservamos o destino exclusivo antes da troca atômica. 36 testes passaram, incluindo adulteração, rollback temporário e preservação. Manager 52123795088 falhou por incompatibilidade entre alvos JVM 8 e 17. Próxima ação: alinhar os alvos, repetir build e criar edições.

- Correção do CI Android em android/app/build.gradle.kts. Kotlin e Java configurados para JVM 17. Próxima ação: acompanhar a execução de assembleDebug e lintDebug. APK permanece privado.

## 17 · Edições

- 39e0af6 adicionou snapshots. 6627f7a alinhou JVM. configs/editions.json, core/editions.py, cli/main.py e installer/lifecycle.py aplicam sete edições sobre a mesma base, deduplicam pacotes e geram configuração. Consulta de todas as edições passou, sem provisionar sete árvores. 36 testes passaram.
- Antes da otimização scripts/benchmark.py na instância padrão full: mediana 708,9 ms em cinco chamadas, pico dos filhos 17436 KiB. O campo de espaço do script antigo apontava para a árvore original e não será usado para comparar full. Próxima ação: reduzir parsing e medir novamente.

## 18 · Desempenho parcial

- 2536bba definiu edições. cli/main.py, core/{runtime,performance}.py e desktop/__init__.py limitam paralelismo e evitam construir parser em comandos simples. Perfis balanced, lightweight, performance e battery-saver. Sem alterações de kernel. scripts/benchmark.py registrou 698,1 / 631,9 / 655,9 / 622,2 / 626,6 ms, mediana 631,9 ms e pico 17572 KiB. Amostra pequena, sem conclusão sobre economia de RAM ou energia. 36 testes passaram. Próxima ação: consolidar benchmarks e exportação.

## 19 · Milk Benchmark

- 3210534 simplificou inicialização. core/benchmark.py, scripts/benchmark.py e cli/main.py medem a instância escolhida com exportação JSON. Bench --name full em modo balanced com três execuções via parser completo: mediana 721,72 ms, Python convidado 375,81 ms incluindo PRoot, escrita e fsync de 4 MiB no host 501,78 ms. Compiladores convidados ausentes. Não comparar a amostra nomeada com a rota curta anterior. Gráficos em gpu bench. 36 testes passaram. Manager assembleDebug e lintDebug passaram em 52124097803 sem upload de APK.
- Próxima ação: registrar resultados reais por aplicação e separar suporte nativo de emulação.

## 20 · Aplicações

- 080c8d3 adicionou benchmark. docs/COMPATIBILITY.md registra operações e versões observadas. SQL em memória retornou 42. .local/test-sudo.log confirma conta nova com senha por PTY, visudo, sudo autenticado com UID simulado zero, revogação, troca da conta padrão e remoção em árvore descartável. Nenhum aviso de auditoria nessa execução. Próxima ação: documentar requisitos para outras arquiteturas.

## 21 · Arquiteturas

- docs/COMPATIBILITY.md separa ARM64 nativo, pré-requisitos ARMv7/x86_64 e Box64 experimental não testado. Nenhum desvio da barreira de arquitetura. Próxima ação: ampliar doctor com relatórios sem identificadores e testes por subsistema.

## 22 · Doctor

- e2b3fe6 e ff4d62c documentaram compatibilidade. core/health.py e cli/main.py implementam --quick, --full, --scope, --report e --fix-dns explícito com cópia anterior. A saída compartilhável usa rótulos fixos e não contém argv, caminhos ou dados de contas. Teste real na full retornou 25 OK, quatro opcionais, zero falhas. 36 testes passaram. Próxima ação: endurecer validações, revisar avisos de segurança e ampliar regressões.

## 23 · Segurança

- 3d94abc adicionou o Doctor. core/{accounts,files,runtime,services,session}.py, desktop/__init__.py, installer/{archive,catalog,lifecycle}.py e docs/SECURITY.md. Rejeição de links em marcadores e arquivos, cópia transitória de recursos gráficos, limite de metadados assinados, recuperação de download completo interrompido e globbing curl desligado. 36 testes passaram. Nova consulta ao feed de avisos Arch encontrou os mesmos seis grupos de docs/AUDIT.md. Lock de pacotes inalterado. Nenhuma alegação de imunidade.
- Próxima ação: testes automatizados de rede, espaço, canais, relatórios, serviços, CLI, integração gráfica e instalação.

## 24 · Testes

- ffbdc62 reforçou caminhos. tests/test_resilience.py e tests/x11_smoke.py. 47 testes passaram no Termux, Ruff e ShellCheck passaram. Novos casos simulam interrupção, falha de rede, arquivo parcial, falta de espaço, privacidade, subprocessos, edições, modo offline e CLI. A sonda manual que originou o verificador X11 foi repetida após a proteção de caminhos. .local/xsession-secure.log confirmou EWMH e saída zero. A versão automatizada exige display livre e instalação de teste.
- Próxima ação: CI sem upload, cobertura, SBOM e teste de pacote.

## 25 · CI/CD

- c9144d8 ampliou os testes. .github/workflows/ci.yml, scripts/validate_release.py, tests/package_ci.sh e .gitignore adicionam cobertura, verificação de SBOM, licenças, fontes, variante de preparação manual e teste em contêiner Arch fixado por digest sem rede. Removido upload de artefatos. As chaves do ensaio são efêmeras. A comparação determinística é do arquivo de fontes, não do rootfs.
- 47 testes locais, Ruff, ShellCheck e actionlint passaram. Próxima ação: acompanhar execuções Linux, pacotes e ARM64 no GitHub, corrigir eventuais falhas e construir a página estática sem ativar publicação.

## 26 · Site

- e9a6ba2 passou em 52125184968 e 52125186458. Linux com cobertura de ramos e linhas combinada de 43% na revisão avaliada, pacote em contêiner com instalação, upgrade de pkgrel=1 para 2 e remoção, ARM64 completo com smoke, SBOM e checksums. Nenhum upload.
- scripts/site.py e site/ geram dist/site/{index,pt-BR}.html, tema claro/escuro, versão pública separada do preview, documentação, comparação, matriz e FAQ. dist/control-center.png capturado só da janela real em sessão isolada, conferido visualmente e incluído apenas na prévia privada. Sem publicação Pages. 47 testes passaram. Próxima ação: atualizar os guias bilíngues e validar referências.

## 27 · Guias e comunidade

- e05067a gerou a prévia. READMEs, docs/{COMMANDS,NEXT,BRIDGE,PACKAGING,COMMUNITY}.md distinguem tag e desenvolvimento, operação offline, edições, migração, armazenamento, serviços, integração, assinatura, canais e demonstração sem envio a terceiros. Próxima ação: aplicar catálogos de interface em dois idiomas e validar links.

## 27b · Referência de tradução

- d3290bd consolidou os guias. docs/TRANSLATING.md descreve catálogos e testes para novas línguas, sem modificar os protocolos de máquina. Próxima ação: acompanhar a validação local dos catálogos.

## 28 · Internacionalização

- 637c791 documentou tradução. core/i18n.py, configs/locale/pt-BR.json, milk, CLI, instalador, Store, Doctor e central usam mensagens-fonte e catálogo opcional. Site e Android têm recursos independentes. Testes manuais de ajuda e Doctor em pt-BR passaram. 47 testes passaram. Cobertura parcial dos textos técnicos e erros de ferramentas externas. Próxima ação: extensões locais com validação explícita e versão.

## 29 · Extensões

- d292066 ativou os catálogos. core/extensions.py, cli/main.py, extensions/example.json, docs/{EXTENSIONS,COMMANDS}.md e tests/test_extensions.py implementam API 1 de arquivo local para comandos, perfis, diagnóstico, serviço HTTP local, integração explícita, presets e templates. Sem import remoto ou autoload. 50 testes passaram, incluindo hash divergente, versão incompatível e parâmetros inválidos. Exemplo destinado à próxima série 0.2.
- Próxima ação: preparar 0.2.0-alpha.1, reconstruir e verificar imagem somente local, executar smoke em árvore temporária, conferir assinaturas com chave descartável e repetir CI. As nove definições de serviço do laboratório estão paradas e não há sessões ativas nele.

## 30a · Candidata 0.2.0-alpha.1

- 6d6cb3d validou extensões. Retomada após interrupção, 4 GiB livres, nenhum laboratório anterior restante e original/full presentes. branding/, core/{runtime,overlay}.py, cli/main.py, builder/sources.py, installer/{catalog,lifecycle}.py, packages/milklinux-branding, scripts/{release,validate_release}.py e testes. Versão alfa minor pelas interfaces e ferramentas adicionais. A identidade da instalação permanece distinta da versão da CLI. Imagem local nova tem outro nome. A preparação usa dist/candidates/0.2.0-alpha.1 sem alterar os anexos da tag anterior em dist/public/.
- Instalação inicial só com ./milk install em checkout novo, reaproveitamento de imagem local, instalação offline sem download e link testado em diretório temporário. 53 testes, Ruff, ShellCheck, sintaxe C e actionlint passaram. Build iniciado com os 114 pacotes verificados. Próxima ação: conferir .local/alpha2-{build,check,smoke}.log, finalizar notas, auditar e enviar código. Sem nova publicação de release, site, imagem ou APK.

## 30b · Continuidade da instalação e fontes

- 3b5bd14 separou as versões. installer/lifecycle.py, configs/locale/pt-BR.json, tests/test_instances.py e docs/NEXT.md preservam a instância de versão anterior em repetição simples, sem alegar uma nova verificação. Uma regressão no tratamento de árvore preexistente foi detectada e corrigida. Os 54 testes, ShellCheck, Ruff, sintaxe C, actionlint e scripts/termux-smoke.sh passaram. Na full, a extensão local obteve Python 3.14.10. Doctor amplo com 25 itens OK e quatro opcionais (X11, GLX, VNC e API). DNS/TCP e dois mirrors responderam.
- builder/reviewed-sources.json e docs/REDISTRIBUTION.md registram quatro entradas baixadas e conferidas para duas receitas. Nova coleta de 105 receitas com três correspondências e 102 divergências. Imagem privada. Construção ARM64 e inspeção de 11 arquivos personalizados e 114 registros passaram. Próxima ação: conferir instalação descartável, notas e empacotamento, executar auditoria e acompanhar CI.

## 30c · Validação ARM64 e notas

- aa783d6 corrigiu a repetição simples. Em Termux ARM64, tests.image_smoke passou com a imagem nova em diretório temporário. Instalação repetida, Bash com UID 1000 no home, pacman -Dk, senha PTY, grupo, remoção de conta e preservação do home passaram. Pacman avisou que os bancos remotos ainda não foram sincronizados. original e full continuam presentes. full reporta 0.1.0-alpha e a CLI reporta 0.2.0-alpha.1.
- scripts/validate_release.py e tests/test_delivery.py conferem arquivos exatos, links, somas e testes após extração de fonte. 55 testes locais, Ruff, ShellCheck, C e actionlint passaram. CHANGELOG, READMEs e docs/{RELEASE,RELEASE-0.1,BUILDING,MAINTENANCE,INSTALLATION,ROADMAP,SECURITY}.md separam as versões e registram a triagem de seis avisos do Arch contra nove registros CVE. Sem evidência de versão afetada nesses nove intervalos. A triagem não cobre todo o ecossistema.
- Próxima ação: executar scripts.release e scripts.validate_release no commit limpo, conferir assinaturas descartáveis e arquivos, auditar histórico, enviar somente fontes e acompanhar CI antes do relatório.

## 30d · Retomada comprovada e consolidação

- 043fe09 foi enviado após auditar 56 commits e 140 arquivos rastreados. Os dois alertas históricos do Gitleaks são SHA-256 do chaveiro de origem. Sem credenciais detectadas. As somas das duas listas, a assinatura com chave descartável, a rejeição de alterações e os 55 testes extraídos passaram. CI 52161135084 e 52161133610 verdes no GitHub, incluindo pacotes assinados e imagem em runner ARM64. Cobertura combinada de 46% nos módulos selecionados.
- core/{packages,doctor,health}.py, cli/main.py, configs/locale/pt-BR.json, tests/{test_resilience,image_smoke}.py, docs/{NEXT,COMMANDS,FINAL_REPORT,ROADMAP}.md e CHANGELOG.md. Migração guarda arquivos anteriores e parciais, confere hashes na retomada e evita concorrência com Pacman. Testes de versão divergente, caminho redirecionado e interrupção. 57 testes, Ruff, ShellCheck, C e actionlint passaram.
- Termux ARM64, .local/alpha2-migrate.log: instalação offline temporária com a nova base e personalizações da tag v0.1.0-alpha, migração do esquema 1, interrupção injetada e retomada. Conta, home, Bash e pacman -Dk passaram. Não houve migração nas instâncias pessoais. Na full original desta série, login interativo em PTY confirmou UID 1000, home, versão 0.1.0-alpha e saída zero. Doctor atual com 26 verificações OK e quatro opcionais.
- Próxima ação: repetir preparação privada e auditoria sobre o commit desta entrada, enviar código validado e acompanhar CI incluindo a sonda adicional em tests.image_smoke. Consultar git log -1, dist/REVISION e gh run list antes de repetir qualquer etapa. Após CI verde, obter as receitas ARM faltantes e validar Manager no aparelho com autorização para instalação. Nenhuma publicação de release, imagem, site ou aplicativo.

## 30e · Resultado da candidata privada

- 0ce2bae enviado para main. Auditoria local de 57 commits, 393 conteúdos distintos e 140 caminhos, zero dados privados identificados. Apenas os dois falsos positivos conhecidos de KEYSHA. A candidata em dist/candidates/0.2.0-alpha.1 passou pela comparação com git archive, pelos 57 testes após extração e pelas duas verificações de somas. Assinatura descartável aceitou as listas e recusou adulteração. Nenhuma chave de produção criada.
- CI [push](https://github.com/Snowyy777/MilkLinux/actions/runs/52161784904) e [ARM64](https://github.com/Snowyy777/MilkLinux/actions/runs/52161784564) passaram. 57 testes, cobertura combinada de 46%, pacotes assinados, imagem ARM64 com 114 registros, atualização das personalizações e testes do pacote de fontes extraído. Zero artefatos de workflow enviados.
- Controle e Loja em pt-BR no Termux:X11 a 990×640, informações da full e pesquisa Bash via Pacman com retorno zero. Servidor encerrado. Aviso de parâmetro Mali inacessível, sem evidência de aceleração. Capturas locais em dist/control-center.png e dist/store.png. Site regenerado com links locais verificados. READMEs, docs/{COMPATIBILITY,FINAL_REPORT,PROGRESS}.md atualizados nesta revisão documental.
- Próxima ação técnica: conferir dist/REVISION e git rev-parse HEAD e o último CI documental. Retomar a revisão com a receita de acl 2.4.0-1 em dist/review/sources.json. Validar o arquivo ARM pelo resumo de .BUILDINFO antes de ampliar builder/reviewed-sources.json. Faltam 102 correspondências, revisão de direitos, assinatura de produção e outros testes de dispositivo listados no relatório. Não distribuir artefatos, ativar Pages ou instalar o Manager sem autorização.

## 31a · Continuidade e Manager Android

- Confirmado 1924e6b em main, dist/REVISION e CI documental. Lidos AGENTS.md, este registro e FINAL_REPORT. 3,6 GiB livres. Frentes paralelas para fontes, multimídia e interfaces. Preservar os 57 testes e as instâncias.
- android/, .github/workflows/android.yml, docs/BRIDGE.md e tests/test_manager.py. Comandos Kotlin fixos, consultas via PendingIntent explícito de uso único, seletor por instância, limite de saída, timeout e testes JVM. Os dois testes de contrato Python passaram, incluindo parser real, XML, permissões e catálogos. actionlint passou. Próximo: conferir compilação, testes JVM e lint no Actions, sem upload. A comunicação física exige APK instalado e consentimento e permanece pendente.
