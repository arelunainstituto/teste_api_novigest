-- =====================================================
-- DUMP DE PACIENTES SELECIONADOS
-- =====================================================
-- psql -U pedro -d localdb --csv -f dump_pacientes_selecionados.sql > pacientes_selecionados.csv
-- =====================================================

WITH nomes_selecionados(nome_busca) AS (
    VALUES
    ('RICARDO MIGUEL ALVES PEREIRA'),
    ('VALMAGAL - Engenharia e Construção LDA'),
    ('NÁDIA ALEXANDRA GONÇALVES NEVES ROCHA'),
    ('LUCIA ADRIANA DO CARMO COSTA SANTOS'),
    ('MARIA OTÍLIA BELCHIOR DA SILVA'),
    ('CARINA MARIA DA COSTA NOIVO ANTUNES'),
    ('ANA CLÁUDIA CASEIRO VILAS BOAS FERREIRA'),
    ('MARCIA CRISTINA BATISTA SCHUH'),
    ('KESIA MARIA DA CRUZ SOARES'),
    ('MARIA HELENA AFONSO'),
    ('CLÁUDIA PATRÍCIA DA SILVA MOREIRA'),
    ('LOREDANA-DANIELA KUTIN'),
    ('MAIRA ALBUQUERQUE DOS SANTOS'),
    ('ROSILENE LIPARI'),
    ('PEDRO RICARDO MOREIRA DOS SANTOS'),
    ('MARCO PAULO BENFEITAS DE PINHO'),
    ('BERNO VENANZIO DANIELE'),
    ('ALEXANDRA PAULA RODRIGUES MONTEIRO'),
    ('MARIA FERNANDA MARTINS BERNARDO'),
    ('MÁRCIO DANIEL TEIXEIRA DA COSTA'),
    ('MARIA JOSÉ AMARAL CASEIRO FERREIRA'),
    ('MARIA DE FÁTIMA PEREIRA TOMÁS'),
    ('JOÃO PEREIRA FARIA DE CARIA'),
    ('PAULA CRISTINA PINTO MOREIRA'),
    ('GILBERTO DA CONCEIÇÃO PASSAGEM'),
    ('SÓNIA MARIA DE FREITAS'),
    ('CARLOS HUGO GOMES'),
    ('MIGUEL FERNANDO DOS SANTOS LOUREIRO DA SILVA'),
    ('MARIA OLINDA DE BARROS DUBUGNON'),
    ('SUSANA MARGARIDA RIBEIRO ALVES'),
    ('ADELAIDE MARIA LOPES MILHAZES'),
    ('JOSÉ ANTÓNIO FARINHO NETO'),
    ('ARMANDO DOS SANTOS VEIGA'),
    ('MARIA DA CONCEIÇÃO PEREIRA ANDRADE'),
    ('ISABEL DA GRAÇA DA SILVA PAULO'),
    ('SAIONARA DANTAS LOPES'),
    ('AMAIA PINTO GONÇALVES'),
    ('JOSÉ JOAQUIM PEREIRA DA COSTA'),
    ('RISADALVA  APARECIDA MUGGLER'),
    ('GUILHERME DE BRITO MARQUES CARRILHO'),
    ('MARCO JOSÉ LOBÃO PAULA AREIAS'),
    ('DOMINGOS MANUEL QUINZICO BEM'),
    ('ZÉLIA MARIA GOMES LOPES'),
    ('APARECIDA DE FATIMA MARTINS TEIXEIRA'),
    ('PEDRO MANUEL FERREIRA DA SILVA'),
    ('NELSON JUAN ABREU DE SOUSA'),
    ('JOAQUIM ALEXANDRE BRANCO'),
    ('HARALD EDOARDO KUTIN'),
    ('HÉLDER ALEXANDRE MACHADO DE ALMEIDA'),
    ('NICK LAENEN'),
    ('ANTÓNIO MANUEL OLIVEIRA MARQUES DA SILVA'),
    ('ALEXANDRA ISABEL DE ALMEIDA VICÊNCIO PEREIRA'),
    ('PEDRO SÉRGIO LEITE VITÓ'),
    ('DANIEL RICARDO FERREIRA DA SILVA SANTOS'),
    ('PEDRO MIGUEL RIBEIRO DA FONTE'),
    ('CÁTIA MOREIRA  CARDOSO'),
    ('PAULA CRISTINA DE PINHO ARAÚJO'),
    ('ANDRÉ GUSTAVO SOUSA AMORIM'),
    ('CARLA CRISTINA PEREIRA HIPÓLITO'),
    ('PATRÍCIA FRAGA MARTINS'),
    ('CARLA MARIA DIAS DE ALMEIDA'),
    ('MÁRIO WILSON RAFAEL DE PINA'),
    ('FELISBELA ODETE TEIXEIRA DE SOUSA'),
    ('PEDRO MIGUEL CAMARINHA GUERREIRO'),
    ('SÉRGIO BRUNO DE ALMEIDA VICÊNCIO'),
    ('MARIA IVANISIA DA SILVA'),
    ('ELÍSIO MANUEL DA SILVA BARBOSA'),
    ('PATRÍCIA SUSANA CARDOSO DA SILVA'),
    ('RUI MANUEL DE ABREU MARTINS'),
    ('LUÍS MANUEL DIAS'),
    ('CLAUDE BRAUN'),
    ('CARLOS MANUEL CARVALHO PINHO'),
    ('LILIANA MARGARIDA DUARTE QUINTELA'),
    ('ANTÓNIO MIGUEL BROCHADO DE CAMPOS'),
    ('Vanessa Karita Da Silva Saes'),
    ('FILOMENA MARIA DA COSTA NUNES AMARO'),
    ('HÉLDER VICENTE DA SILVA SANTOS'),
    ('ALEXANDRE ANTUNES PEREIRA VICENTE'),
    ('MARIA JOÃO DUARTE ALCAIDE CARNEIRO DE ALMEIDA RIAZ'),
    ('TÂNIA MONTEIRO DA SILVA CANDEIAS'),
    ('TIAGO FILIPE PEREIRA DA SILVA'),
    ('ANDRÉ FILIPE GUERRA DANTAS'),
    ('ANTÓNIO MIGUEL SOUSA CUNHA'),
    ('CESALTINA NEVES MOREIRA'),
    ('HENRIQUE MANUEL GOMES VALADARES'),
    ('DUCICLEIDE MOREIRA DA CUNHA DE ARAUJO'),
    ('RAQUEL CUNHA DOS SANTOS MOREIRA'),
    ('MARCO PAULO DE OLIVEIRA NEVES'),
    ('VÍTOR MANUEL BARATA DOS REIS GRILO'),
    ('MÓNICA SUSANA BORGES DA FONSECA CUNHA'),
    ('SUSANA MARIA DA SILVA PINTO'),
    ('FERNANDA DOS SANTOS OLIVEIRA LOURENÇO'),
    ('BRUNO MIGUEL LOPES DA SILVA'),
    ('JOSÉ CARLOS FILOMENO RODRIGUES DOS SANTOS GUERRA'),
    ('IMARA DA SILVA'),
    ('JORGE CÁSSIO CORREIA DANTAS'),
    ('SUSANA MARIA DA SILVA RIBEIRO CASTRO'),
    ('FERNANDA MARIA FERREIRA PINTO'),
    ('MARIA JOSÉ PINTO DE OLIVEIRA MACHADO'),
    ('DALILA CRISTINA DA COSTA AZEVEDO')
),
pacientes_ids AS (
    SELECT DISTINCT p.dbkey
    FROM pessoa p
    INNER JOIN nomes_selecionados ns ON UPPER(TRIM(p.nome)) = UPPER(TRIM(ns.nome_busca))
    WHERE p.class = 'db1.Utente'
),
consulta_stats AS (
    SELECT
        c.utente,
        COUNT(*) as total_consultas,
        COUNT(*) FILTER (WHERE c.status = 1) as consultas_concluidas,
        COUNT(*) FILTER (WHERE c.status = 0) as consultas_agendadas,
        COUNT(*) FILTER (WHERE c.status = 8) as consultas_confirmadas,
        COUNT(*) FILTER (WHERE c.status = 4) as consultas_faltou,
        COUNT(*) FILTER (WHERE c.status IN (6,7,9)) as consultas_canceladas,
        COUNT(*) FILTER (WHERE c.status = 5) as consultas_urgentes,
        COUNT(*) FILTER (WHERE c.status IN (11,12)) as consultas_faturadas,
        MIN(c.datainicio) as primeira_consulta,
        MAX(c.datainicio) as ultima_consulta,
        ROUND(AVG(c.duracao), 1) as duracao_media_min,
        COUNT(DISTINCT c.medico) as medicos_distintos,
        COUNT(DISTINCT c.espec) as especialidades_distintas,
        COUNT(DISTINCT c.site) as clinicas_distintas,
        SUM(COALESCE(c.cobrar, 0)) as total_cobrado,
        SUM(COALESCE(c.pago, 0)) as total_pago
    FROM consulta c
    WHERE c.utente IN (SELECT dbkey FROM pacientes_ids)
    GROUP BY c.utente
),
notas_stats AS (
    SELECT n.paciente, COUNT(*) as total_notas_clinicas
    FROM notasclinicas n
    WHERE n.paciente IN (SELECT dbkey FROM pacientes_ids)
    GROUP BY n.paciente
),
financeiro_stats AS (
    SELECT
        cc.utente as paciente_id,
        COUNT(DISTINCT m.dbkey) as total_orcamentos,
        COUNT(DISTINCT m.dbkey) FILTER (WHERE m.status_plano = 'APROVADO') as orcamentos_aprovados,
        COUNT(DISTINCT m.dbkey) FILTER (WHERE m.status_plano = 'PENDENTE') as orcamentos_pendentes,
        COUNT(DISTINCT m.dbkey) FILTER (WHERE m.status_plano = 'CONCLUIDO') as orcamentos_concluidos,
        COUNT(DISTINCT m.dbkey) FILTER (WHERE m.status_plano = 'EM_CURSO') as orcamentos_em_curso,
        COUNT(DISTINCT m.dbkey) FILTER (WHERE m.status_plano = 'RECUSADO') as orcamentos_recusados,
        ROUND(COALESCE(SUM(parc.valor) FILTER (WHERE m.status_plano IN ('CONCLUIDO','EM_CURSO','APROVADO')), 0)::numeric, 2) as valor_total_aprovado,
        ROUND(COALESCE(SUM(parc.valor) FILTER (WHERE m.status_plano = 'PENDENTE'), 0)::numeric, 2) as valor_total_pendente,
        ROUND(COALESCE(SUM(parc.valor), 0)::numeric, 2) as valor_total_geral
    FROM cc_mov m
    INNER JOIN contacorrente cc ON m.cc = cc.dbkey
    INNER JOIN cc_parc parc ON parc.pp = m.dbkey
    WHERE m.class = 'db1.C_PlanoPagamentos'
      AND cc.utente IN (SELECT dbkey FROM pacientes_ids)
      AND parc.valor > 0
    GROUP BY cc.utente
),
categorias_stats AS (
    SELECT
        cc.utente as paciente_id,
        COUNT(*) FILTER (WHERE parc.descr ILIKE ANY(ARRAY['%BOTOX%','%TOXINA%BOTUL%','%PREENCHEDOR%','%ÁCIDO%HIALUR%','%PREENCH%',
            '%SCULPTRA%','%RADIESSE%','%BIOESTIMULADOR%','%HARMONIZAÇÃO%','%FIOS%PDO%','%PAPADA%',
            '%SKIN%BOOSTER%','%PROFHILO%','%PEELING%','%LASER%CO2%','%MICROAGULHAMENTO%','%IPL%','%BICHECTOMIA%'])) as itens_estetica,
        COUNT(*) FILTER (WHERE parc.descr ILIKE ANY(ARRAY['%IMPLANTE%','%IMPLATN%'])) as itens_implante,
        COUNT(*) FILTER (WHERE parc.descr ILIKE ANY(ARRAY['%ORTODON%','%APARELHO%','%INVISALIGN%','%ALIGN%','%ALINHADOR%'])) as itens_ortodontia,
        COUNT(*) FILTER (WHERE parc.descr ILIKE ANY(ARRAY['%PRÓTESE%','%PROTESE%','%COROA%','%PONTE%','%FACETA%','%ONLAY%'])) as itens_protese,
        COUNT(*) FILTER (WHERE parc.descr ILIKE ANY(ARRAY['%CIRURGIA%','%EXTRAÇÃO%','%EXTRACAO%','%SISO%','%EXODONTIA%'])) as itens_cirurgia,
        COUNT(*) FILTER (WHERE parc.descr ILIKE ANY(ARRAY['%ENDODON%','%CANAL%','%DESVITALIZAÇÃO%'])) as itens_endodontia,
        COUNT(*) FILTER (WHERE parc.descr ILIKE ANY(ARRAY['%PERIODON%','%GENGIVA%','%DESTARTARIZAÇÃO%','%RASPAGEM%'])) as itens_periodontologia,
        COUNT(*) FILTER (WHERE parc.descr ILIKE ANY(ARRAY['%BRANQUEAMENTO%','%CLAREAMENTO%','%WHITENING%'])) as itens_branqueamento,
        ROUND(COALESCE(SUM(parc.valor) FILTER (WHERE parc.descr ILIKE ANY(ARRAY['%BOTOX%','%TOXINA%BOTUL%','%PREENCHEDOR%','%ÁCIDO%HIALUR%','%PREENCH%',
            '%SCULPTRA%','%RADIESSE%','%BIOESTIMULADOR%','%HARMONIZAÇÃO%','%FIOS%PDO%','%PAPADA%',
            '%SKIN%BOOSTER%','%PROFHILO%','%PEELING%','%LASER%CO2%','%MICROAGULHAMENTO%','%IPL%','%BICHECTOMIA%'])), 0)::numeric, 2) as valor_estetica,
        ROUND(COALESCE(SUM(parc.valor) FILTER (WHERE parc.descr ILIKE ANY(ARRAY['%IMPLANTE%','%IMPLATN%'])), 0)::numeric, 2) as valor_implante,
        ROUND(COALESCE(SUM(parc.valor) FILTER (WHERE parc.descr ILIKE ANY(ARRAY['%ORTODON%','%APARELHO%','%INVISALIGN%','%ALIGN%','%ALINHADOR%'])), 0)::numeric, 2) as valor_ortodontia
    FROM cc_mov m
    INNER JOIN contacorrente cc ON m.cc = cc.dbkey
    INNER JOIN cc_parc parc ON parc.pp = m.dbkey
    WHERE m.class = 'db1.C_PlanoPagamentos'
      AND m.status_plano IN ('CONCLUIDO','EM_CURSO','APROVADO')
      AND cc.utente IN (SELECT dbkey FROM pacientes_ids)
      AND parc.valor > 0
    GROUP BY cc.utente
)
SELECT
    p.dbkey as paciente_id,
    p.nome as nome,
    TO_CHAR(p.birth, 'YYYY-MM-DD') as data_nascimento,
    EXTRACT(YEAR FROM AGE(p.birth))::int as idade,
    CASE WHEN dp.male THEN 'M' WHEN dp.female THEN 'F' ELSE 'N/D' END as sexo,
    COALESCE(dp.nacionalidade, '') as nacionalidade,
    COALESCE(dp.cod1, '') as codigo_postal,
    COALESCE(dp.localidade, '') as localidade,
    COALESCE(dp.estadocivil, '') as estado_civil,
    COALESCE(dp.profissao, '') as profissao,
    COALESCE(dp.situacaoprofissional, '') as situacao_profissional,
    COALESCE(dp.escolaridade, '') as escolaridade,
    CASE WHEN p.inact THEN 'Inativo' ELSE 'Ativo' END as status_paciente,
    TO_CHAR(p.datacriacao, 'YYYY-MM-DD') as data_cadastro,
    EXTRACT(YEAR FROM AGE(p.datacriacao))::int as anos_como_cliente,
    CASE WHEN p.telemovel IS NOT NULL AND p.telemovel != '' THEN true ELSE false END as tem_telemovel,
    CASE WHEN COALESCE(p.gcemail, p.recup_email, dp.email, '') != '' THEN true ELSE false END as tem_email,
    COALESCE(cs.total_consultas, 0) as total_consultas,
    COALESCE(cs.consultas_concluidas, 0) as consultas_concluidas,
    COALESCE(cs.consultas_faltou, 0) as consultas_faltou,
    COALESCE(cs.consultas_canceladas, 0) as consultas_canceladas,
    COALESCE(cs.consultas_urgentes, 0) as consultas_urgentes,
    COALESCE(cs.consultas_faturadas, 0) as consultas_faturadas,
    CASE WHEN COALESCE(cs.total_consultas, 0) > 0
        THEN ROUND((cs.consultas_faltou::numeric / cs.total_consultas) * 100, 1)
        ELSE 0 END as taxa_faltas_pct,
    CASE WHEN COALESCE(cs.total_consultas, 0) > 0
        THEN ROUND((cs.consultas_canceladas::numeric / cs.total_consultas) * 100, 1)
        ELSE 0 END as taxa_cancelamento_pct,
    CASE WHEN COALESCE(cs.total_consultas, 0) > 0
        THEN ROUND((cs.consultas_concluidas::numeric / cs.total_consultas) * 100, 1)
        ELSE 0 END as taxa_conclusao_pct,
    COALESCE(cs.duracao_media_min, 0) as duracao_media_min,
    COALESCE(cs.medicos_distintos, 0) as medicos_distintos,
    COALESCE(cs.especialidades_distintas, 0) as especialidades_distintas,
    COALESCE(cs.clinicas_distintas, 0) as clinicas_distintas,
    TO_CHAR(cs.primeira_consulta, 'YYYY-MM-DD') as primeira_consulta,
    TO_CHAR(cs.ultima_consulta, 'YYYY-MM-DD') as ultima_consulta,
    CASE WHEN cs.ultima_consulta IS NOT NULL
        THEN (CURRENT_DATE - cs.ultima_consulta::date)
        ELSE NULL END as dias_desde_ultima_consulta,
    COALESCE(ns.total_notas_clinicas, 0) as total_notas_clinicas,
    COALESCE(fs.total_orcamentos, 0) as total_orcamentos,
    COALESCE(fs.orcamentos_aprovados, 0) as orcamentos_aprovados,
    COALESCE(fs.orcamentos_pendentes, 0) as orcamentos_pendentes,
    COALESCE(fs.orcamentos_concluidos, 0) as orcamentos_concluidos,
    COALESCE(fs.orcamentos_recusados, 0) as orcamentos_recusados,
    COALESCE(fs.valor_total_aprovado, 0) as valor_total_aprovado_eur,
    COALESCE(fs.valor_total_pendente, 0) as valor_total_pendente_eur,
    COALESCE(fs.valor_total_geral, 0) as valor_total_geral_eur,
    CASE WHEN COALESCE(fs.total_orcamentos, 0) > 0
        THEN ROUND((fs.orcamentos_aprovados::numeric / fs.total_orcamentos) * 100, 1)
        ELSE 0 END as taxa_aprovacao_orcamentos_pct,
    CASE WHEN COALESCE(cts.itens_estetica, 0) > 0 THEN 1 ELSE 0 END as fez_estetica,
    CASE WHEN COALESCE(cts.itens_implante, 0) > 0 THEN 1 ELSE 0 END as fez_implante,
    CASE WHEN COALESCE(cts.itens_ortodontia, 0) > 0 THEN 1 ELSE 0 END as fez_ortodontia,
    CASE WHEN COALESCE(cts.itens_protese, 0) > 0 THEN 1 ELSE 0 END as fez_protese,
    CASE WHEN COALESCE(cts.itens_cirurgia, 0) > 0 THEN 1 ELSE 0 END as fez_cirurgia,
    CASE WHEN COALESCE(cts.itens_endodontia, 0) > 0 THEN 1 ELSE 0 END as fez_endodontia,
    CASE WHEN COALESCE(cts.itens_periodontologia, 0) > 0 THEN 1 ELSE 0 END as fez_periodontologia,
    CASE WHEN COALESCE(cts.itens_branqueamento, 0) > 0 THEN 1 ELSE 0 END as fez_branqueamento,
    COALESCE(cts.valor_estetica, 0) as valor_estetica_eur,
    COALESCE(cts.valor_implante, 0) as valor_implante_eur,
    COALESCE(cts.valor_ortodontia, 0) as valor_ortodontia_eur,
    ROUND(COALESCE(cs.total_cobrado, 0)::numeric, 2) as total_cobrado_consultas_eur,
    ROUND(COALESCE(cs.total_pago, 0)::numeric, 2) as total_pago_consultas_eur
FROM pessoa p
INNER JOIN pacientes_ids pi ON p.dbkey = pi.dbkey
LEFT JOIN dadospessoais dp ON p.dbkey = dp.pessoa
LEFT JOIN consulta_stats cs ON p.dbkey = cs.utente
LEFT JOIN notas_stats ns ON p.dbkey = ns.paciente
LEFT JOIN financeiro_stats fs ON p.dbkey = fs.paciente_id
LEFT JOIN categorias_stats cts ON p.dbkey = cts.paciente_id
ORDER BY p.nome;
