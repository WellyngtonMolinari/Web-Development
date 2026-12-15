# Next.js Commerce — Starter de e-commerce

Este diretório contém uma base de código do projeto open source **Next.js Commerce**, originalmente mantido pela Vercel. É um starter/monorepo de comércio eletrônico, não uma loja independente criada e concluída neste repositório.

## Estrutura

- `site/` — aplicação Next.js da loja.
- `packages/` — pacotes compartilhados e provedores de integração.
- `pnpm-workspace.yaml` e `turbo.json` — configuração do monorepo.

## Estado e requisitos

A execução completa depende de instalar as dependências com a versão de pnpm indicada no `package.json`, compilar os pacotes e configurar um provedor de comércio e suas variáveis de ambiente. Não há credenciais de loja incluídas neste repositório e nenhuma integração de produção foi validada nesta auditoria.

O provider local descrito na documentação original pode desabilitar recursos como carrinho e autenticação. Uma instalação sem configuração não deve ser apresentada como loja operacional.

## Executar

Consulte a documentação e os comandos compatíveis com a versão do starter presente no código. Em linhas gerais:

```bash
pnpm install
pnpm build
cd site
pnpm dev
```

Créditos e licença: projeto original Next.js Commerce, licença MIT. Consulte os arquivos de licença e a documentação upstream antes de redistribuir ou alterar.
