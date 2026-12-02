const banco = db.getSiblingDB('gamecatalog');
const validador = {
    $jsonSchema: {
        bsonType: 'object',
        required: ['jogo_id', 'usuario', 'nota', 'comentario', 'data'],
        properties: {
            jogo_id: { bsonType: 'int', minimum: 1 },
            usuario: { bsonType: 'string', pattern: '^[A-Za-z0-9_]{3,20}$' },
            nota: { bsonType: 'int', minimum: 1, maximum: 5 },
            comentario: { bsonType: 'string', minLength: 1, maxLength: 500 },
            data: { bsonType: 'date' }
        }
    }
};

if (banco.getCollectionNames().includes('avaliacoes')) {
    const resultado = banco.runCommand({
        collMod: 'avaliacoes',
        validator: validador,
        validationLevel: 'strict',
        validationAction: 'error'
    });
    if (resultado.ok !== 1) throw new Error(JSON.stringify(resultado));
} else {
    banco.createCollection('avaliacoes', {
        validator: validador,
        validationLevel: 'strict',
        validationAction: 'error'
    });
}

banco.avaliacoes.createIndex({ jogo_id: 1 }, { name: 'idx_jogo_id' });
print('Colecao avaliacoes, validacao e indice configurados.');
