# MERN Frontend — Protótipo de catálogo mobile

Aplicativo Expo/React Native com navegação entre uma tela inicial de produtos e uma tela de detalhes.

## O que está implementado
- Navegação com React Navigation.
- Tela inicial com categorias e cards de produtos.
- Modal de pesquisa.
- Componentes de cabeçalho, rodapé e cards.
- Categorias e produtos fictícios definidos diretamente em `screens/Home.jsx`.

## Limitações atuais
- Não há conexão com API ou banco de dados visível neste frontend.
- A tela `ProductDetails` está incompleta e atualmente só recebe/loga o identificador.
- O botão de adicionar ao carrinho apenas registra a ação no console; não há carrinho persistente.
- Não há autenticação, checkout ou backend MERN neste diretório.
- A dependência `react-native-snap-carousel` é antiga; a compatibilidade deve ser verificada.

## Tecnologias e execução
Expo SDK 48, React Native 0.71, React Navigation e React Native Paper.

```bash
npm install
npx expo start
```

Protótipo mobile em desenvolvimento, não uma loja funcional nem uma aplicação pronta para produção.
