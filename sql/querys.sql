-- Obtener conteos por tipo de entidades o individuos por país.
SELECT 
	COALESCE(B.PAIS, 'TBD') AS PAIS,
	A.TIPO_SUJETO,
	COUNT(DISTINCT A.ID) AS TOTAL
FROM SUJETOS A
LEFT JOIN DIRECCIONES B
	ON A.ID = B.SUJETO_ID
GROUP BY B.PAIS, A.TIPO_SUJETO
ORDER BY TOTAL DESC;

-- Identificar las entidades o individuos con más alias

WITH conteo_alias AS (
    SELECT
        s.id,
        s.fuente,
        s.nombre_completo,
        REPLACE(UPPER(TRIM(a.tipo_alias)), '.', '') AS tipo_alias,
        COUNT(*) AS cantidad_alias
    FROM sujetos s
    INNER JOIN alias a
        ON s.id = a.sujeto_id
    WHERE REPLACE(UPPER(TRIM(a.tipo_alias)), '.', '')
        IN ('AKA', 'FKA', 'NKA')
    GROUP BY
        s.id,
        s.fuente,
        s.nombre_completo,
        REPLACE(UPPER(TRIM(a.tipo_alias)), '.', '')

),

ranking AS (

    SELECT
        *,
        RANK() OVER (
            PARTITION BY tipo_alias
            ORDER BY cantidad_alias DESC
        ) AS posicion
    FROM conteo_alias
)

SELECT
    fuente,
    nombre_completo,
    tipo_alias,
    cantidad_alias
FROM ranking
WHERE posicion = 1
ORDER BY tipo_alias, fuente, nombre_completo;

-- Identificar las entidades o individuos sin alias,
SELECT
    s.id,
    s.fuente,
    s.id_origen,
    s.tipo_sujeto,
    s.nombre_completo
FROM sujetos s
WHERE NOT EXISTS (

    SELECT 1
    FROM alias a
    WHERE a.sujeto_id = s.id

)
ORDER BY
    s.fuente,
    s.nombre_completo;

-- Top de países con más registros
SELECT 
	B.PAIS,
	COUNT(DISTINCT A.ID) AS TOTAL
FROM SUJETOS A
LEFT JOIN DIRECCIONES B
	ON A.ID = B.SUJETO_ID
WHERE B.PAIS IS NOT NULL AND TRIM(B.PAIS) <> ''
GROUP BY B.PAIS
ORDER BY total desc;


-- Nombres, apellidos o alias duplicados.
SELECT
    primer_nombre,
    COUNT(*) AS cantidad
FROM sujetos
WHERE primer_nombre IS NOT NULL
    AND TRIM(primer_nombre) <> ''
    AND tipo_sujeto = 'INDIVIDUO'
GROUP BY primer_nombre
HAVING COUNT(*) > 1
ORDER BY cantidad DESC;

SELECT
    apellido,
    COUNT(*) AS cantidad
FROM sujetos
WHERE apellido IS NOT NULL
    AND TRIM(apellido) <> ''
    AND tipo_sujeto = 'INDIVIDUO'
GROUP BY apellido
HAVING COUNT(*) > 1
ORDER BY cantidad DESC;

SELECT
    UPPER(TRIM(nombre_alias)) AS nombre_alias,
    COUNT(DISTINCT sujeto_id) AS cantidad
FROM alias
WHERE nombre_alias IS NOT NULL
    AND TRIM(nombre_alias) <> ''
GROUP BY UPPER(TRIM(nombre_alias))
HAVING COUNT(DISTINCT sujeto_id) > 1
ORDER BY cantidad DESC;