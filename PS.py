# Consultor de Problemas Operacionais — Streamlit
# Inicia perguntando "Em que posso ajudar?" e mostra problemas + perguntas + soluções
# Suporta importar/exportar a base (JSON) e cadastrar novos problemas

import json
import io
import streamlit as st

# =========================
# 1) Base padrão de problemas
# =========================
DEFAULT_PROBLEMAS = {
    "estufa quebrada": [
        {"pergunta": "Existe outra estufa disponível?", "solucao": "Use a outra estufa disponível."},
        {"pergunta": "Existe equipamento alternativo com controle de temperatura?", "solucao": "Use o equipamento alternativo ajustando os parâmetros."},
        {"pergunta": "É possível enviar a amostra para outro laboratório?", "solucao": "Envie a amostra para outro laboratório e registre."},
        {"pergunta": "É possível reagendar o teste?", "solucao": "Reagende o teste e ajuste o cronograma."},
        {"pergunta": "", "solucao": "Escale o problema para o gestor responsável."}
    ],
    "falta de matéria-prima": [
        {"pergunta": "Existe fornecedor alternativo disponível?", "solucao": "Acione o fornecedor alternativo."},
        {"pergunta": "É possível usar um material substituto sem comprometer o processo?", "solucao": "Use o material substituto aprovado."},
        {"pergunta": "É possível transferir estoque de outra unidade?", "solucao": "Solicite transferência de estoque."},
        {"pergunta": "", "solucao": "Escale para compras para negociação emergencial."}
    ],
    "falta de insumos para testes": [
        {"pergunta": "Existe estoque em outra unidade?", "solucao": "Solicite transferência do insumo."},
        {"pergunta": "É possível adquirir insumo emergencialmente?", "solucao": "Realize compra emergencial com aprovação."},
        {"pergunta": "É possível emprestar de outro setor/unidade?", "solucao": "Solicite empréstimo temporário do insumo."},
        {"pergunta": "", "solucao": "Reagende o teste e informe a equipe."}
    ],
    "condições de temperatura/umidade fora da faixa": [
        {"pergunta": "O sistema de controle ambiental está ligado/ajustado?", "solucao": "Ligue/ajuste o sistema de climatização e aguarde estabilizar."},
        {"pergunta": "Existe equipamento/ambiente reserva dentro da faixa?", "solucao": "Transfira o material para o ambiente/equipamento adequado."},
        {"pergunta": "O desvio é pequeno e o método prevê tolerância?", "solucao": "Siga conforme tolerância do método, registrando o desvio."},
        {"pergunta": "", "solucao": "Escale para manutenção predial e registre a ocorrência."}
    ],
    "falta de EPI": [
        {"pergunta": "Existe EPI equivalente aprovado em estoque?", "solucao": "Utilize o EPI equivalente aprovado pelo SESMT."},
        {"pergunta": "Outro setor pode emprestar EPI?", "solucao": "Solicite empréstimo de EPI a outro setor."},
        {"pergunta": "Há reposição emergencial disponível?", "solucao": "Solicite compra/reposição emergencial ao almoxarifado."},
        {"pergunta": "", "solucao": "Interrompa a atividade e acione Segurança do Trabalho."}
    ],
    "desconhecimento do escopo da atividade": [
        {"pergunta": "Há procedimento operacional padrão (POP) disponível?", "solucao": "Leia e siga o POP/documento de referência."},
        {"pergunta": "Existe alguém experiente disponível para orientar?", "solucao": "Solicite orientação a um colaborador/gestor experiente."},
        {"pergunta": "É possível receber treinamento rápido antes de executar?", "solucao": "Receba treinamento breve e documentado."},
        {"pergunta": "", "solucao": "Escale para o gestor e formalize a necessidade de treinamento."}
    ],
    "equipamentos de condicionamento fora de funcionamento": [
        {"pergunta": "Há equipamento reserva disponível?", "solucao": "Utilize o equipamento reserva e registre o desvio."},
        {"pergunta": "É possível manutenção rápida?", "solucao": "Acione manutenção imediata e priorize a correção."},
        {"pergunta": "Pode terceirizar/transferir temporariamente o processo?", "solucao": "Envie a amostra para parceiro/terceiro homologado."},
        {"pergunta": "", "solucao": "Replaneje a atividade e informe o gestor."}
    ]
}

# =========================
# 2) Helpers de estado/base
# =========================
def get_kb():
    """Retorna a base ativa (importada pelo usuário ou a padrão)."""
    if "kb" not in st.session_state:
        st.session_state.kb = DEFAULT_PROBLEMAS.copy()
    return st.session_state.kb

def reset_answers(selected):
    """Limpa respostas salvas quando o problema muda."""
    for k in list(st.session_state.keys()):
        if k.startswith(f"ans::{selected}::"):
            del st.session_state[k]

# =========================
# 3) UI — Layout
# =========================
st.set_page_config(page_title="Consultor de Problemas", page_icon="🛠️", layout="centered")

with st.sidebar:
    st.markdown("## ⚙️ Base de conhecimento")
    kb = get_kb()

    # Importar JSON
    up = st.file_uploader("Importar base (.json)", type=["json"])
    if up is not None:
        try:
            data = json.load(up)
            # aceita {"problemas": {...}} ou direto {...}
            if isinstance(data, dict) and "problemas" in data and isinstance(data["problemas"], dict):
                st.session_state.kb = data["problemas"]
            elif isinstance(data, dict):
                st.session_state.kb = data
            st.success("Base importada com sucesso!")
        except Exception as e:
            st.error(f"Falha ao importar: {e}")

    # Exportar JSON
    export_str = json.dumps(kb,ensure_ascii=False,indent=2)
    st.download_button("⬇️ Baixar base (JSON)", data=export_str, file_name="problemas.json", mime="application/json")

    st.markdown("---")
    with st.expander("➕ Cadastrar novo problema"):
        novo_nome = st.text_input("Nome do problema")
        qtd = st.number_input("Quantas perguntas deseja adicionar?", min_value=1, max_value=15, value=3, step=1)
        perguntas = []
        solucoes = []
        for i in range(int(qtd)):
            perguntas.append(st.text_input(f"Pergunta {i+1} (resposta 'Sim' ativa a solução)", key=f"np_{i}"))
            solucoes.append(st.text_input(f"Solução {i+1}", key=f"ns_{i}"))
        fallback = st.text_input("Solução final (se nenhuma resposta for 'Sim')", value="Encaminhar para responsável.")
        if st.button("Salvar problema"):
            if novo_nome.strip():
                pares = []
                for p, s in zip(perguntas, solucoes):
                    if p.strip() and s.strip():
                        pares.append({"pergunta": p.strip(), "solucao": s.strip()})
                pares.append({"pergunta": "", "solucao": fallback.strip() or "Encaminhar para responsável."})
                kb[novo_nome.strip().lower()] = pares
                st.success(f"Problema '{novo_nome}' adicionado!")
            else:
                st.warning("Dê um nome para o problema.")

# =========================
# 4) Conteúdo principal
# =========================
st.title("🛠️ Consultor de Problemas Operacionais")
st.subheader("Em que posso ajudar?")

kb = get_kb()
nomes = list(kb.keys())
if not nomes:
    st.info("Nenhum problema cadastrado. Adicione pela barra lateral.")
    st.stop()

# Seleção de problema
selecionado = st.selectbox("Selecione um problema:", options=nomes, index=0, format_func=lambda x: x.title())

# Se o usuário trocar o problema, limpamos respostas antigas
if "last_selected" not in st.session_state:
    st.session_state.last_selected = selecionado
elif st.session_state.last_selected != selecionado:
    reset_answers(st.session_state.last_selected)
    st.session_state.last_selected = selecionado

st.markdown("### 🔎 Diagnóstico")
itens = kb[selecionado]

# Percorre perguntas em ordem; interrompe na primeira resposta "Sim" ou ao cair na solução final
solucao_encontrada = None
for i, item in enumerate(itens):
    pergunta = item.get("pergunta", "")
    solucao = item.get("solucao", "")

    if pergunta == "":
        # fallback
        if solucao_encontrada is None:
            solucao_encontrada = solucao
        break

    key = f"ans::{selecionado}::{i}"
    escolha = st.radio(pergunta, options=["Ainda não respondi", "Sim", "Não"], index=0, key=key, horizontal=True)

    if escolha == "Sim" and solucao_encontrada is None:
        solucao_encontrada = solucao
        # mesmo encontrando solução, ainda renderizamos os widgets abaixo,
        # mas não perguntamos mais nada lógico. Saímos do loop:
        break

# Mostrar solução
st.markdown("### ✅ Passo recomendado")
if solucao_encontrada:
    st.success(f"➡ {solucao_encontrada}")
else:
    st.info("Responda às perguntas acima para obter um passo recomendado.")

# Ações
col1, col2 = st.columns(2)
with col1:
    if st.button("🔄 Reiniciar respostas"):
        reset_answers(selecionado)
        st.experimental_rerun()
with col2:
    if st.button("📝 Registrar ocorrência (texto)"):
        st.session_state.show_report = True

# Registro simples (texto)
if st.session_state.get("show_report"):
    st.markdown("#### Registro rápido")
    txt = st.text_area("Descreva o ocorrido (opcional)")
    if st.button("Salvar observação"):
        st.session_state.last_note = txt.strip()
        st.success("Observação registrada (mantida nesta sessão).")
