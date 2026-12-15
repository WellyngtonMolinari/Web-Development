# Controle de Produção — Malharia

Protótipo de painel para acompanhar 15 máquinas, consultar pedidos associados a cada máquina, cadastrar pedidos e excluir registros. A interface utiliza Firebase Realtime Database.

## Estado atual

Este projeto está **em desenvolvimento** e não deve ser usado com dados reais ou apresentado como aplicação pronta para produção.

- A configuração contém um marcador `YOUR_FIREBASE_API_KEY`; a chave real não está incluída.
- O repositório não contém regras do Firebase Realtime Database nem comprovação de autenticação/autorização.
- O código acessa e altera registros diretamente pelo navegador.
- Os dados recebidos do Firebase são interpolados em HTML, o que exige validação e renderização segura antes de uso com dados não confiáveis.
- Não há testes automatizados nem validação de build registrada.

## Para executar

É necessário configurar um projeto Firebase próprio, fornecer a configuração pública apropriada e, principalmente, implementar e validar regras de acesso restritivas no Realtime Database antes de conectar dados reais.

Não coloque credenciais administrativas ou segredos no frontend. Uma chave de API do Firebase não substitui regras de segurança nem autenticação.
