const form = document.getElementById('formAtendimento');
const listaAtendimentos = document.getElementById('listaAtendimentos');
const mensagemVazia = document.getElementById('mensagemVazia');
const busca = document.getElementById('busca');
const filtroStatus = document.getElementById('filtroStatus');

let atendimentos = [];

async function buscarAtendimentos() {
  const resposta = await fetch('/api/atendimentos');

  if (!resposta.ok) {
    throw new Error('Nao foi possivel carregar os atendimentos.');
  }

  atendimentos = await resposta.json();
  renderizarAtendimentos();
}

async function salvarAtendimento(atendimento) {
  const resposta = await fetch('/api/atendimentos', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(atendimento)
  });

  if (!resposta.ok) {
    throw new Error('Nao foi possivel salvar o atendimento.');
  }

  return resposta.json();
}

async function removerAtendimento(id) {
  const resposta = await fetch(`/api/atendimentos/${encodeURIComponent(id)}`, {
    method: 'DELETE'
  });

  if (!resposta.ok) {
    throw new Error('Nao foi possivel excluir o atendimento.');
  }
}

function formatarData(dataISO) {
  const data = new Date(dataISO);
  return data.toLocaleDateString('pt-BR') + ' ' + data.toLocaleTimeString('pt-BR', {
    hour: '2-digit',
    minute: '2-digit'
  });
}

function classeStatus(status) {
  if (status === 'Pendente') return 'pendente';
  if (status === 'Em andamento') return 'andamento';
  return 'concluido';
}

function atualizarIndicadores() {
  document.getElementById('totalAtendimentos').textContent = atendimentos.length;
  document.getElementById('totalPendentes').textContent = atendimentos.filter(item => item.status === 'Pendente').length;
  document.getElementById('totalAndamento').textContent = atendimentos.filter(item => item.status === 'Em andamento').length;
  document.getElementById('totalConcluidos').textContent = atendimentos.filter(item => item.status === 'Concluído').length;
}

function renderizarAtendimentos() {
  const termo = busca.value.toLowerCase().trim();
  const statusSelecionado = filtroStatus.value;

  const atendimentosFiltrados = atendimentos.filter(item => {
    const combinaBusca =
      item.nome.toLowerCase().includes(termo) ||
      item.servico.toLowerCase().includes(termo) ||
      item.telefone.toLowerCase().includes(termo);

    const combinaStatus = statusSelecionado === 'Todos' || item.status === statusSelecionado;

    return combinaBusca && combinaStatus;
  });

  listaAtendimentos.innerHTML = '';

  if (atendimentosFiltrados.length === 0) {
    mensagemVazia.style.display = 'block';
  } else {
    mensagemVazia.style.display = 'none';
  }

  atendimentosFiltrados.forEach(item => {
    const linha = document.createElement('tr');

    linha.innerHTML = `
      <td>${formatarData(item.data)}</td>
      <td>${item.nome}</td>
      <td>${item.telefone}</td>
      <td>${item.servico}</td>
      <td><span class="badge ${classeStatus(item.status)}">${item.status}</span></td>
      <td><button class="btn perigo" onclick="excluirAtendimento('${item.id}')">Excluir</button></td>
    `;

    listaAtendimentos.appendChild(linha);
  });

  atualizarIndicadores();
}

async function excluirAtendimento(id) {
  const confirmar = confirm('Deseja realmente excluir este atendimento?');

  if (!confirmar) return;

  try {
    await removerAtendimento(id);
    atendimentos = atendimentos.filter(item => item.id !== id);
    renderizarAtendimentos();
  } catch (erro) {
    alert(erro.message);
  }
}

form.addEventListener('submit', async function(event) {
  event.preventDefault();

  const novoAtendimento = {
    nome: document.getElementById('nome').value.trim(),
    telefone: document.getElementById('telefone').value.trim(),
    servico: document.getElementById('servico').value,
    status: document.getElementById('status').value,
    observacoes: document.getElementById('observacoes').value.trim()
  };

  try {
    const atendimentoSalvo = await salvarAtendimento(novoAtendimento);
    atendimentos.unshift(atendimentoSalvo);
    form.reset();
    renderizarAtendimentos();

    alert('Atendimento salvo com sucesso!');
  } catch (erro) {
    alert(erro.message);
  }
});

busca.addEventListener('input', renderizarAtendimentos);
filtroStatus.addEventListener('change', renderizarAtendimentos);

buscarAtendimentos().catch(erro => {
  mensagemVazia.textContent = erro.message;
  mensagemVazia.style.display = 'block';
});
