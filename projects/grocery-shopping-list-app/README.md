# Grocery Shopping List — Lista de compras em tempo real

Aplicação web simples para adicionar e remover itens de uma lista compartilhada, utilizando Firebase Realtime Database.

## Funcionalidades observadas no código

- Adicionar itens à lista.
- Atualizar a lista em tempo real por meio de um listener do Firebase.
- Remover um item ao clicar nele.

## Configuração e segurança

O código aponta diretamente para o banco Firebase `playground-c765c` e usa o caminho compartilhado `shoppingList`. Não há autenticação implementada no frontend. As regras de segurança do banco são configuradas fora deste repositório e não foram verificadas nesta auditoria.

**Não utilize dados pessoais ou informações privadas nesta demonstração.** Antes de manter o banco ativo para uso público, configure e valide regras que impeçam leitura, escrita e exclusão não autorizadas; considere autenticação e listas isoladas por usuário.

## Executar

Abra a pasta em um servidor HTTP estático. O navegador carrega os módulos Firebase diretamente do CDN. A funcionalidade em tempo real depende do banco remoto e de suas regras de acesso.

Créditos do projeto original: freeCodeCamp.
