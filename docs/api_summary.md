# Documentação da API NoviGest v6 - Resumo Completo

Este documento contém o mapeamento completo dos endpoints, parâmetros, capacidades e limitações extraídos da documentação do Postman.


## Teste Apps Ws
**Método**: `GET` | **Endpoint**: `teste`

**Descrição**: <p>Teste para confirmar se o servidor está à escuta.</p>



## Teste API
**Método**: `GET` | **Endpoint**: `novigest-api/teste`

**Descrição**: <p>Teste para confirmar se a API está ativa e à escuta.</p>



## [1] Obter Clinicas
**Método**: `GET` | **Endpoint**: `novigest-api/clinicas`

**Descrição**: <p>Lista as clínicas configuradas no NoviGest em: Conf - CC - Sites.</p>
<p>Se alguma clínica não for para estar visivel, colocar check em "Site inativo no NoviSmile".</p>



## [2] Pesquisa de médicos
**Método**: `GET` | **Endpoint**: `novigest-api/medicos`

**Descrição**: <p>Caso queiram ocultar algum médico desta lista, na ficha do mesmo no NG (Conf - Segurança - Utilizadores - Médicos), no separador "NoviSmile" retirar "Corpo Clínico".</p>
<div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>2A - por clínica</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?clinicaId={{clinicaId}}[&amp;corpoClinico={{true/false}}]</code></td>
</tr>
<tr>
<td>Lista os médicos que têm acesso à clínica identificada, filtrando a permissão de corpo clínico.</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>2B - por ID</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?medicoId={{medicoId}}</code></td>
</tr>
<tr>
<td>Lista com um médico que faça match com esse id.</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>2C - por contacto</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?contacto={{contacto}}</code></td>
</tr>
<tr>
<td>Lista medicos com esse contacto no campo de telemóvel ou telefone.</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>2D - por Ato</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?clinicaId={{clinicaId}}&amp;atoId={{atoId}}[&amp;corpoClinico={{true/false}}]</code></td>
</tr>
<tr>
<td>Lista de médicos que fazem certo ato, filtrando a permissão de corpo clínico.  <br />Estes resultados são configurados em Conf - Agenda - Atos.  <br />  <br />Cada ato deve ter um nome curto (código), uma descrição (como será apresentado ao paciente), ter um serviço associado, ter uma especialidade associada e estar ativo. Posteriormente, na opção "Médicos", passar para a lista da direita os médicos que fazem este ato.  <br />  <br />Por default, vagas para o médico vão ser apresentadas de acordo com a duração definida no horário; mas se para um ato especifico for necessário reajustar a duração, então escrever a duração em minutos no campo "Duração".  <br />  <br />Para o médico ficar visivel na API, colocar check em "NS", "EM" e "PM".</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>2E - por especialidade</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?clinicaId={{clinicaId}}&amp;especialidadeId={{especialidadeId}}[&amp;corpoClinico={{true/false}}]</code></td>
</tr>
<tr>
<td>Lista médicos de certa especialidade, filtrando a permissão de corpo clínico.  <br />  <br />Cada médico está associado a uma e uma só especialidade.  <br />  <br />Na ficha do médico, a especialidade do mesmo é configurada na combo "Tabela Tratamentos"..</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>2F - por ato/especialidade</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?clinicaId={{clinicaId}}&amp;atoId={{atoId}}&amp;especialidadeId={{especialidadeId}}[&amp;corpoClinico={{true/false}}]</code></td>
</tr>
<tr>
<td>Pesquisa médicos do ato.  <br />Se atoId for null ou resultado vazio, pesquisa pela especialidade.</td>
</tr>
</tbody>
</table>
</div>


## [3] Especialidades
**Método**: `GET` | **Endpoint**: `novigest-api/consultas/especialidades`

**Descrição**: <p>Lista de especialidades configuradas e ativas no novigest.</p>
<p>Para ocultar uma especialidade desta lista, ir a Conf - Clinica - Especialidades - selecionar especialidade e colocar check em "Especialidade Inativa".</p>



## [4] Pesquisa de Vagas
**Método**: `GET` | **Endpoint**: `novigest-api/consultas/vagas`

**Descrição**: <p>Só é possível pesquisar vagas no futuro.</p>
<p>As vagas disponíveis vão depender dos horários que a clínica configurar para os médicos e quais podem ficar visiveis na API.</p>
<p>Configurar em Conf - Agenda - Horários - Turnos do Horário. Colocar check em NoviSmile.</p>
<p>Para além disso, em Módulos - API NG - Config - Base pode ser configurada a antecedência de marcação e qual a data máximo que pode marcar.</p>
<p>Por exemplo: n"ão quero que os pacientes possam marcar para hoje nem amanhã, então pode ser configurada antecedência de 36 horas. E também não quero que os pacientes façam marcações para daqui a 2 anos, máximo 9 meses é aceitável"</p>
<div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>4A - Todas</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?dataInicio=YYYY-MM-DD&amp;dataFim=YYYY-MM-DD</code></td>
</tr>
<tr>
<td>Lista todas as vagas disponíveis, para qualquer médico e qualquer clínica.  <br />O intervalo máximo de procura é de <strong>10 dias</strong>.</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>4B - Por clínica</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?dataInicio=YYYY-MM-DD&amp;dataFim=YYYY-MM-DD&amp;clinicaId={{clinicaId}}</code></td>
</tr>
<tr>
<td>Lista todas as vagas disponíveis, para qualquer médico de uma clínica específica.  <br />O intervalo máximo de procura é de <strong>10 dias</strong>.</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>4C - do médico na clínica</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?dataInicio=YYYY-MM-DD&amp;dataFim=YYYY-MM-DD&amp;clinicaId={{clinicaId}}&amp;medicoId={{medicoId}}</code></td>
</tr>
<tr>
<td>Lista todas as vagas disponíveis para um médico, numa clínica específica.  <br />O intervalo máximo de procura é de <strong>60 dias</strong>.</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>4D - do médico em qualquer clínica</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?dataInicio=YYYY-MM-DD&amp;dataFim=YYYY-MM-DD&amp;medicoId={{medicoId}}</code></td>
</tr>
<tr>
<td>Lista todas as vagas disponíveis para um médico, em todas as clínicas.  <br />O intervalo máximo de procura é de <strong>60 dias</strong>.</td>
</tr>
</tbody>
</table>
</div>


## [5] Criar Pedido Marcacao
**Método**: `POST` | **Endpoint**: `novigest-api/pedidomarcacao`

**Descrição**: <p>O pedido de marcação não afeta a agenda no NoviGest.</p>
<p>É criada uma tarefa do tipo API_MARC_PEDIDO no módulo de tarefas.</p>
<p>Previamente, devem estar configurados responsáveis para visualizar e tratar estes pedidos.</p>
<p>Ao receber um pedido de marcação, a clínica deve contactar o paciente e proceder à respetiva marcação manual no novigest.</p>
<p>Para atribuir utilizadores responsáveis por estas tarefas: Conf - Tarefas - API_MARC_PEDIDO - inserir - colocar check nas 4 opções.</p>
<p>Alguns campos são obrigatórios. Sugere-se que no campo "dadosPaciente" se coloque informação recolhida sobre o mesmo, por exemplo, o nome, contacto, email.</p>
<p>Caso o pacienteId não seja enviado, o sistema vai procurar por contacto um paciente para a tarefa ficar associado ao mesmo.</p>


**Corpo da Pesquisa (Body)**:
```json
{
    "clinicaId": 1,
    "medicoId": 1, //opcional
    "especialidadeId": 1, //opcional
    "pacienteId": 1, //opcional
    "telemovel": 910000000,
    "motivo": "teste 2",
    "dadosPaciente": "Nome: Pedro Almeira\n Contacto: 910000000\n Preferencia: 10h"
}
```


## [6] Reserva na Agenda
**Método**: `POST` | **Endpoint**: `novigest-api/reservaagenda`

**Descrição**: <p>É criada uma reserva na agenda associada ao paciente definido pela configuração da API (normalmente "MARCADO PELO SITE" ou "MARCADO PELA API"), na agenda do médico e na vaga previamente selecionada.</p>
<p>A clínica deve analisar regularmente o histórico de marcações desse paciente, criar a ficha do paciente que fez o pedido (se ainda não existir) e posteriormente passar a marcação para esse paciente.</p>
<p>O campo de notas deve incluir informações como o motivo, nome, contacto e outras questões que podem ser pedidas em formulário.</p>


**Corpo da Pesquisa (Body)**:
```json
{
    "clinicaId": 1,
    "medicoId": 1,
    "dataInicio": "2025-03-25 00:00",
    "duracao": 90,
    "notas": "Nome: Bla bla bla\nContacto: XPTO\n Motivo: ABC"
}
```


## [7] Lista Marcações
**Método**: `GET` | **Endpoint**: `novigest-api/consultas/todas`

**Descrição**: <p>O intervalo máximo de procura é de <strong>31 dias</strong>.</p>
<p>Para filtrar as consultas pelo estado, pode passar um ou mais parâmetros "statusId".</p>
<div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>[7A] Lista Marcações da Clínica</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?dataInicio=YYYY-MM-DD&amp;dataFim=YYYY-MM-DD&amp;clinicaId={{clinicaId}}</code></td>
</tr>
<tr>
<td>Lista de marcações de uma clínica nesse intervalo.</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>7B</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?dataInicio=YYYY-MM-DD&amp;dataFim=YYYY-MM-DD&amp;clinicaId={{clinicaId}}&amp;medicoId={{medicoId}}</code></td>
</tr>
<tr>
<td>Lista de marcações de um médico, em qualquer clínica</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>7C</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?dataInicio=YYYY-MM-DD&amp;dataFim=YYYY-MM-DD&amp;clinicaId={{clinicaId}}&amp;medicoId={{medicoId}}&amp;clinicaId={{clinicaId}}</code></td>
</tr>
<tr>
<td>Lista de marcações de um médico, numa certa clínica</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>7D - Por especialidade</strong> <em><strong>BREVEMENTE</strong></em></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?dataInicio=YYYY-MM-DD&amp;dataFim=YYYY-MM-DD&amp;clinicaId={{clinicaId}}&amp;especialidadeId={{especialidadeId}}</code></td>
</tr>
<tr>
<td>Lista de marcações de uma especialidade, numa certa clínica</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>7E - por ato</strong> <em><strong>BREVEMENTE</strong></em></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?dataInicio=YYYY-MM-DD&amp;dataFim=YYYY-MM-DD&amp;clinicaId={{clinicaId}}&amp;atoId={{atoId}}</code></td>
</tr>
<tr>
<td>Lista de marcações de um certo ato, numa certa clínica</td>
</tr>
</tbody>
</table>
</div>


## [8] Lista de aniversário
**Método**: `GET` | **Endpoint**: `novigest-api/pacientes/aniversarios?data=2025-04-02`

**Descrição**: <p>Lista de pacientes com aniversário nesse dia e mês (ano é ignorado).</p>
<p>No NoviGest, a clínica pode usar o módulo de consentimentos para o paciente indicar se consente o envio de SMS de aniversário (campo consentSmsAniv).</p>



## [9] Pesquisa de pacientes
**Método**: `GET` | **Endpoint**: `novigest-api/pacientes/pesquisa`

**Descrição**: <p>Pesquisa de pacientes.</p>
<div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>9A - por contacto</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?contacto={{contacto}}</code></td>
</tr>
<tr>
<td>Lista de pacientes com este contacto definido no telemóvel ou telefone</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>9B - por id</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?pacienteId={{pacienteId}}</code></td>
</tr>
<tr>
<td>Lista com um paciente com esse id</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>9C - por nif</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?nif={{nif}}</code></td>
</tr>
<tr>
<td>Lista com pacientes com esse NIF (pode ser mais do que um)  <br />No NoviGest, o campo NIF não é um campo único, pode haver repetições.</td>
</tr>
</tbody>
</table>
</div>


## [10] Lista Consultas do Paciente
**Método**: `GET` | **Endpoint**: `novigest-api/pacientes/consultas`

**Descrição**: <p>Lista de consultas de pacientes.</p>
<div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>10A - por contacto</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?contacto={{contacto}}</code></td>
</tr>
<tr>
<td>Lista de pacientes com este contacto definido no telemóvel ou telefone e respetivas marcações</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>10B - por id</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?pacienteId={{pacienteId}}</code></td>
</tr>
<tr>
<td>Lista com um paciente com esse id e respetivas marcações.</td>
</tr>
</tbody>
</table>
</div>


## [11] Confirmar/Desmarcar
**Método**: `PUT` | **Endpoint**: `novigest-api/consultas/confirmar`

**Descrição**: <p>Altera o estado de uma consulta para CONFIRMADA ou DESMARCADO.</p>
<p>É passível de parametrização com quanto tempo de antecedência uma consulta pode ser desmarcada ou confirmada, em Módulos - API NG - Config. - Base</p>
<p>Verificar as flags "podeDesmarcar" e "podeConfirmar" no objeto da consulta.</p>



## [12] Avaliar consulta
**Método**: `POST` | **Endpoint**: `novigest-api/consultas/avaliar`

**Descrição**: <p>Avalia a consulta de 1 (muito mau) a 5 (muito bom). Ter em conta que só podem ser avaliadas as consultas com podeAvaliar=TRUE.</p>
<p>Após a avaliação, surgirá um ícone na agenda a identificar que foi alterado via API.</p>
<p>É passível de parametrização até quando o paciente pode avaliar a consulta (1 até 7 dias após consulta), em Módulos - API NG - Config - Base.</p>



## [13] Editar Consulta
**Método**: `PUT` | **Endpoint**: `novigest-api/marcacao/editar?marcacaoId=312040`

**Descrição**: <p>só podem ser alteradas consultas com podeReagendar=true.</p>
<p>Os campos que não forem enviados no body mantêm o valor original.</p>
<p>As notas não são substituidas, mas sim acrescentadas às notas existentes.</p>
<p>Não é permitido alterar uma marcação para o estado LANÇADA.</p>


**Corpo da Pesquisa (Body)**:
```json
{
    "dataInicio": "2025-03-27 16:00", //opcional
    "duracao": 30,//opcional
    "atoId": "1",//opcional
    "convenioId" : 5,//opcional
    "notas": "teste aaaa"
}
```


## Criar Paciente
**Método**: `POST` | **Endpoint**: `novigest-api/pacientes/criar`

**Descrição**: <p>Regras:</p>
<ol>
<li><p>Não fazemos validação se o paciente poderá existir.</p>
</li>
<li><p>O nome deve conter pelo menos 2 palavras</p>
</li>
<li><p>Se não enviar clinicaId, vai assumir a primeira da base de dados</p>
</li>
<li><p>Na nacionalidade, é expectável receber um código de 3 letras do país (PRT, ESP, FRA ...)</p>
</li>
<li><p>"codPostal1" é expectável receber um código de 4 dígitos</p>
</li>
<li><p>"codPostal2" é expectável receber um código de 3 dígitos</p>
</li>
<li><p>No "sexo", as opções possíveis são "M", "F" ou "N/D"</p>
</li>
<li><p>Se não enviar uma entidadePrincipal, vai ficar associado a Particular</p>
</li>
</ol>


**Corpo da Pesquisa (Body)**:
```json
{
    "nome": "teste nome",
    "dataNascimento": "2001-01-01",
    "nacionalidade": "PRT",
    "nif": "227621425",
    "sns": "1000002555878",
    "morada": "Rua Prof Bento Jesus Caraça",
    "codPostal1": "4470",
    "codPostal2": "077",
    "localidade": "Maia",
    "telemovel": "916102022",
    "telefone": "221212588",
    "emergencia": "325875225",
    "outro": "214002588",
    "email": "ana.ramos@tactis...pt",
    "entidadePrincipal": 1,
    "beneficiario": "benef"
}
```


## [15] Entidades Ativas
**Método**: `GET` | **Endpoint**: `novigest-api/entidades/ativas`

**Descrição**: <p>Lista de entidades ativas.</p>
<div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>15A - todas</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td>Lista das entidades configuradas e ativas.</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>15B - comuns médico/paciente</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td>Listas das entidades configuradas e ativas no servidor comuns entre um paciente e um médico.</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>15C - do paciente</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td>Lista das entidades ativas do paciente.</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>15D - do médico</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td>Lista das entidades ativas do médico.  <br />Na ficha do médico (Conf - Segurança - Utilizadores - Médicos - Acordos), pode ser assinalado caso o médico não tenha um certo acordo com entidade.</td>
</tr>
</tbody>
</table>
</div>


## [16] Atos Ativos
**Método**: `GET` | **Endpoint**: `novigest-api/consultas/atos`

**Descrição**: <p>Lista de atos.</p>
<div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>16A</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td>Lista de todos os atos configurados e ativos no servidor.</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>16B</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td>Lista de atos ativos associados a esta epsecialidade.</td>
</tr>
</tbody>
</table>
</div>


## [17] Estados Ativos
**Método**: `GET` | **Endpoint**: `novigest-api/consultas/estados`

**Descrição**: <div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>[ID] Estado</strong></th>
<th><strong>Titulo</strong></th>
<th><strong>Descrição</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td>[1] - Marcada</td>
<td>OUTRAS</td>
<td>A consulta está agendada.</td>
</tr>
<tr>
<td>[11] - Concluida</td>
<td>REALIZADAS</td>
<td>A consulta foi concluída, mas ainda não foi faturada.</td>
</tr>
<tr>
<td>[12] - Lançada</td>
<td>REALIZADAS</td>
<td>A consulta foi faturada.</td>
</tr>
<tr>
<td>[4] - Presente</td>
<td>OUTRAS</td>
<td>O paciente já se encontra na clínica</td>
</tr>
<tr>
<td>[6] - Faltou</td>
<td>FALTAS</td>
<td>O paciente faltou.</td>
</tr>
<tr>
<td>[2] - Confirmada</td>
<td>OUTRAS</td>
<td>O paciente confirmou a consulta.</td>
</tr>
<tr>
<td>[3] - A Confirmar</td>
<td>OUTRAS</td>
<td>A consulta está pendente de confirmação.</td>
</tr>
<tr>
<td>[5] - Urgente *</td>
<td>OUTRAS</td>
<td></td>
</tr>
<tr>
<td>[7] - Desmarcada *</td>
<td>INATIVAS</td>
<td></td>
</tr>
<tr>
<td>[9] - Cancelada *</td>
<td>INATIVAS</td>
<td></td>
</tr>
<tr>
<td>[8] - Anulada *</td>
<td>INATIVAS</td>
<td></td>
</tr>
<tr>
<td>[10] - Atrasada *</td>
<td>OUTRAS</td>
<td></td>
</tr>
</tbody>
</table>
</div><p>* O nome destes estados pode variar de clínica para clínica.</p>



## [18] Alterar Paciente
**Método**: `PUT` | **Endpoint**: `novigest-api/pacientes/editar?pacienteId=13269`

**Descrição**: <p>Os campos que não forem enviados no body, mantêm o valor original.</p>
<p>Para limpar, envie string vazia.</p>


**Corpo da Pesquisa (Body)**:
```json
{
    "dataNascimento": "2001-01-05",
    "telemovel": "916100002",
    "email": "novo@tactis.pt"
}
```


## [19] Criar Marcacao
**Método**: `POST` | **Endpoint**: `novigest-api/marcacao`

**Corpo da Pesquisa (Body)**:
```json
{
    "clinicaId": 1,
    "medicoId": 1,
    "dataInicio": "2024-11-18 20:00",
    "duracao": 30,
    "pacienteId": 3,
    "convenioId": 1,
    "atoId":2,
    "notas" : "Nota de teste"
}
```


## [20] Obter Tipos Comunicação
**Método**: `GET` | **Endpoint**: `novigest-api/comunicacao/tipos`


## [21] Registar comunicação
**Método**: `POST` | **Endpoint**: `novigest-api/comunicacao/registo`

**Descrição**: <p>Para que o NoviGest fique com o histórico de comunicações associado ao paciente.</p>


**Corpo da Pesquisa (Body)**:
```json
[
    {
        "datahora": "2025-08-28 10:25",
        "tipo": "SMS",
        "direcao": "RECEBIDA",
        "paciente": 1,
        "consulta": 61,
        "contacto": "900000000",
        "descricao": "Paciente: 'Vou chegar atrasado'"
    }
]
```


## [22] Atos e Médicos
**Método**: `GET` | **Endpoint**: `novigest-api/consultas/atosemedicos`

**Descrição**: <p>Lista de todos os atos e respetivos médicos que efetuam esses atos.</p>
<div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th>22A</th>
</tr>
</thead>
<tbody>
<tr>
<td>Lista de todos os atos e respetivos médicos que efetuam esses atos.</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>22B</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td>Lista de todos os atos ativos associados a esta especialidade e os repetivos médicos que praticam o ato.</td>
</tr>
</tbody>
</table>
</div>


## [23] Lista Pacientes Por Ultima Consulta
**Método**: `GET` | **Endpoint**: `novigest-api/consultas/ultimas?dataInicio=2025-06-01&dataFim=2025-06-30`

**Descrição**: <p>O intervalo máximo de procura é de <strong>xx dias, intervalo fechado.</strong></p>
<div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>[23A] Lista Pacientes com ultima marcação no intervalo, sem consulta no futuro</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?dataInicio=YYYY-MM-DD&amp;dataFim=YYYY-MM-DD</code></td>
</tr>
<tr>
<td></td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th><strong>[23B] Lista Pacientes com ultima marcação de uma certa especialidade no intervalo</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?dataInicio=YYYY-MM-DD&amp;dataFim=YYYY-MM-DD&amp;clinicaId={{clinicaId}}&amp;futura={{true/false}}&amp;especialidadeId={{especId}}</code></td>
</tr>
<tr>
<td>Lista os pacientes com ultima consulta dessa especialidade, nesse intervalo. E se têm ou não marcações futuras para essa especialidade</td>
</tr>
</tbody>
</table>
</div><div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th>[23C] <strong>Lista Pacientes com ultima marcação de um certo ato no intervalo</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?dataInicio=YYYY-MM-DD&amp;dataFim=YYYY-MM-DD&amp;clinicaId={{clinicaId}}&amp;futura={{true/false}}&amp;atoId={{atoId}}</code></td>
</tr>
<tr>
<td>Lista os pacientes com ultima consulta desse ato, nesse intervalo. E se têm ou não marcações futuras para esse ato</td>
</tr>
</tbody>
</table>
</div>


## [24] Detalhe de uma consulta
**Método**: `GET` | **Endpoint**: `novigest-api/consultas/detalhe`

**Descrição**: <div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th>[24A] Detalhe da consulta</th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?id={{consultaId}}</code></td>
</tr>
<tr>
<td>Devolve detalhe de uma consulta</td>
</tr>
</tbody>
</table>
</div>


## [25] Pesquisa de orçamentos
**Método**: `GET` | **Endpoint**: `novigest-api/orcamentos/pesquisa?dataInicio=yyyy-MM-dd&dataFim=yyyy-MM-dd`

**Descrição**: <div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th>[25A] Pesquisa de orçamentos</th>
</tr>
</thead>
<tbody>
<tr>
<td>?dataInicio=yyyy-MM-dd&amp;dataFim=yyyy-MM-dd</td>
</tr>
<tr>
<td>Devolve orçamentos que foram criados ou alterados neste intervalo</td>
</tr>
</tbody>
</table>
</div>


## [26] Alteração estado Orçamento
**Método**: `PUT` | **Endpoint**: `novigest-api/orcamentos/resposta`

**Descrição**: <div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th>[26A] Alteração estado Orçamento</th>
</tr>
</thead>
<tbody>
<tr>
<td><code>?id={{consultaId}}</code></td>
</tr>
<tr>
<td>Enviar body.  <br />Estados possíveis: APROVADO, RECUSADO  <br />todos os campos são obrigatórios.</td>
</tr>
</tbody>
</table>
</div>

**Corpo da Pesquisa (Body)**:
```json
{
    "orcamentoId": 1,
    "estado" : "APROVADO",
    "data": "2026-02-07"
}
```


## [27] Pesquisa de consultas
**Método**: `GET` | **Endpoint**: `novigest-api/consultas/pesquisa?dataInicio=yyyy-MM-dd&dataFim=yyyy-MM-dd`

**Descrição**: <div class="click-to-expand-wrapper is-table-wrapper"><table>
<thead>
<tr>
<th>[27A] Pesquisa de consultas</th>
</tr>
</thead>
<tbody>
<tr>
<td>?dataInicio=yyyy-MM-dd&amp;dataFim=yyyy-MM-dd</td>
</tr>
<tr>
<td>Devolve consultas que foram criadas ou alteradas nesse periodo</td>
</tr>
</tbody>
</table>
</div>
