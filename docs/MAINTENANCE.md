# Maintenance and release process / Manutenção e lançamento

Only the latest candidate receives best-effort review. Triage data loss and signature issues first, then startup, package integrity, compatibility and usability. No response-time commitment. Changes to trust roots require independent fingerprint review. Keep upstream package names and licenses. Coordinate sensitive reports through [SECURITY](../SECURITY.md).

A manutenção é voluntária para a candidata atual, sem prazo garantido. Priorize perda de dados e assinaturas, depois inicialização, integridade, compatibilidade e usabilidade. Mudanças de chaves exigem verificação independente. Preserve créditos e licenças. Siga a política de segurança.

1. Review lock changes, advisories and redistribution rights, including corresponding sources. Revise lock, avisos, licenças e fontes correspondentes.
2. Synchronize version, branding, PKGBUILD, notes and changelog. Sincronize versões, marca, receita e notas.
3. Run Linux checks, native build, image test and separate Android probes. Test real upgrades and recovery. Execute CI, construção, testes de imagem, Android, atualização e recuperação.
4. Compare independent builds. Inspect contents for secrets, homes, machine IDs and build keys. Compare builds e inspecione dados privados.
5. Follow [staging checks](BUILDING.md). Review only the files under dist/candidates/0.2.0-alpha.1. Confira as somas locais e as da candidata. Mantenha o rootfs fora dos uploads. Verify SHA256SUMS independently. For future binary distribution, have the release owner sign the image and checksums offline. Prepare localmente e assine fora do ambiente de construção.
6. Require explicit authorization for tags, remote changes, announcements or releases. Publish only reviewed files named by the manifest, checksums and signatures. Exija autorização para tags, alterações remotas, anúncios e publicação. Nunca distribua .local, rootfs ou pastas de trabalho.
7. If compromised, stop distribution, preserve evidence, revoke affected keys and issue a reviewed advisory. Em incidente, interrompa distribuição, preserve evidências, revogue chaves afetadas e coordene aviso revisado.
