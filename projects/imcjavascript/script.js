document.getElementById('imcForm').addEventListener('submit', function(event) {
    event.preventDefault();
  
    // Captura os valores
    const peso = parseFloat(document.getElementById('peso').value);
    const altura = parseFloat(document.getElementById('altura').value);
  
    // Validação
    if (peso <= 0 || altura <= 0) {
      alert('Por favor, insira valores válidos para peso e altura.');
      return;
    }
  
    // Cálculo do IMC
    const imc = (peso / (altura ** 2)).toFixed(2);
    const resultadoDiv = document.getElementById('resultado');
    const imcValor = document.getElementById('imcValor');
    const classificacao = document.getElementById('classificacao');
    const recomendacao = document.getElementById('recomendacao');
  
    let classificacaoTexto = '';
    let recomendacaoTexto = '';
    let classe = '';
  
    const valorIMC = Number(imc);

    // Faixas contínuas, sem lacunas entre os limites.
    if (valorIMC < 18.5) {
      classificacaoTexto = 'Abaixo do peso';
      recomendacaoTexto = 'O resultado é uma referência geral; procure orientação profissional para interpretá-lo.';
      classe = 'warning';
    } else if (valorIMC < 25) {
      classificacaoTexto = 'Faixa considerada adequada';
      recomendacaoTexto = 'O IMC é apenas um indicador e não avalia a saúde de forma isolada.';
      classe = 'success';
    } else if (valorIMC < 30) {
      classificacaoTexto = 'Sobrepeso';
      recomendacaoTexto = 'Considere conversar com um profissional de saúde sobre o resultado.';
      classe = 'warning';
    } else if (valorIMC < 35) {
      classificacaoTexto = 'Obesidade Grau I';
      recomendacaoTexto = 'Converse com um profissional de saúde para uma avaliação individual.';
      classe = 'danger';
    } else if (valorIMC < 40) {
      classificacaoTexto = 'Obesidade Grau II';
      recomendacaoTexto = 'Converse com um profissional de saúde para uma avaliação individual.';
      classe = 'danger';
    } else {
      classificacaoTexto = 'Obesidade Grau III';
      recomendacaoTexto = 'Converse com um profissional de saúde para uma avaliação individual.';
      classe = 'danger';
    }

    // Exibição do resultado
    imcValor.textContent = imc;
    classificacao.textContent = classificacaoTexto;
    classificacao.className = classe;
    recomendacao.textContent = recomendacaoTexto;
  
    resultadoDiv.classList.remove('hidden');
  });
  