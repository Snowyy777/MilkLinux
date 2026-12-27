# Redistribution review / Revisão de redistribuição

## v0.1.0-alpha

Original MilkLinux code, documentation and artwork use [MIT](../LICENSE). The source tree contains build recipes, versions, hashes and detached package signatures. It contains no installed filesystem or upstream package archives. The public release includes source and inventory files. Users build the image locally from Arch Linux ARM packages.

O código, a documentação e a arte originais usam MIT. O Git contém receitas e metadados, sem arquivos de pacotes ou instalações. A pré-release distribui fontes e inventários. O usuário constrói a imagem localmente com os pacotes do Arch Linux ARM.

## Why the image is withheld / Por que a imagem não é publicada

The 114 locked packages have license declarations in THIRD_PARTY.tsv extracted from .PKGINFO. Package hashes identify binaries. The inventory does not supply corresponding sources, patch sets, packaging inputs or evidence of a compliant source offer. Neither a project homepage nor the rolling mirror ensures access to the matching source version.

Os 114 pacotes possuem declarações de licença em THIRD_PARTY.tsv. As URLs apontam para os projetos. Não foi demonstrada a disponibilidade exata das fontes correspondentes, patches e insumos de compilação necessários para redistribuir os binários. Por isso a imagem fica fora do Git, dos artefatos públicos de CI e do lançamento.

| Examples / Exemplos | Checks before binary distribution / Verificações antes da distribuição binária |
|---|---|
|bash, coreutils, pacman, linux-api-headers|Determine applicable version and provide a compliant corresponding-source route, including required scripts. Verificar a versão aplicável e prover acesso às fontes e scripts exigidos. [GPLv2 §3](https://spdx.org/licenses/GPL-2.0-only.html), [GPLv3 §6](https://spdx.org/licenses/GPL-3.0-only.html)|
|glibc, libusb, libsecret|Review library source, modifications and applicable relinking provisions. Conferir fontes das bibliotecas, alterações e requisitos de religação. [LGPLv2.1 §§4–6](https://spdx.org/licenses/LGPL-2.1-only.html)|
|ca-certificates-mozilla|Identify covered files and tell recipients where to obtain their source. Identificar arquivos cobertos e informar o acesso às fontes. [MPL §3.2](https://www.mozilla.org/en-US/MPL/2.0/)|
|openssl, dbus-broker, expat, libxml2|Retain applicable notices, copyright, license text and modification notices. Preservar avisos, atribuições e licenças. [Apache §4](https://www.apache.org/licenses/LICENSE-2.0), [MIT](https://spdx.org/licenses/MIT.html)|
|binutils, coreutils, GCC runtime packages|Review documentation licenses and exceptions separately. Conferir licenças da documentação e exceções. [GFDL](https://spdx.org/licenses/GFDL-1.3-only.html)|
|iana-etc, krb5, lmdb, popt, leancrypto, tzdata|Read the actual custom terms and resolve imprecise or alternative labels for each component. Revisar termos específicos e identificadores ambíguos de cada componente.|

This review covers packaging decisions for this alpha. Reassess the exact package set and preserve evidence before publishing any future image. A revisão vale para esta versão. Repita a análise por versão e guarde as evidências antes de distribuir qualquer imagem.
