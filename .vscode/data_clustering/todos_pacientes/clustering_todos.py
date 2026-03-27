"""
Clustering de TODOS os Pacientes — Instituto Areluna (12.915 pacientes)
"""
import numpy as np
import pandas as pd
import matplotlib
import os
if not os.environ.get('JPY_PARENT_PID'):
    matplotlib.use('Agg')
import matplotlib.pyplot as plt
matplotlib.rcParams['figure.dpi'] = 100
matplotlib.rcParams['font.size'] = 11
import warnings
warnings.filterwarnings('ignore')
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN, MiniBatchKMeans
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score
from sklearn.decomposition import PCA
from sklearn.neighbors import NearestNeighbors
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster

# =========================================================================
# 1. CARREGAMENTO
# =========================================================================
df = pd.read_csv('pacientes_dump.csv')
print(f"📊 Dataset: {df.shape[0]} pacientes × {df.shape[1]} colunas")

# =========================================================================
# 2. EDA
# =========================================================================
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
print("\nRESUMO ESTATÍSTICO:")
print(df[numeric_cols].describe().round(2).to_string())

if 'sexo' in df.columns:
    print("\n🔵 Sexo:", df['sexo'].value_counts().to_dict())
if 'status_paciente' in df.columns:
    print("🟢 Status:", df['status_paciente'].value_counts().to_dict())
if 'idade' in df.columns:
    bins = [0, 25, 35, 45, 55, 65, 100]
    labels_age = ['<25', '25-34', '35-44', '45-54', '55-64', '65+']
    df['faixa_etaria'] = pd.cut(df['idade'], bins=bins, labels=labels_age, right=False)
    print("🎂 Faixa Etária:", df['faixa_etaria'].value_counts().sort_index().to_dict())

trat_cols = ['fez_estetica', 'fez_implante', 'fez_ortodontia', 'fez_protese',
             'fez_cirurgia', 'fez_endodontia', 'fez_periodontologia', 'fez_branqueamento']
trat_labels = ['Estética', 'Implante', 'Ortodontia', 'Prótese',
               'Cirurgia', 'Endodontia', 'Perio', 'Branqueamento']
existing_trat = [c for c in trat_cols if c in df.columns]

fig, axes = plt.subplots(2, 3, figsize=(18, 10))
fig.suptitle('EDA — 12.915 Pacientes', fontsize=16, fontweight='bold')
if 'idade' in df.columns:
    axes[0,0].hist(df['idade'].dropna(), bins=30, color='#2196F3', edgecolor='white', alpha=0.8)
    axes[0,0].set_title('Distribuição de Idade'); axes[0,0].set_xlabel('Idade')
if 'total_consultas' in df.columns:
    axes[0,1].hist(df['total_consultas'], bins=50, color='#4CAF50', edgecolor='white', alpha=0.8)
    axes[0,1].set_title('Total de Consultas'); axes[0,1].set_xlabel('Nº Consultas')
if 'valor_total_geral_eur' in df.columns:
    axes[0,2].hist(df['valor_total_geral_eur'], bins=50, color='#FF9800', edgecolor='white', alpha=0.8)
    axes[0,2].set_title('Valor Total (€)'); axes[0,2].set_xlabel('Valor (€)')
if 'taxa_faltas_pct' in df.columns:
    axes[1,0].hist(df['taxa_faltas_pct'], bins=30, color='#F44336', edgecolor='white', alpha=0.8)
    axes[1,0].set_title('Taxa de Faltas (%)'); axes[1,0].set_xlabel('%')
if existing_trat:
    trat_sums = df[existing_trat].sum()
    trat_sums.index = [trat_labels[trat_cols.index(c)] for c in existing_trat]
    axes[1,1].barh(trat_sums.index, trat_sums.values, color='#9C27B0', alpha=0.8)
    axes[1,1].set_title('Pacientes por Tratamento')
if 'dias_desde_ultima_consulta' in df.columns:
    axes[1,2].hist(df['dias_desde_ultima_consulta'].dropna(), bins=50, color='#607D8B', edgecolor='white', alpha=0.8)
    axes[1,2].set_title('Dias Desde Última Consulta')
plt.tight_layout(); plt.savefig('eda_todos.png', dpi=150, bbox_inches='tight'); plt.close()
print("💾 eda_todos.png")

# =========================================================================
# 3. PRÉ-PROCESSAMENTO
# =========================================================================
features = [
    'idade', 'anos_como_cliente',
    'total_consultas', 'consultas_concluidas', 'consultas_faltou', 'consultas_canceladas',
    'taxa_faltas_pct', 'taxa_cancelamento_pct', 'taxa_conclusao_pct',
    'duracao_media_min', 'medicos_distintos', 'especialidades_distintas',
    'dias_desde_ultima_consulta',
    'total_orcamentos', 'orcamentos_aprovados',
    'valor_total_aprovado_eur', 'valor_total_geral_eur', 'taxa_aprovacao_orcamentos_pct',
    'fez_estetica', 'fez_implante', 'fez_ortodontia', 'fez_protese',
    'fez_cirurgia', 'fez_endodontia', 'fez_periodontologia', 'fez_branqueamento',
    'valor_estetica_eur', 'valor_implante_eur', 'valor_ortodontia_eur',
]
features_ok = [f for f in features if f in df.columns]
X_raw = df[features_ok].copy()
for col in X_raw.columns:
    if X_raw[col].isna().sum() > 0:
        X_raw[col].fillna(X_raw[col].median(), inplace=True)

scaler = StandardScaler()
X = scaler.fit_transform(X_raw)
print(f"\n📐 Matriz normalizada: {X.shape}")

# =========================================================================
# 4. K-MEANS — Elbow + Silhouette
# =========================================================================
print("\n=== K-MEANS ===")
K_range = range(2, 11)
inertias = []
silhouettes = []
for k in K_range:
    km = KMeans(n_clusters=k, n_init=10, random_state=42, max_iter=300)
    km.fit(X)
    inertias.append(km.inertia_)
    sil = silhouette_score(X, km.labels_, sample_size=min(5000, len(X)), random_state=42)
    silhouettes.append(sil)
    print(f"  K={k}: Inércia={km.inertia_:.0f} | Silhueta={sil:.3f}")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle('K Ótimo — 12.915 Pacientes', fontsize=14, fontweight='bold')
ax1.plot(K_range, inertias, 'bo-', linewidth=2, markersize=8)
ax1.set_xlabel('K'); ax1.set_ylabel('Inércia'); ax1.set_title('Elbow'); ax1.grid(True, alpha=0.3)
ax2.plot(K_range, silhouettes, 'rs-', linewidth=2, markersize=8)
ax2.set_xlabel('K'); ax2.set_ylabel('Silhouette'); ax2.set_title('Silhouette'); ax2.grid(True, alpha=0.3)
best_k = list(K_range)[np.argmax(silhouettes)]
ax2.axvline(x=best_k, color='green', linestyle='--', alpha=0.7, label=f'Melhor K={best_k}')
ax2.legend()
plt.tight_layout(); plt.savefig('elbow_silhouette_todos.png', dpi=150, bbox_inches='tight'); plt.close()
print(f"\n🎯 Melhor K: {best_k} (silhouette={max(silhouettes):.3f})")

kmeans = KMeans(n_clusters=best_k, n_init=10, random_state=42)
df['cluster_kmeans'] = kmeans.fit_predict(X)
print("\nDistribuição K-Means:")
print(df['cluster_kmeans'].value_counts().sort_index().to_string())

# PCA 2D
pca = PCA(n_components=2)
X_pca = pca.fit_transform(X)
plt.figure(figsize=(12, 9))
scatter = plt.scatter(X_pca[:, 0], X_pca[:, 1], c=df['cluster_kmeans'],
                      cmap='Set1', s=10, alpha=0.5)
plt.colorbar(scatter, label='Cluster')
plt.xlabel(f'PC1 ({pca.explained_variance_ratio_[0]*100:.1f}%)')
plt.ylabel(f'PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)')
plt.title(f'K-Means (K={best_k}) — PCA 2D — 12.915 Pacientes', fontsize=14, fontweight='bold')
centers_pca = pca.transform(kmeans.cluster_centers_)
for i, c in enumerate(centers_pca):
    plt.annotate(f'C{i}', c, fontsize=14, fontweight='bold', ha='center', va='center',
                bbox={"boxstyle": "round,pad=0.3", "facecolor": "white", "alpha": 0.8})
plt.grid(True, alpha=0.2)
plt.tight_layout(); plt.savefig('kmeans_pca_todos.png', dpi=150, bbox_inches='tight'); plt.close()
print("💾 kmeans_pca_todos.png")

# =========================================================================
# 5. HIERÁRQUICO (amostra de 200 para dendrograma)
# =========================================================================
print("\n=== HIERÁRQUICO ===")
np.random.seed(42)
sample_idx = np.random.choice(len(X), size=min(200, len(X)), replace=False)
X_sample = X[sample_idx]
nomes_sample = df['nome'].values[sample_idx] if 'nome' in df.columns else sample_idx

linkage_matrix = linkage(X_sample, method='ward', metric='euclidean')
plt.figure(figsize=(20, 8))
dendrogram(linkage_matrix, labels=nomes_sample, leaf_rotation=90, leaf_font_size=4,
           color_threshold=linkage_matrix[-best_k+1, 2])
plt.title('Dendrograma (amostra 200 pacientes, Ward)', fontsize=14, fontweight='bold')
plt.xlabel('Pacientes'); plt.ylabel('Distância')
plt.tight_layout(); plt.savefig('dendrograma_todos.png', dpi=150, bbox_inches='tight'); plt.close()
print("💾 dendrograma_todos.png")

# MiniBatchKMeans como proxy para hierárquico no dataset completo
hc_proxy = MiniBatchKMeans(n_clusters=best_k, random_state=42, batch_size=1000)
df['cluster_hierarquico'] = hc_proxy.fit_predict(X)

# =========================================================================
# 6. DBSCAN
# =========================================================================
print("\n=== DBSCAN ===")
nn = NearestNeighbors(n_neighbors=5)
nn.fit(X)
distances, _ = nn.kneighbors(X)
distances = np.sort(distances[:, 4])

plt.figure(figsize=(10, 5))
plt.plot(distances, 'b-', linewidth=0.5)
plt.xlabel('Pacientes (ordenados)'); plt.ylabel('Dist. ao 5º vizinho')
plt.title('k-NN Distance Plot (12.915 pacientes)', fontsize=13, fontweight='bold')
plt.grid(True, alpha=0.3)
plt.tight_layout(); plt.savefig('knn_distance_todos.png', dpi=150, bbox_inches='tight'); plt.close()

eps_auto = np.percentile(distances, 90)
print(f"eps (P90): {eps_auto:.2f}")
dbscan = DBSCAN(eps=eps_auto, min_samples=5)
df['cluster_dbscan'] = dbscan.fit_predict(X)
n_clusters_db = len(set(df['cluster_dbscan'])) - (1 if -1 in df['cluster_dbscan'].values else 0)
n_outliers = (df['cluster_dbscan'] == -1).sum()
print(f"DBSCAN: {n_clusters_db} clusters + {n_outliers} outliers")
print(df['cluster_dbscan'].value_counts().sort_index().head(10).to_string())

# =========================================================================
# 7. VALIDAÇÃO
# =========================================================================
print("\n" + "="*60)
print("COMPARAÇÃO DE ALGORITMOS")
print("="*60)
resultados = {}
resultados['K-Means'] = {
    'Silhouette': silhouette_score(X, df['cluster_kmeans'], sample_size=5000, random_state=42),
    'Calinski-Harabasz': calinski_harabasz_score(X, df['cluster_kmeans']),
    'Davies-Bouldin': davies_bouldin_score(X, df['cluster_kmeans']),
    'Clusters': best_k
}
resultados['MiniBatch'] = {
    'Silhouette': silhouette_score(X, df['cluster_hierarquico'], sample_size=5000, random_state=42),
    'Calinski-Harabasz': calinski_harabasz_score(X, df['cluster_hierarquico']),
    'Davies-Bouldin': davies_bouldin_score(X, df['cluster_hierarquico']),
    'Clusters': best_k
}
mask_db = df['cluster_dbscan'] != -1
if len(set(df.loc[mask_db, 'cluster_dbscan'])) > 1:
    resultados['DBSCAN'] = {
        'Silhouette': silhouette_score(X[mask_db], df.loc[mask_db, 'cluster_dbscan'],
                                       sample_size=min(5000, mask_db.sum()), random_state=42),
        'Calinski-Harabasz': calinski_harabasz_score(X[mask_db], df.loc[mask_db, 'cluster_dbscan']),
        'Davies-Bouldin': davies_bouldin_score(X[mask_db], df.loc[mask_db, 'cluster_dbscan']),
        'Clusters': n_clusters_db
    }
print(pd.DataFrame(resultados).T.round(3).to_string())

# =========================================================================
# 8. PERFIS DOS CLUSTERS
# =========================================================================
print("\n" + "="*60)
print("PERFIS DOS CLUSTERS (K-Means)")
print("="*60)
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
perfil_ok = [c for c in perfil_cols if c in df.columns]
perfil = df.groupby('cluster_kmeans')[perfil_ok].mean().round(2)
print(perfil.T.to_string())

# Radar
radar_features = ['total_consultas', 'valor_total_geral_eur', 'taxa_faltas_pct',
                   'taxa_conclusao_pct', 'dias_desde_ultima_consulta',
                   'fez_estetica', 'fez_implante', 'fez_ortodontia']
radar_labels_list = ['Consultas', 'Valor (€)', 'Faltas (%)', 'Conclusão (%)',
                     'Recência', 'Estética', 'Implante', 'Ortodontia']
radar_ok = [r for r in radar_features if r in df.columns]
radar_lbl = [radar_labels_list[radar_features.index(r)] for r in radar_ok]

if len(radar_ok) >= 3:
    fig, axes_r = plt.subplots(1, best_k, figsize=(6*best_k, 6),
                               subplot_kw={"projection": "polar"})
    if best_k == 1:
        axes_r = [axes_r]
    radar_data = df.groupby('cluster_kmeans')[radar_ok].mean()
    r_min, r_max = radar_data.min(), radar_data.max()
    r_range = r_max - r_min
    r_range[r_range == 0] = 1
    radar_norm = (radar_data - r_min) / r_range
    angles = np.linspace(0, 2*np.pi, len(radar_ok), endpoint=False).tolist()
    angles += angles[:1]
    colors = ['#2196F3', '#4CAF50', '#FF9800', '#F44336', '#9C27B0',
              '#00BCD4', '#795548', '#607D8B', '#E91E63', '#3F51B5']
    for idx, ax in enumerate(axes_r):
        if idx >= best_k:
            break
        vals = radar_norm.iloc[idx].tolist() + [radar_norm.iloc[idx].iloc[0]]
        ax.plot(angles, vals, 'o-', linewidth=2, color=colors[idx % len(colors)])
        ax.fill(angles, vals, alpha=0.2, color=colors[idx % len(colors)])
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(radar_lbl, fontsize=8)
        n_m = (df['cluster_kmeans'] == idx).sum()
        ax.set_title(f'Cluster {idx}\n({n_m} pac.)', fontsize=12, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig('radar_todos.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("💾 radar_todos.png")

# Resumo
print("\n" + "="*60)
print("RESUMO FINAL")
print("="*60)
for cid in sorted(df['cluster_kmeans'].unique()):
    m = df[df['cluster_kmeans'] == cid]
    print(f"\n🔹 Cluster {cid} ({len(m)} pacientes):")
    print(f"   Idade: {m['idade'].mean():.0f} | Consultas: {m['total_consultas'].mean():.0f} | Valor: €{m['valor_total_geral_eur'].mean():,.2f}")
    print(f"   Faltas: {m['taxa_faltas_pct'].mean():.1f}% | Conclusão: {m['taxa_conclusao_pct'].mean():.1f}%")
    if existing_trat:
        t = m[existing_trat].mean()
        top = t[t > 0.01].sort_values(ascending=False)
        if len(top) > 0:
            nms = [trat_labels[trat_cols.index(c)] for c in top.index]
            print(f"   Tratamentos: {', '.join([f'{n} ({v*100:.0f}%)' for n, v in zip(nms, top.values)])}")

# Export
df.to_csv('todos_pacientes_com_clusters.csv', index=False)
print(f"\n💾 todos_pacientes_com_clusters.csv ({len(df)} registros)")
