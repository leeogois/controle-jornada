# Controle de Jornada – Packaging (Cervejaria Rio de Janeiro)

Painel para os líderes acompanharem a jornada do time, cruzando o **ponto** (Power BI) com a **catraca**.

- **Acesso:** o `index.html` é protegido por senha. O conteúdo vai criptografado no arquivo (AES-256-GCM, chave PBKDF2-SHA256 com 600 mil iterações), e só quem tem a senha consegue abrir. Os dados do time não ficam em texto aberto neste repositório.
- **Senha:** combinada com o Leonardo. Para tirar o acesso de alguém, troca-se a senha na próxima atualização.
- **Atualização:** só quando o Leonardo pedir no chat. O painel não tem botão de atualizar.

## Fontes

| Dado | De onde vem |
|---|---|
| Marcações do ponto | Power BI, app People BI SAZ → [Controle de Jornada] → página **Marcações** → **Nominais Marcações**. Filtros: Ano ponto 2027, período 13/12/2026 a 13/01/2027, Regional Sudeste, Cervejaria Rio de Janeiro, Área PACKAGING. A tabela é lida na tela, sem exportar. |
| Banco de horas e ocorrências | Mesmo relatório, página **Nominal**. KPIs: Interjornada, Horas Excedentes, Horas Credoras, Irregularidades, Marcações Manuais, Saldo Positivo BH, Saldo Negativo BH. |
| Catraca | Relatório da portaria na rede. O Leonardo roda o `Copiar catraca.bat`, que copia o arquivo mais recente para Downloads como `catraca.xlsx`. É o **único arquivo baixado**. |

## Regras (definidas em 21/12/2026)

### Fraude
Só é fraude quando a **entrada e a saída** do dia foram **manuais, web ponto ou mobile** e a pessoa **não passou na catraca** naquela jornada, nem na entrada nem na saída.
- Se tiver entrada ou saída física, ou qualquer passagem na catraca, **não é fraude**: a pessoa esteve na cervejaria.
- Pessoa que não aparece na catraca não entra, porque pode ser só o nome escrito diferente.
- O último dia do ponto fica de fora, porque o Power BI ainda está incompleto.

### Ajustar (falta marcação no ponto)
Fica agrupado por pessoa, com tudo o que ela precisa ajustar.
- **Falta a entrada:** tem saída no ponto. Mostra só a entrada da catraca.
- **Falta a saída:** tem entrada (ponto ou catraca). Mostra só a saída da catraca.
- **Faltam as duas:** só quando há registro de catraca (entrada ou saída).

### Interjornada (só ponto)
Descanso menor que **13h** entre a saída de uma jornada e a entrada da seguinte. As jornadas saem direto das marcações do ponto, sem prender ao horário do turno. Exemplo: 20/12 das 06:00 às 17:00 e 21/12 da 01:00 às 08:00 dá 8h de descanso, então é interjornada. Fica agrupado por pessoa, com as duas jornadas e o descanso.

### Horas excedentes (só ponto)
Jornada com **mais de 2h** além da duração do turno (A 9h, B 8h45, C 8h). Exemplo: deveria sair às 17:00 e saiu às 20:00. Aparece no **dia do ponto** em que a jornada começou. A catraca e os apontamentos do Power BI que o ponto não confirma não entram.

### Turnos
A 06:00–15:00 · B 14:45–23:30 · C 22:20–06:20

### Exibição
Cada pessoa aparece só com o **nome** e o **líder**, sem matrícula, turno ou cargo.

## Histórico

| Data | O que mudou |
|---|---|
| 18/12/2026 | Primeira versão |
| 21/12/2026 | Ponto de 13 a 20/12 lido direto no Power BI, sem download. Novas regras de Fraude, Ajustar, Interjornada e Horas excedentes. Nomes só com o líder. Publicado com senha |
