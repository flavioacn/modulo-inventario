-- =====================================================================
-- Dados de exemplo (seed) - Inventário Construção Civil
-- =====================================================================

INSERT INTO categoria (nome, descricao) VALUES
    ('Cimento e Agregados', 'Cimento, areia, brita, cal'),
    ('Aço e Estrutura',     'Vergalhões, telas, perfis'),
    ('Elétrica',            'Fios, cabos, conduítes, disjuntores'),
    ('Hidráulica',          'Tubos, conexões, registros'),
    ('EPI',                 'Equipamentos de proteção individual')
ON CONFLICT (nome) DO NOTHING;

INSERT INTO local_estoque (nome, tipo, obra_codigo, endereco, responsavel) VALUES
    ('Depósito Central',        'DEPOSITO', NULL,     'Rua das Indústrias, 100', 'Almoxarife'),
    ('Canteiro Obra Vila Nova', 'CANTEIRO', 'OBR-001','Av. Vila Nova, 500',      'Eng. Responsável'),
    ('Canteiro Obra Centro',    'CANTEIRO', 'OBR-002','Rua Central, 25',         'Eng. Responsável')
ON CONFLICT (nome) DO NOTHING;

INSERT INTO insumo (codigo, descricao, categoria_id, unidade_medida, preco_referencia, estoque_minimo) VALUES
    ('CIM-001', 'Cimento CP-II 50kg',          1, 'SC', 32.50, 50),
    ('ARE-001', 'Areia média lavada',          1, 'M3', 95.00, 10),
    ('BRI-001', 'Brita 1',                      1, 'M3', 110.00, 8),
    ('ACO-010', 'Vergalhão CA-50 10mm',         2, 'KG', 7.80, 200),
    ('FIO-250', 'Fio flexível 2,5mm rolo 100m', 3, 'RL', 145.00, 5),
    ('TUB-100', 'Tubo PVC 100mm 6m',            4, 'PC', 48.00, 20),
    ('EPI-CAP', 'Capacete de segurança',        5, 'UN', 18.00, 30)
ON CONFLICT (codigo) DO NOTHING;
