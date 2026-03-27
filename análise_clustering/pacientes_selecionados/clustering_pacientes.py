"""
===========================================================================
CLUSTERING DE PACIENTES — Instituto Areluna
===========================================================================
Script para análise de agrupamento (clustering) dos pacientes selecionados.
Pode ser executado como script ou colado em células de um Jupyter Notebook.

Dados: pacientes_selecionados.csv (101 pacientes, 56 colunas)
Algoritmos: K-Means, Hierárquico, DBSCAN
===========================================================================
"""

# %% [markdown]
# # 🏥 Clustering de Pacientes — Instituto Areluna
# > Análise de agrupamento de 101 pacientes selecionados com dados
# > demográficos, consultas, financeiros e categorias de tratamento.

# %% =====================================================================
# SECÇÃO 1: CARREGAMENTO E EXPLORAÇÃO (EDA)
# =========================================================================

import numpy as np
import pandas as pd
import matplotlib
import os
# Usar backend não-interativo quando executado como script (não Jupyter)
# No Jupyter, comentar a linha abaixo para ver gráficos inline
if not os.environ.get('JPY_PARENT_PID'):  # não é Jupyter
    matplotlib.use('Agg')
import matplotlib.pyplot as plt
matplotlib.rcParams['figure.dpi'] = 100
matplotlib.rcParams['font.size'] = 11
import warnings
warnings.filterwarnings('ignore')

# Carregamento do CSV
df = pd.read_csv('pacientes_selecionados.csv')

print(f"📊 Dataset: {df.shape[0]} pacientes × {df.shape[1]} colunas")
print(f"\n{'='*60}")
print("COLUNAS DISPONÍVEIS:")
print('='*60)
for i, col in enumerate(df.columns):
    print(f"  {i+1:2d}. {col}")

# %% Resumo estatístico
print("\n" + "="*60)
print("RESUMO ESTATÍSTICO (colunas numéricas)")
print("="*60)
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
print(df[numeric_cols].describe().round(2).to_string())

# %% Distribuição de sexo, status, faixa etária
print("\n" + "="*60)
print("DISTRIBUIÇÕES")
print("="*60)
if 'sexo' in df.columns:
    print("\n🔵 Sexo:")
    print(df['sexo'].value_counts().to_string())
if 'status_paciente' in df.columns:
    print("\n🟢 Status:")
    print(df['status_paciente'].value_counts().to_string())
if 'idade' in df.columns:
    bins = [0, 25, 35, 45, 55, 65, 100]
    labels = ['<25', '25-34', '35-44', '45-54', '55-64', '65+']
    df['faixa_etaria'] = pd.cut(df['idade'], bins=bins, labels=labels, right=False)
    print("\n🎂 Faixa Etária:")
    print(df['faixa_etaria'].value_counts().sort_index().to_string())

# %% Visualização EDA
fig, axes = plt.subplots(2, 3, figsize=(18, 10))
fig.suptitle('Exploração dos Dados de Pacientes', fontsize=16, fontweight='bold')

# 1. Distribuição de idade
if 'idade' in df.columns:
    axes[0,0].hist(df['idade'].dropna(), bins=15, color='#2196F3', edgecolor='white', alpha=0.8)
    axes[0,0].set_title('Distribuição de Idade')
    axes[0,0].set_xlabel('Idade')
    axes[0,0].set_ylabel('Pacientes')

# 2. Total de consultas
if 'total_consultas' in df.columns:
    axes[0,1].hist(df['total_consultas'], bins=15, color='#4CAF50', edgecolor='white', alpha=0.8)
    axes[0,1].set_title('Total de Consultas por Paciente')
    axes[0,1].set_xlabel('Nº Consultas')

# 3. Valor total geral
if 'valor_total_geral_eur' in df.columns:
    axes[0,2].hist(df['valor_total_geral_eur'], bins=15, color='#FF9800', edgecolor='white', alpha=0.8)
    axes[0,2].set_title('Valor Total (€) por Paciente')
    axes[0,2].set_xlabel('Valor (€)')

# 4. Taxa de faltas
if 'taxa_faltas_pct' in df.columns:
    axes[1,0].hist(df['taxa_faltas_pct'], bins=15, color='#F44336', edgecolor='white', alpha=0.8)
    axes[1,0].set_title('Taxa de Faltas (%)')
    axes[1,0].set_xlabel('%')

# 5. Categorias de tratamento
trat_cols = ['fez_estetica', 'fez_implante', 'fez_ortodontia', 'fez_protese',
             'fez_cirurgia', 'fez_endodontia', 'fez_periodontologia', 'fez_branqueamento']
trat_labels = ['Estética', 'Implante', 'Ortodontia', 'Prótese',
               'Cirurgia', 'Endodontia', 'Perio', 'Branqueamento']
existing_trat = [c for c in trat_cols if c in df.columns]
if existing_trat:
    trat_sums = df[existing_trat].sum()
    trat_sums.index = [trat_labels[trat_cols.index(c)] for c in existing_trat]
    axes[1,1].barh(trat_sums.index, trat_sums.values, color='#9C27B0', alpha=0.8)
    axes[1,1].set_title('Pacientes por Categoria de Tratamento')
    axes[1,1].set_xlabel('Nº Pacientes')

# 6. Dias desde última consulta
if 'dias_desde_ultima_consulta' in df.columns:
    axes[1,2].hist(df['dias_desde_ultima_consulta'].dropna(), bins=15, color='#607D8B', edgecolor='white', alpha=0.8)
    axes[1,2].set_title('Dias Desde Última Consulta')
    axes[1,2].set_xlabel('Dias')

plt.tight_layout()
plt.savefig('eda_pacientes.png', dpi=150, bbox_inches='tight')
plt.show()
print("💾 Gráfico EDA salvo em: eda_pacientes.png")


# %% =====================================================================
# SECÇÃO 2: PRÉ-PROCESSAMENTO E NORMALIZAÇÃO
# =========================================================================

from sklearn.preprocessing import StandardScaler

# Features numéricas para clustering (excluindo ID, nome, datas, booleans de contacto)
features_clustering = [
    # Demográfico
    'idade',
    'anos_como_cliente',
    # Consultas
    'total_consultas',
    'consultas_concluidas',
    'consultas_faltou',
    'consultas_canceladas',
    'taxa_faltas_pct',
    'taxa_cancelamento_pct',
    'taxa_conclusao_pct',
    'duracao_media_min',
    'medicos_distintos',
    'especialidades_distintas',
    'dias_desde_ultima_consulta',
    # Financeiro
    'total_orcamentos',
    'orcamentos_aprovados',
    'valor_total_aprovado_eur',
    'valor_total_geral_eur',
    'taxa_aprovacao_orcamentos_pct',
    # Categorias de tratamento (0/1)
    'fez_estetica',
    'fez_implante',
    'fez_ortodontia',
    'fez_protese',
    'fez_cirurgia',
    'fez_endodontia',
    'fez_periodontologia',
    'fez_branqueamento',
    # Valores por categoria
    'valor_estetica_eur',
    'valor_implante_eur',
    'valor_ortodontia_eur',
]

# Filtrar apenas colunas que existem no dataset
features_existentes = [f for f in features_clustering if f in df.columns]
print(f"\n✅ Features selecionadas: {len(features_existentes)} de {len(features_clustering)}")

# Criar matriz de features
X_raw = df[features_existentes].copy()

# Tratar valores ausentes (NaN → mediana da coluna)
for col in X_raw.columns:
    if X_raw[col].isna().sum() > 0:
        mediana = X_raw[col].median()
        X_raw[col].fillna(mediana, inplace=True)
        print(f"  ⚠️ {col}: {X_raw[col].isna().sum()} NaN → preenchidos com mediana ({mediana:.1f})")

# Normalização com StandardScaler (z-score)
scaler = StandardScaler()
X = scaler.fit_transform(X_raw)

print(f"\n📐 Matriz de features normalizada: {X.shape}")
print(f"   Média: {X.mean():.4f} | Desvio padrão: {X.std():.4f}")

# Guardar os nomes dos pacientes para referência
nomes_pacientes = df['nome'].values if 'nome' in df.columns else np.arange(len(df))


# %% =====================================================================
# SECÇÃO 3: K-MEANS — Determinação do K Ótimo
# =========================================================================

from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, silhouette_samples
from sklearn.decomposition import PCA

# Teste de K de 2 a 10
K_range = range(2, 11)
inertias = []
silhouettes = []

for k in K_range:
    kmeans_temp = KMeans(n_clusters=k, n_init=10, random_state=42)
    kmeans_temp.fit(X)
    inertias.append(kmeans_temp.inertia_)
    sil = silhouette_score(X, kmeans_temp.labels_)
    silhouettes.append(sil)
    print(f"  K={k}: Inércia={kmeans_temp.inertia_:.1f} | Silhueta={sil:.3f}")

# %% Gráficos Elbow + Silhouette
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle('Determinação do Número Ótimo de Clusters (K)', fontsize=14, fontweight='bold')

# Elbow Method
ax1.plot(K_range, inertias, 'bo-', linewidth=2, markersize=8)
ax1.set_xlabel('Número de Clusters (K)')
ax1.set_ylabel('Inércia (SSE)')
ax1.set_title('Método Elbow')
ax1.grid(True, alpha=0.3)

# Silhouette Score
ax2.plot(K_range, silhouettes, 'rs-', linewidth=2, markersize=8)
ax2.set_xlabel('Número de Clusters (K)')
ax2.set_ylabel('Silhouette Score')
ax2.set_title('Silhouette Score')
ax2.grid(True, alpha=0.3)

# Marcar o melhor K pelo silhouette
best_k = list(K_range)[np.argmax(silhouettes)]
ax2.axvline(x=best_k, color='green', linestyle='--', alpha=0.7, label=f'Melhor K={best_k}')
ax2.legend()

plt.tight_layout()
plt.savefig('elbow_silhouette.png', dpi=150, bbox_inches='tight')
plt.show()
print(f"\n🎯 Melhor K pelo Silhouette Score: K={best_k} (score={max(silhouettes):.3f})")
print("💾 Gráfico salvo em: elbow_silhouette.png")

# %% Aplicar K-Means com o melhor K
kmeans = KMeans(n_clusters=best_k, n_init=10, random_state=42)
df['cluster_kmeans'] = kmeans.fit_predict(X)

print(f"\n📊 Distribuição dos Clusters (K-Means, K={best_k}):")
print(df['cluster_kmeans'].value_counts().sort_index().to_string())

# %% Visualização 2D via PCA
pca = PCA(n_components=2)
X_pca = pca.fit_transform(X)

plt.figure(figsize=(10, 8))
scatter = plt.scatter(X_pca[:, 0], X_pca[:, 1], c=df['cluster_kmeans'],
                      cmap='Set1', s=80, alpha=0.7, edgecolors='white', linewidth=0.5)
plt.colorbar(scatter, label='Cluster')
plt.xlabel(f'PC1 ({pca.explained_variance_ratio_[0]*100:.1f}% variância)')
plt.ylabel(f'PC2 ({pca.explained_variance_ratio_[1]*100:.1f}% variância)')
plt.title(f'K-Means (K={best_k}) — Projeção PCA 2D', fontsize=14, fontweight='bold')

# Anotar centróides
centers_pca = pca.transform(kmeans.cluster_centers_)
for i, center in enumerate(centers_pca):
    plt.annotate(f'C{i}', center, fontsize=14, fontweight='bold',
                ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

plt.grid(True, alpha=0.2)
plt.tight_layout()
plt.savefig('kmeans_pca.png', dpi=150, bbox_inches='tight')
plt.show()
print("💾 Gráfico K-Means PCA salvo em: kmeans_pca.png")


# %% =====================================================================
# SECÇÃO 4: CLUSTERING HIERÁRQUICO (DENDROGRAMA)
# =========================================================================

from scipy.cluster.hierarchy import linkage, dendrogram, fcluster

# Calcular matriz de linkage (método Ward — minimiza variância intra-cluster)
linkage_matrix = linkage(X, method='ward', metric='euclidean')

# Dendrograma
plt.figure(figsize=(20, 8))
dendrogram(
    linkage_matrix,
    labels=nomes_pacientes,
    leaf_rotation=90,
    leaf_font_size=6,
    color_threshold=linkage_matrix[-best_k+1, 2]  # cortar no mesmo K
)
plt.title('Dendrograma — Clustering Hierárquico (Ward)', fontsize=14, fontweight='bold')
plt.xlabel('Pacientes')
plt.ylabel('Distância')
plt.axhline(y=linkage_matrix[-best_k+1, 2], color='r', linestyle='--', alpha=0.5,
            label=f'Corte para {best_k} clusters')
plt.legend()
plt.tight_layout()
plt.savefig('dendrograma.png', dpi=150, bbox_inches='tight')
plt.show()
print("💾 Dendrograma salvo em: dendrograma.png")

# Atribuir clusters do hierárquico
df['cluster_hierarquico'] = fcluster(linkage_matrix, t=best_k, criterion='maxclust') - 1

print(f"\n📊 Distribuição (Hierárquico, K={best_k}):")
print(df['cluster_hierarquico'].value_counts().sort_index().to_string())


# %% =====================================================================
# SECÇÃO 5: DBSCAN — Detecção de Outliers
# =========================================================================

from sklearn.cluster import DBSCAN
from sklearn.neighbors import NearestNeighbors

# Determinar eps automaticamente via k-NN distance plot
k_nn = 5
nn = NearestNeighbors(n_neighbors=k_nn)
nn.fit(X)
distances, _ = nn.kneighbors(X)
distances = np.sort(distances[:, k_nn-1])

plt.figure(figsize=(10, 5))
plt.plot(distances, 'b-', linewidth=1.5)
plt.xlabel('Pacientes (ordenados)')
plt.ylabel(f'Distância ao {k_nn}º vizinho mais próximo')
plt.title('k-NN Distance Plot (para determinar eps do DBSCAN)', fontsize=13, fontweight='bold')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('knn_distance.png', dpi=150, bbox_inches='tight')
plt.show()
print("💾 k-NN distance plot salvo em: knn_distance.png")

# Aplicar DBSCAN com eps baseado no "cotovelo" do gráfico
# Heurística: usar o percentil 90 da distância como eps
eps_auto = np.percentile(distances, 75)
print(f"\n🎯 eps automático (percentil 75): {eps_auto:.2f}")

dbscan = DBSCAN(eps=eps_auto, min_samples=3)
df['cluster_dbscan'] = dbscan.fit_predict(X)

n_clusters_db = len(set(df['cluster_dbscan'])) - (1 if -1 in df['cluster_dbscan'].values else 0)
n_outliers = (df['cluster_dbscan'] == -1).sum()

print(f"\n📊 DBSCAN: {n_clusters_db} clusters encontrados + {n_outliers} outliers")
print(df['cluster_dbscan'].value_counts().sort_index().to_string())

if n_outliers > 0:
    print(f"\n⚠️ Pacientes identificados como OUTLIERS:")
    outliers = df[df['cluster_dbscan'] == -1]
    for _, row in outliers.iterrows():
        nome = row.get('nome', 'N/D')
        valor = row.get('valor_total_geral_eur', 0)
        consultas = row.get('total_consultas', 0)
        print(f"  • {nome} | {consultas} consultas | €{valor:,.2f}")


# %% =====================================================================
# SECÇÃO 6: VALIDAÇÃO — Comparação entre Algoritmos
# =========================================================================

from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score

print("\n" + "="*60)
print("COMPARAÇÃO DE ALGORITMOS")
print("="*60)

resultados = {}

# K-Means
labels_km = df['cluster_kmeans'].values
resultados['K-Means'] = {
    'Silhouette': silhouette_score(X, labels_km),
    'Calinski-Harabasz': calinski_harabasz_score(X, labels_km),
    'Davies-Bouldin': davies_bouldin_score(X, labels_km),
    'Nº Clusters': best_k
}

# Hierárquico
labels_hc = df['cluster_hierarquico'].values
resultados['Hierárquico'] = {
    'Silhouette': silhouette_score(X, labels_hc),
    'Calinski-Harabasz': calinski_harabasz_score(X, labels_hc),
    'Davies-Bouldin': davies_bouldin_score(X, labels_hc),
    'Nº Clusters': best_k
}

# DBSCAN (só se houver mais de 1 cluster e sem outliers isolados)
labels_db = df['cluster_dbscan'].values
mask_db = labels_db != -1
if len(set(labels_db[mask_db])) > 1:
    resultados['DBSCAN'] = {
        'Silhouette': silhouette_score(X[mask_db], labels_db[mask_db]),
        'Calinski-Harabasz': calinski_harabasz_score(X[mask_db], labels_db[mask_db]),
        'Davies-Bouldin': davies_bouldin_score(X[mask_db], labels_db[mask_db]),
        'Nº Clusters': n_clusters_db
    }

df_resultados = pd.DataFrame(resultados).T
print(df_resultados.round(3).to_string())
print("\n📌 Silhouette: maior = melhor | Davies-Bouldin: menor = melhor | Calinski-Harabasz: maior = melhor")


# %% =====================================================================
# SECÇÃO 7: PERFIS DOS CLUSTERS — Insights de Negócio
# =========================================================================

print("\n" + "="*60)
print("PERFIS DOS CLUSTERS (K-Means)")
print("="*60)

# Colunas para o perfil
perfil_cols = [
    'idade', 'total_consultas', 'consultas_concluidas',
    'consultas_faltou', 'taxa_faltas_pct', 'taxa_conclusao_pct',
    'dias_desde_ultima_consulta', 'duracao_media_min',
    'medicos_distintos', 'especialidades_distintas',
    'total_orcamentos', 'orcamentos_aprovados',
    'valor_total_aprovado_eur', 'valor_total_geral_eur',
    'taxa_aprovacao_orcamentos_pct',
    'fez_estetica', 'fez_implante', 'fez_ortodontia', 'fez_protese',
    'fez_cirurgia', 'fez_endodontia', 'fez_periodontologia', 'fez_branqueamento',
    'valor_estetica_eur', 'valor_implante_eur', 'valor_ortodontia_eur'
]
perfil_existentes = [c for c in perfil_cols if c in df.columns]

# Perfil numérico por cluster
perfil = df.groupby('cluster_kmeans')[perfil_existentes].mean().round(2)
print(perfil.T.to_string())

# %% Visualização dos perfis (radar chart)
fig, axes = plt.subplots(1, best_k, figsize=(6*best_k, 6), subplot_kw=dict(projection='polar'))
if best_k == 1:
    axes = [axes]

# Features para o radar (normalizadas 0-1 para comparação)
radar_features = [
    'total_consultas', 'valor_total_geral_eur', 'taxa_faltas_pct',
    'taxa_conclusao_pct', 'dias_desde_ultima_consulta',
    'fez_estetica', 'fez_implante', 'fez_ortodontia'
]
radar_labels = [
    'Consultas', 'Valor (€)', 'Faltas (%)',
    'Conclusão (%)', 'Recência (dias)',
    'Estética', 'Implante', 'Ortodontia'
]
radar_existentes = [r for r in radar_features if r in df.columns]
radar_labels_f = [radar_labels[radar_features.index(r)] for r in radar_existentes]

if len(radar_existentes) >= 3:
    # Normalizar para 0-1
    radar_data = df.groupby('cluster_kmeans')[radar_existentes].mean()
    radar_min = radar_data.min()
    radar_max = radar_data.max()
    radar_range = radar_max - radar_min
    radar_range[radar_range == 0] = 1  # evitar divisão por zero
    radar_norm = (radar_data - radar_min) / radar_range

    angles = np.linspace(0, 2*np.pi, len(radar_existentes), endpoint=False).tolist()
    angles += angles[:1]  # fechar o polígono

    colors = ['#2196F3', '#4CAF50', '#FF9800', '#F44336', '#9C27B0',
              '#00BCD4', '#795548', '#607D8B', '#E91E63', '#3F51B5']

    for idx, ax in enumerate(axes):
        if idx >= best_k:
            break
        values = radar_norm.iloc[idx].tolist()
        values += values[:1]

        ax.plot(angles, values, 'o-', linewidth=2, color=colors[idx % len(colors)])
        ax.fill(angles, values, alpha=0.2, color=colors[idx % len(colors)])
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(radar_labels_f, fontsize=8)
        n_members = (df['cluster_kmeans'] == idx).sum()
        ax.set_title(f'Cluster {idx}\n({n_members} pacientes)', fontsize=12, fontweight='bold', pad=20)

    plt.tight_layout()
    plt.savefig('radar_clusters.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("💾 Radar dos clusters salvo em: radar_clusters.png")

# %% Lista de pacientes por cluster
print("\n" + "="*60)
print("PACIENTES POR CLUSTER")
print("="*60)

for cluster_id in sorted(df['cluster_kmeans'].unique()):
    membros = df[df['cluster_kmeans'] == cluster_id]
    print(f"\n🔹 Cluster {cluster_id} ({len(membros)} pacientes):")
    for _, row in membros.iterrows():
        nome = row.get('nome', 'N/D')
        valor = row.get('valor_total_geral_eur', 0)
        consultas = row.get('total_consultas', 0)
        faltas = row.get('taxa_faltas_pct', 0)
        print(f"  • {nome} | {int(consultas)} consultas | €{valor:,.2f} | {faltas:.0f}% faltas")

# %% Exportar resultados
output_file = 'pacientes_com_clusters.csv'
df.to_csv(output_file, index=False)
print(f"\n💾 Ficheiro com clusters exportado: {output_file}")

# %% Resumo final
print("\n" + "="*60)
print("RESUMO FINAL")
print("="*60)

for cluster_id in sorted(df['cluster_kmeans'].unique()):
    membros = df[df['cluster_kmeans'] == cluster_id]
    print(f"\n🔹 Cluster {cluster_id} ({len(membros)} pacientes):")
    print(f"   Idade média: {membros['idade'].mean():.0f} anos")
    print(f"   Consultas média: {membros['total_consultas'].mean():.0f}")
    print(f"   Valor médio: €{membros['valor_total_geral_eur'].mean():,.2f}")
    print(f"   Taxa faltas: {membros['taxa_faltas_pct'].mean():.1f}%")
    print(f"   Taxa conclusão: {membros['taxa_conclusao_pct'].mean():.1f}%")
    # Top tratamentos
    trat_means = membros[existing_trat].mean() if existing_trat else pd.Series()
    if len(trat_means) > 0:
        top_trat = trat_means[trat_means > 0].sort_values(ascending=False)
        if len(top_trat) > 0:
            trat_nomes = [trat_labels[trat_cols.index(c)] for c in top_trat.index]
            pcts = [f"{v*100:.0f}%" for v in top_trat.values]
            print(f"   Tratamentos: {', '.join([f'{n} ({p})' for n, p in zip(trat_nomes, pcts)])}")
