# Catálogo técnico — Web-Development

> Inventário preliminar dos 31 diretórios de projetos. A classificação foi feita a partir da estrutura de arquivos e dos manifestos disponíveis na branch `main`; não representa teste de execução nem auditoria funcional.

## Demonstrações estáticas — candidatas a GitHub Pages

| Projeto | Evidência observada | Situação |
|---|---|---|
| [Formulario](./projects/Formulario/) | `index.html` + `estilo.css` | Candidato; formulário aponta para `cadastro.html`, que precisa ser conferido. |
| [SocialMedia](./projects/SocialMedia/) | HTML, CSS, JS, manifest e service worker | Candidato; conferir recursos referenciados e submódulos. |
| [TechMind-website](./projects/TechMind-website/) | `index.html` + pasta `assets` | Candidato; confirmar todos os assets. |
| [responsive-car-website](./projects/responsive-car-website/) | `index.html` + assets e preview | Candidato. |
| [imcjavascript](./projects/imcjavascript/) | HTML, CSS e JavaScript | Candidato. |
| [prod](./projects/prod/) | HTML, CSS e JavaScript | Candidato. |
| [grocery-shopping-list-app](./projects/grocery-shopping-list-app/) | HTML, CSS e JS; README cita Firebase | Candidato com ressalva: verificar dependências externas e funcionamento sem backend. |
| [thaisrafaelli](./projects/thaisrafaelli/) | páginas HTML e assets | Candidato; conferir links e recursos. |
| [Ola-Mundo](./projects/Ola-Mundo/) | index simples e subpastas de estudos | Organizar demos internas; a página inicial atual é apenas texto e link. |
| [ProjetoModel](./projects/ProjetoModel/) | páginas HTML, CSS/JS, imagens e pasta PHP | Parcial; páginas podem ser estáticas, mas recursos PHP não rodam no Pages. |

## Aplicações que exigem build ou hospedagem própria

| Projeto | Tecnologia/estrutura observada | Caminho recomendado |
|---|---|---|
| [blouse-color-changer](./projects/blouse-color-changer/) | React 19, Vite e arquivos Python | Frontend em hospedagem estática após build; backend Python separado. |
| [formulario-cadastro-angular](./projects/formulario-cadastro-angular/) | Angular 19, TypeScript e configuração SSR | Build Angular; validar saída e rotas antes de publicar. |
| [memento](./projects/memento/) | React 18 e configuração Firebase | Build React; validar serviços externos. |
| [my-blog](./projects/my-blog/) | React 18 / react-scripts | Build React; validar configuração de caminhos. |
| [netflix-clone](./projects/netflix-clone/) | Next.js 13, React e TypeScript | Hospedagem compatível com Next.js; Pages só após adaptação estática. |
| [react-tic-tac-toe](./projects/react-tic-tac-toe/) | React 18 / react-scripts; script gh-pages existente | Candidato a Pages após validar build e configuração. |
| [react-todo-list](./projects/react-todo-list/) | React 18 e Vite | Candidato a Pages após configurar base path e build. |
| [VercelCommerce](./projects/VercelCommerce/) | Monorepo com Turbo, pnpm e Next Commerce | Hospedagem compatível com Next.js; analisar subprojeto de aplicação. |
| [laravelTemplate](./projects/laravelTemplate/) | Laravel, PHP, Composer e recursos frontend | Hospedagem PHP; não é GitHub Pages. |
| [mern_frontend](./projects/mern_frontend/) | React Native/Expo (app.json), telas e componentes | Aplicativo; não é GitHub Pages. |
| [mobile-app](./projects/mobile-app/) | pastas frontend e server | Identificar frameworks e serviços; provável deploy separado. |

## Projetos que precisam de inspeção adicional

| Projeto | O que foi observado | Próxima verificação |
|---|---|---|
| [Best-links](./projects/Best-links/) | README com coleção de links úteis | Manter como documentação; decidir se merece página visual. |
| [Bootstrap](./projects/Bootstrap/) | subpasta `Projeto Web` | Inspecionar conteúdo interno e localizar entrada. |
| [JavaScript](./projects/JavaScript/) | subpastas `confetes` e `contdown` | Inventariar cada exercício e seus arquivos de entrada. |
| [MiniProjects](./projects/MiniProjects/) | contém cópias/subpastas de quatro projetos | Comparar com projetos de mesmo nome na raiz e evitar duplicação. |
| [Templates-HTML](./projects/Templates-HTML/) | temas Backend e Frontend | Inspecionar cada tema e suas dependências. |
| [Tic-tac-toe](./projects/Tic-tac-toe/) | Jogo da velha reconstruído em HTML, CSS e JavaScript | Candidato a GitHub Pages; validar no navegador antes de publicar. |
| [Delivery-Driver](./projects/Delivery-Driver/) | Projeto Unity; cópia preservada neste repositório e consolidada em Unity-Games | Abrir pela versão consolidada em [Unity-Games](https://github.com/WellyngtonMolinari/Unity-Games). |
| [Project1](./projects/Project1/) | Projeto Unity; cópia preservada neste repositório e consolidada em Unity-Games | Abrir pela versão consolidada em [Unity-Games](https://github.com/WellyngtonMolinari/Unity-Games). |
| [mern-fullstack](./projects/mern-fullstack/) | somente `.gitattributes` visível na raiz | Inspecionar histórico/árvore e confirmar se conteúdo foi migrado. |
| [react-native-app](./projects/react-native-app/) | somente README.MD visível na raiz | Inspecionar README e confirmar se o código foi migrado. |

## Próximas ações

1. Inspecionar os diretórios internos e validar recursos referenciados nas candidatas estáticas.
2. Corrigir projetos incompletos e identificar duplicatas.
3. Preparar uma página índice do catálogo com links para cada projeto.
4. Configurar demonstrações apenas para projetos que realmente compilarem e funcionarem.
5. Atualizar este catálogo com os links publicados depois da validação.

## Limites desta auditoria

- A existência de `index.html` não garante que a página esteja completa.
- Um projeto React/Vite/Angular precisa de build e configuração adequada de caminhos.
- GitHub Pages não executa PHP, Python, Node.js ou outros backends.
- Nenhum projeto foi alterado ou publicado por este inventário.



## Decisões e estado da organização

### MiniProjects
- As quatro cópias repetidas identificadas em `MiniProjects/` foram mantidas como arquivo histórico.
- Nenhuma dessas pastas foi apagada.

### Delivery-Driver e Project1
- Ambos foram copiados para `Unity-Games/projects/` e tiveram a cópia verificada.
- As cópias originais em `Web-Development/projects/` foram mantidas, conforme decisão de preservação.
- A listagem neste repositório representa as cópias de referência; a versão consolidada para jogos está em [Unity-Games](https://github.com/WellyngtonMolinari/Unity-Games).

### Tic-tac-toe
- O arquivo `projects/Tic-tac-toe/index.html` foi reconstruído como jogo da velha funcional para dois jogadores, com placar, detecção de vitória/empate, nova rodada e reinício do placar.
- A demonstração pública ainda depende de validação e configuração de hospedagem.

## Próximas ações
1. Inspecionar as candidatas estáticas e validar todos os recursos referenciados.
2. Corrigir projetos incompletos e identificar duplicatas adicionais.
3. Preparar uma página índice visual com links para os projetos aprovados.
4. Configurar demonstrações apenas depois de validar que cada projeto funciona.

## Limites desta auditoria
- A presença de `index.html` não garante que a aplicação esteja completa.
- Projetos React/Vite/Angular precisam de build e configuração adequada de caminhos.
- GitHub Pages não executa PHP, Python, Node.js ou outros backends.
- Este catálogo é um inventário técnico preliminar; não afirma que todos os projetos foram executados ou testados.
