import pandas as pd

# ==========================================================
# === 1. LEITURA DA BASE DE DADOS ==========================
# ==========================================================
arquivo_base = "base_artrite.csv"  # nome do arquivo CSV (use o seu)
base = pd.read_csv(arquivo_base, sep=';')

# ==========================================================
# === 2. DEFINIÇÃO DE ATRIBUTOS E PESOS ====================
# ==========================================================
atributos = list(base.columns[1:-1])  # ignora 'Caso' e 'Diagnostico'

# Pesos padrão (pode alterar conforme a importância)
pesos = {atributo: 1.0 for atributo in atributos}

print("\n===== PESOS INICIAIS DOS ATRIBUTOS =====")
for a, w in pesos.items():
    print(f"{a}: {w}")

# Perguntar se o usuário quer ajustar os pesos
op = input("\nDeseja alterar os pesos? (s/n): ").strip().lower()
if op == 's':
    for atributo in atributos:
        try:
            novo_peso = float(input(f"Peso para {atributo}: "))
            pesos[atributo] = novo_peso
        except ValueError:
            print("Valor inválido, mantendo peso padrão.")

# ==========================================================
# === 3. INSERÇÃO DO NOVO CASO =============================
# ==========================================================
print("\n===== INSIRA OS VALORES DO NOVO CASO =====")
novo_caso = {}
for atributo in atributos:
    valor = input(f"{atributo}: ").strip().lower()
    novo_caso[atributo] = valor

# ==========================================================
# === 4. FUNÇÕES DE SIMILARIDADE ===========================
# ==========================================================

# Conversões opcionais para atributos categóricos ordenáveis
mapa_categorias = {
    "ausente": 0, "leve": 0.25, "moderado": 0.5, "importante": 0.75, "muito_importante": 1,
    "normal": 1, "limitado": 0,
    "nao": 0, "sim": 1
}

def converter_valor(v):
    """Converte valores de texto em números se possível."""
    v = str(v).strip().lower()
    if v in mapa_categorias:
        return mapa_categorias[v]
    try:
        return float(v)
    except ValueError:
        return v  # se for categórico não mapeado

def similaridade_local(a, b):
    """Calcula similaridade local entre dois atributos."""
    a_conv, b_conv = converter_valor(a), converter_valor(b)
    if isinstance(a_conv, (int, float)) and isinstance(b_conv, (int, float)):
        return 1 - abs(a_conv - b_conv)
    else:
        return 1 if str(a_conv) == str(b_conv) else 0

def similaridade_global(caso):
    """Calcula a similaridade global ponderada com o novo caso."""
    soma_sim = 0
    soma_pesos = 0
    for atributo, peso in pesos.items():
        s = similaridade_local(novo_caso[atributo], caso[atributo])
        soma_sim += s * peso
        soma_pesos += peso
    return soma_sim / soma_pesos if soma_pesos != 0 else 0

# ==========================================================
# === 5. CÁLCULO DAS SIMILARIDADES =========================
# ==========================================================
base['Similaridade'] = base.apply(similaridade_global, axis=1)

# Ordenar do mais similar ao menos similar
resultado = base.sort_values(by='Similaridade', ascending=False).reset_index(drop=True)

# ==========================================================
# === 6. EXIBIR RESULTADOS ================================
# ==========================================================
print("\n===== RESULTADO DO DIAGNÓSTICO =====")
print(resultado[['Caso', 'Diagnostico', 'Similaridade']].head(10))

# Diagnóstico mais provável
mais_similar = resultado.iloc[0]
print("\n>>> Caso mais similar encontrado:")
print(mais_similar)

print(f"\n>>> Diagnóstico sugerido: {mais_similar['Diagnostico']} "
      f"(Similaridade = {mais_similar['Similaridade']*100:.2f}%)")

# ==========================================================
# === 7. SALVAR RESULTADOS EM ARQUIVO ======================
# ==========================================================
resultado.to_csv("resultado_similaridade.csv", sep=';', index=False)
print("\nTabela completa salva em 'resultado_similaridade.csv'.")
