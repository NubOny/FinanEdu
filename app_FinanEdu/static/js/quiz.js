document.getElementById('submit-quiz').addEventListener('click', function () {

    let score = 0;
    let total = document.querySelectorAll(".question").length;

    for (let i = 1; i <= total; i++) {

        let resposta = document.querySelector(`input[name="q${i}"]:checked`);
        let gabarito = document.querySelector(`input[name="gabarito_q${i}"]`).value;

        if (resposta && resposta.value === gabarito) {
            score += 10;
        }
    }

    document.getElementById('score').innerText = score;

    let porcentagem = (score / (total * 10)) * 100;
    document.getElementById('progress-fill').style.width = `${porcentagem}%`;

    let badge = document.getElementById('badge');

    if (porcentagem === 100) {
        badge.innerHTML = '<i class="fas fa-trophy"></i> Mestre Financeiro! 🎉';
    } else if (porcentagem >= 60) {
        badge.innerHTML = '<i class="fas fa-medal"></i> Especialista em Finanças! 🥈';
    } else if (porcentagem >= 30) {
        badge.innerHTML = '<i class="fas fa-award"></i> Iniciante Financeiro! 🥉';
    } else {
        badge.innerHTML = '<i class="fas fa-face-sad-tear"></i> Continue praticando!';
    }

});
