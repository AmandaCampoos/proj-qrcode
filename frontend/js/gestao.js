const API_URL = "http://127.0.0.1:8000";

const formSala = document.getElementById("form-sala");
const formAgendamento = document.getElementById("form-agendamento");
const listaSalas = document.getElementById("lista-salas");
const listaAgendamentos = document.getElementById("lista-agendamentos");
const selectSala = document.getElementById("agendamento-sala");

function mostrarMensagem(elemento, texto, tipo) {
    elemento.hidden = false;
    elemento.textContent = texto;
    elemento.className = `form-message ${tipo}`;
}

async function carregarSalas() {
    listaSalas.innerHTML = '<div class="dashboard-message">Carregando salas...</div>';

    try {
        const response = await fetch(`${API_URL}/salas/`);
        if (!response.ok) throw new Error("Falha ao consultar salas");

        const salas = await response.json();
        renderizarSalas(salas);
        preencherSelectSalas(salas);
    } catch (error) {
        listaSalas.innerHTML = '<div class="dashboard-message error">Não foi possível carregar as salas.</div>';
    }
}

function renderizarSalas(salas) {
    if (salas.length === 0) {
        listaSalas.innerHTML = '<div class="empty-state"><h3>Nenhuma sala cadastrada</h3><p>Use o formulário acima para cadastrar o primeiro ambiente.</p></div>';
        return;
    }

    listaSalas.innerHTML = "";

    salas.forEach((sala) => {
        const card = document.createElement("article");
        card.className = "room-card-management";

        const nomeTipo = formatarTipo(sala.tipo);
        const status = sala.status === "indisponivel" ? "Indisponível" : "Disponível";

        card.innerHTML = `
            <div class="room-card-top">
                <div class="room-symbol">${nomeTipo === "Laboratório" ? "💻" : "🏫"}</div>
                <span class="room-status ${sala.status === "indisponivel" ? "busy" : "available"}">${status}</span>
            </div>
            <h3>${escapeHtml(sala.nome)}</h3>
            <p>${escapeHtml(sala.bloco || "Local não informado")}</p>
            <div class="room-meta">
                <span>${nomeTipo}</span>
                <span>${sala.capacidade} lugares</span>
            </div>
            <button class="room-action" data-sala-id="${sala.id}" data-sala-nome="${escapeHtml(sala.nome)}">Agendar esta sala</button>
        `;

        listaSalas.appendChild(card);
    });

    document.querySelectorAll(".room-action").forEach((botao) => {
        botao.addEventListener("click", () => {
            selectSala.value = botao.dataset.salaId;
            document.getElementById("titulo-agendamento").focus();
        });
    });
}

function preencherSelectSalas(salas) {
    selectSala.innerHTML = '<option value="">Selecione uma sala</option>';

    salas.forEach((sala) => {
        const option = document.createElement("option");
        option.value = sala.id;
        option.textContent = `${sala.nome} — ${sala.bloco || "Sem bloco"}`;
        selectSala.appendChild(option);
    });
}

async function carregarAgendamentos() {
    try {
        const response = await fetch(`${API_URL}/agendamentos/`);
        if (!response.ok) throw new Error("Falha ao consultar agendamentos");

        const agendamentos = await response.json();
        renderizarAgendamentos(agendamentos);
    } catch (error) {
        listaAgendamentos.innerHTML = '<div class="dashboard-message error">Não foi possível carregar os agendamentos.</div>';
    }
}

async function renderizarAgendamentos(agendamentos) {
    if (agendamentos.length === 0) {
        listaAgendamentos.innerHTML = '<div class="empty-state"><h3>Nenhum agendamento</h3><p>Os horários reservados aparecerão nesta lista.</p></div>';
        return;
    }

    const response = await fetch(`${API_URL}/salas/`);
    const salas = response.ok ? await response.json() : [];
    const nomesSalas = Object.fromEntries(salas.map((sala) => [sala.id, sala.nome]));

    listaAgendamentos.innerHTML = "";

    agendamentos
        .filter((agendamento) => agendamento.status !== "cancelado")
        .sort((a, b) => new Date(a.inicio) - new Date(b.inicio))
        .forEach((agendamento) => {
            const item = document.createElement("article");
            item.className = "booking-item";
            item.innerHTML = `
                <div>
                    <span class="booking-date">${formatarDataCompleta(agendamento.inicio)}</span>
                    <h3>${escapeHtml(agendamento.titulo)}</h3>
                    <p>${escapeHtml(nomesSalas[agendamento.sala_id] || `Sala #${agendamento.sala_id}`)} · ${formatarHora(agendamento.inicio)} às ${formatarHora(agendamento.fim)}</p>
                </div>
                <span class="status status-resolvido">Confirmado</span>
            `;
            listaAgendamentos.appendChild(item);
        });
}

formSala.addEventListener("submit", async (event) => {
    event.preventDefault();
    const mensagem = document.getElementById("mensagem-sala");

    const payload = {
        nome: document.getElementById("nome-sala").value.trim(),
        bloco: document.getElementById("bloco-sala").value.trim() || null,
        descricao: document.getElementById("descricao-sala").value.trim() || null,
        qr_code: document.getElementById("qr-sala").value.trim(),
        tipo: document.getElementById("tipo-sala").value,
        capacidade: Number(document.getElementById("capacidade-sala").value),
        status: "disponivel",
    };

    try {
        const response = await fetch(`${API_URL}/salas/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Não foi possível cadastrar a sala.");

        mostrarMensagem(mensagem, `Sala cadastrada com sucesso: ${data.nome}`, "success");
        formSala.reset();
        document.getElementById("capacidade-sala").value = 30;
        await carregarSalas();
    } catch (error) {
        mostrarMensagem(mensagem, error.message, "error");
    }
});

formAgendamento.addEventListener("submit", async (event) => {
    event.preventDefault();
    const mensagem = document.getElementById("mensagem-agendamento");

    const inicio = document.getElementById("inicio-agendamento").value;
    const fim = document.getElementById("fim-agendamento").value;

    if (!selectSala.value) {
        mostrarMensagem(mensagem, "Selecione uma sala.", "error");
        return;
    }

    const payload = {
        sala_id: Number(selectSala.value),
        titulo: document.getElementById("titulo-agendamento").value.trim(),
        descricao: document.getElementById("descricao-agendamento").value.trim() || null,
        inicio: new Date(inicio).toISOString(),
        fim: new Date(fim).toISOString(),
    };

    try {
        const response = await fetch(`${API_URL}/agendamentos/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Não foi possível criar o agendamento.");

        mostrarMensagem(mensagem, "Agendamento confirmado. Não existe conflito de horário.", "success");
        formAgendamento.reset();
        await carregarAgendamentos();
    } catch (error) {
        mostrarMensagem(mensagem, error.message, "error");
    }
});

document.getElementById("btn-atualizar-salas").addEventListener("click", async () => {
    await carregarSalas();
    await carregarAgendamentos();
});

function formatarTipo(tipo) {
    const tipos = {
        laboratorio: "Laboratório",
        sala_aula: "Sala de aula",
        auditorio: "Auditório",
        laboratorio_rede: "Laboratório de redes",
    };
    return tipos[tipo] || tipo;
}

function formatarDataCompleta(valor) {
    return new Date(valor).toLocaleDateString("pt-BR", { weekday: "short", day: "2-digit", month: "short" });
}

function formatarHora(valor) {
    return new Date(valor).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
}

function escapeHtml(valor) {
    return String(valor)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}

carregarSalas();
carregarAgendamentos();
