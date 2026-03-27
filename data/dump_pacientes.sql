-- =====================================================
-- DUMP COMPLETO DE DADOS DE PACIENTES PARA CLUSTERING
-- =====================================================
-- Execução:
--   psql -U pedro -d localdb --csv -f dump_pacientes.sql > pacientes_dump.csv
-- =====================================================

WITH consulta_stats AS (
    SELECT
        c.utente,
        COUNT(*) as total_consultas,
        COUNT(*) FILTER (WHERE c.status = 1) as consultas_concluidas,
        COUNT(*) FILTER (WHERE c.status = 0) as consultas_agendadas,
        COUNT(*) FILTER (WHERE c.status = 8) as consultas_confirmadas,
        COUNT(*) FILTER (WHERE c.status = 4) as consultas_faltou,
        COUNT(*) FILTER (WHERE c.status IN (6,7,9)) as consultas_canceladas,
        COUNT(*) FILTER (WHERE c.status = 5) as consultas_urgentes,
        COUNT(*) FILTER (WHERE c.status = 10) as consultas_atrasadas,
        COUNT(*) FILTER (WHERE c.status IN (11,12)) as consultas_faturadas,
        MIN(c.datainicio) as primeira_consulta,
        MAX(c.datainicio) as ultima_consulta,
        ROUND(AVG(c.duracao), 1) as duracao_media_min,
        COUNT(DISTINCT c.medico) as medicos_distintos,
        COUNT(DISTINCT c.espec) as especialidades_distintas,
        COUNT(DISTINCT c.site) as clinicas_distintas,
        SUM(COALESCE(c.cobrar, 0)) as total_cobrado,
        SUM(COALESCE(c.pago, 0)) as total_pago,
        COUNT(*) FILTER (WHERE c.primeira = true) as primeiras_consultas
    FROM consulta c
    GROUP BY c.utente
),
notas_stats AS (
    SELECT
        n.paciente,
        COUNT(*) as total_notas_clinicas
    FROM notasclinicas n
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
      AND cc.utente IS NOT NULL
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
      AND cc.utente IS NOT NULL
      AND parc.valor > 0
    GROUP BY cc.utente
)
SELECT
    -- IDENTIFICAÇÃO
    p.dbkey as paciente_id,
    p.nome as nome,
    -- DEMOGRÁFICO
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
    -- STATUS
    CASE WHEN p.inact THEN 'Inativo' ELSE 'Ativo' END as status_paciente,
    TO_CHAR(p.datacriacao, 'YYYY-MM-DD') as data_cadastro,
    EXTRACT(YEAR FROM AGE(p.datacriacao))::int as anos_como_cliente,
    -- CONTACTO (booleans)
    CASE WHEN p.telemovel IS NOT NULL AND p.telemovel != '' THEN true ELSE false END as tem_telemovel,
    CASE WHEN COALESCE(p.gcemail, p.recup_email, dp.email, '') != '' THEN true ELSE false END as tem_email,
    -- CONSULTAS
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
    -- NOTAS CLÍNICAS
    COALESCE(ns.total_notas_clinicas, 0) as total_notas_clinicas,
    -- FINANCEIRO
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
    -- CATEGORIAS DE TRATAMENTO (flags 0/1)
    CASE WHEN COALESCE(cts.itens_estetica, 0) > 0 THEN 1 ELSE 0 END as fez_estetica,
    CASE WHEN COALESCE(cts.itens_implante, 0) > 0 THEN 1 ELSE 0 END as fez_implante,
    CASE WHEN COALESCE(cts.itens_ortodontia, 0) > 0 THEN 1 ELSE 0 END as fez_ortodontia,
    CASE WHEN COALESCE(cts.itens_protese, 0) > 0 THEN 1 ELSE 0 END as fez_protese,
    CASE WHEN COALESCE(cts.itens_cirurgia, 0) > 0 THEN 1 ELSE 0 END as fez_cirurgia,
    CASE WHEN COALESCE(cts.itens_endodontia, 0) > 0 THEN 1 ELSE 0 END as fez_endodontia,
    CASE WHEN COALESCE(cts.itens_periodontologia, 0) > 0 THEN 1 ELSE 0 END as fez_periodontologia,
    CASE WHEN COALESCE(cts.itens_branqueamento, 0) > 0 THEN 1 ELSE 0 END as fez_branqueamento,
    -- VALORES POR CATEGORIA
    COALESCE(cts.valor_estetica, 0) as valor_estetica_eur,
    COALESCE(cts.valor_implante, 0) as valor_implante_eur,
    COALESCE(cts.valor_ortodontia, 0) as valor_ortodontia_eur,
    -- COBRANÇAS DAS CONSULTAS
    ROUND(COALESCE(cs.total_cobrado, 0)::numeric, 2) as total_cobrado_consultas_eur,
    ROUND(COALESCE(cs.total_pago, 0)::numeric, 2) as total_pago_consultas_eur
FROM pessoa p
LEFT JOIN dadospessoais dp ON p.dbkey = dp.pessoa
LEFT JOIN consulta_stats cs ON p.dbkey = cs.utente
LEFT JOIN notas_stats ns ON p.dbkey = ns.paciente
LEFT JOIN financeiro_stats fs ON p.dbkey = fs.paciente_id
LEFT JOIN categorias_stats cts ON p.dbkey = cts.paciente_id
WHERE p.class = 'db1.Utente'
ORDER BY p.nome;
