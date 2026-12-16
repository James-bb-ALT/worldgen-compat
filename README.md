# Worldgen Compat 2.0.0

Mod de dados para o perfil Optimized fps, Minecraft 1.20.1 e Forge 47.4.28.
Preserva as vilas de Burrowers e amplia habitats do Book of Dragons, Rotten Creatures, Bear Back, Enderman Overhaul, Hybrid Aquatic, Creeper Overhaul, Hedge’s Bestiary, Knight Quest, Ecologics, Mutant Iceologer, Wandering Ribbit e Alex’s Mobs.

## Operação

Use Python 3.10+ no Windows. A variável PACK pode apontar para outra cópia do mesmo perfil Modrinth.
Execute python build.py, substitua o JAR antigo pelo novo em mods e execute python connect_citadel.py e python test_profile.py. Reinicie o jogo. O conector preserva os filtros originais e salva cópias dos JSON alterados antes da escrita. Para reverter, restaure os JSON e o JAR anterior com o jogo fechado.

O build usa os JARs do perfil e os ajustes globais Moonlight como referência. Consulte build/coverage.json para as adições e build/citadel.json para os filtros externos. Este pacote é específico do perfil. Mudanças na lista de mods ou em regras de spawn exigem nova validação. Os modificadores Forge dependem das entidades instaladas.

Os testes são estáticos. Para validar no jogo, confira o carregamento de tags e registros no log, verifique os spawns naturais nas condições da espécie e procure ninhos em terreno novo. A idade do mundo continua limitando os dragões. A versão não adiciona uma regra para o identificador não confirmado ecologics:camel.
