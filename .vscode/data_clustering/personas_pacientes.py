"""
===========================================================================
PERSONAS DE PACIENTES — Algoritmos Avançados
===========================================================================
Análise dos 101 pacientes selecionados com:
  1. RFM (Recency, Frequency, Monetary)
  2. GMM (Gaussian Mixture Models)
  3. K-Prototypes (dados numéricos + categóricos)

Output: personas_resultado.csv + gráficos + relatório de personas
===========================================================================
"""

# %% [markdown]
# # 🎯 Personas de Pacientes — Algoritmos Avançados

# %% SETUP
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

df = pd.read_csv('pacientes_selecionados.csv')
print(f"📊 Dataset: {df.shape[0]} pacientes × {df.shape[1]} colunas")


# %% =====================================================================
# ALGORITMO 1: ANÁLISE RFM (Recency, Frequency, Monetary)
# =========================================================================
# Técnica clássica de marketing — classifica cada paciente em 3 dimensões
# com score de 1 (pior) a 5 (melhor). O score combinado define a persona.

print("\n" + "="*60)
print("1. ANÁLISE RFM (Recency, Frequency, Monetary)")
print("="*60)

# R = Recência — dias desde última consulta (MENOR = MELHOR)
# F = Frequência — total de consultas (MAIOR = MELHOR)
# M = Monetário — valor total gasto (MAIOR = MELHOR)

rfm = pd.DataFrame()
rfm['nome'] = df['nome']
rfm['R_valor'] = df['dias_desde_ultima_consulta'].fillna(df['dias_desde_ultima_consulta'].max())
rfm['F_valor'] = df['total_consultas'].fillna(0)
rfm['M_valor'] = df['valor_total_geral_eur'].fillna(0)

# Atribuir scores de 1 a 5 (quintis)
# Para R: INVERSO (menos dias = score maior = melhor)
try:
    rfm['R_score'] = pd.qcut(rfm['R_valor'].rank(method='first'), q=5, labels=[5, 4, 3, 2, 1], duplicates='drop').astype(int)
except Exception:
    rfm['R_score'] = pd.cut(rfm['R_valor'].rank(method='first'), bins=5, labels=[5, 4, 3, 2, 1]).astype(int)
# Para F e M: DIRETO (mais = melhor)
try:
    rfm['F_score'] = pd.qcut(rfm['F_valor'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5], duplicates='drop').astype(int)
except Exception:
    rfm['F_score'] = pd.cut(rfm['F_valor'].rank(method='first'), bins=5, labels=[1, 2, 3, 4, 5]).astype(int)
try:
    rfm['M_score'] = pd.qcut(rfm['M_valor'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5], duplicates='drop').astype(int)
except Exception:
    rfm['M_score'] = pd.cut(rfm['M_valor'].rank(method='first'), bins=5, labels=[1, 2, 3, 4, 5]).astype(int)

# Score RFM combinado (string "555", "111", etc.)
rfm['RFM_score'] = rfm['R_score'].astype(str) + rfm['F_score'].astype(str) + rfm['M_score'].astype(str)
rfm['RFM_total'] = rfm['R_score'] + rfm['F_score'] + rfm['M_score']

# Classificação em Segmentos RFM
def classificar_rfm(row):
    r, f, m = row['R_score'], row['F_score'], row['M_score']
    if r >= 4 and f >= 4 and m >= 4:
        return '⭐ Campeão'
    elif r >= 3 and f >= 3 and m >= 4:
        return '💎 Leal de Alto Valor'
    elif r >= 4 and f >= 1 and m >= 1:
        return '🆕 Recente'
    elif r >= 3 and f >= 3 and m >= 3:
        return '🔄 Fiel'
    elif r >= 3 and f >= 1 and m >= 3:
        return '💰 Potencial'
    elif r <= 2 and f >= 3 and m >= 3:
        return '😴 Adormecido Valioso'
    elif r <= 2 and f >= 3:
        return '⚠️ Em Risco'
    elif r <= 2 and f <= 2 and m <= 2:
        return '❌ Perdido'
    elif r <= 2 and f <= 2:
        return '🔻 A Hibernar'
    else:
        return '📊 Médio'

rfm['Segmento_RFM'] = rfm.apply(classificar_rfm, axis=1)

# Resultados RFM
print("\n📊 Distribuição dos Segmentos RFM:")
seg_counts = rfm['Segmento_RFM'].value_counts()
for seg, count in seg_counts.items():
    pct = count / len(rfm) * 100
    print(f"  {seg}: {count} pacientes ({pct:.0f}%)")

# Estatísticas por segmento
print("\n📊 Perfil Médio por Segmento RFM:")
rfm_perfil = rfm.groupby('Segmento_RFM').agg({
    'R_valor': 'mean',
    'F_valor': 'mean',
    'M_valor': 'mean',
    'RFM_total': 'mean',
    'nome': 'count'
}).round(1)
rfm_perfil.columns = ['Recência (dias)', 'Frequência (consultas)', 'Monetário (€)', 'Score Médio', 'Nº Pacientes']
rfm_perfil = rfm_perfil.sort_values('Score Médio', ascending=False)
print(rfm_perfil.to_string())

# Visualização RFM
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Análise RFM — 101 Pacientes Selecionados', fontsize=15, fontweight='bold')

# Scatter R vs F (cor = M)
sc = axes[0].scatter(rfm['R_valor'], rfm['F_valor'], c=rfm['M_valor'],
                     cmap='RdYlGn', s=80, alpha=0.7, edgecolors='white')
axes[0].set_xlabel('Recência (dias — menor = melhor)')
axes[0].set_ylabel('Frequência (consultas)')
axes[0].set_title('R × F (cor = Monetário)')
plt.colorbar(sc, ax=axes[0], label='Valor (€)')

# Distribuição dos segmentos
seg_counts.plot.barh(ax=axes[1], color='#2196F3', alpha=0.8)
axes[1].set_title('Distribuição dos Segmentos')
axes[1].set_xlabel('Nº Pacientes')

# Heatmap RFM score
rfm_heatmap = rfm.groupby(['R_score', 'F_score']).size().unstack(fill_value=0)
im = axes[2].imshow(rfm_heatmap.values, cmap='YlOrRd', aspect='auto')
axes[2].set_xticks(range(len(rfm_heatmap.columns)))
axes[2].set_xticklabels(rfm_heatmap.columns)
axes[2].set_yticks(range(len(rfm_heatmap.index)))
axes[2].set_yticklabels(rfm_heatmap.index)
axes[2].set_xlabel('Frequência Score')
axes[2].set_ylabel('Recência Score')
axes[2].set_title('Mapa de Calor R × F')
plt.colorbar(im, ax=axes[2], label='Nº Pacientes')
for i in range(len(rfm_heatmap.index)):
    for j in range(len(rfm_heatmap.columns)):
        val = rfm_heatmap.values[i, j]
        if val > 0:
            axes[2].text(j, i, str(val), ha='center', va='center', fontweight='bold',
                        color='white' if val > rfm_heatmap.values.max()/2 else 'black')

plt.tight_layout()
plt.savefig('rfm_analise.png', dpi=150, bbox_inches='tight')
plt.close()
print("\n💾 rfm_analise.png")

# Lista de campeões
campeoes = rfm[rfm['Segmento_RFM'] == '⭐ Campeão']
if len(campeoes) > 0:
    print(f"\n🏆 CAMPEÕES ({len(campeoes)} pacientes):")
    for _, row in campeoes.iterrows():
        print(f"  • {row['nome']} | {int(row['F_valor'])} consultas | €{row['M_valor']:,.2f} | {int(row['R_valor'])} dias")

adormecidos = rfm[rfm['Segmento_RFM'].str.contains('Adormecido|Risco|Hibernar')]
if len(adormecidos) > 0:
    print(f"\n⚠️ REATIVAÇÃO URGENTE ({len(adormecidos)} pacientes):")
    for _, row in adormecidos.iterrows():
        print(f"  • {row['nome']} | {int(row['F_valor'])} consultas | €{row['M_valor']:,.2f} | {int(row['R_valor'])} dias sem vir")


# %% =====================================================================
# ALGORITMO 2: GMM (Gaussian Mixture Models)
# =========================================================================
# Clustering probabilístico — cada paciente tem uma PROBABILIDADE de
# pertencer a cada persona, ao contrário do K-Means que é rígido.

print("\n\n" + "="*60)
print("2. GMM (Gaussian Mixture Models)")
print("="*60)

from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

# Features numéricas
features = [
    'idade', 'anos_como_cliente',
    'total_consultas', 'consultas_concluidas', 'consultas_faltou',
    'taxa_faltas_pct', 'taxa_conclusao_pct',
    'duracao_media_min', 'medicos_distintos', 'dias_desde_ultima_consulta',
    'total_orcamentos', 'orcamentos_aprovados',
    'valor_total_aprovado_eur', 'valor_total_geral_eur',
    'taxa_aprovacao_orcamentos_pct',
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

# Encontrar número ótimo de componentes via BIC/AIC
n_range = range(2, 8)
bics = []
aics = []
for n in n_range:
    gmm_temp = GaussianMixture(n_components=n, covariance_type='full',
                                random_state=42, n_init=5)
    gmm_temp.fit(X)
    bics.append(gmm_temp.bic(X))
    aics.append(gmm_temp.aic(X))
    print(f"  N={n}: BIC={gmm_temp.bic(X):.0f} | AIC={gmm_temp.aic(X):.0f}")

# Gráfico BIC/AIC
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(n_range, bics, 'bo-', linewidth=2, markersize=8, label='BIC')
ax.plot(n_range, aics, 'rs-', linewidth=2, markersize=8, label='AIC')
best_n = list(n_range)[np.argmin(bics)]
ax.axvline(x=best_n, color='green', linestyle='--', alpha=0.7, label=f'Melhor N={best_n}')
ax.set_xlabel('Número de Componentes')
ax.set_ylabel('Score')
ax.set_title('GMM — Seleção de Componentes (BIC/AIC)', fontsize=14, fontweight='bold')
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('gmm_bic_aic.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"\n🎯 Melhor N pelo BIC: {best_n}")

# Aplicar GMM com melhor N
gmm = GaussianMixture(n_components=best_n, covariance_type='full',
                       random_state=42, n_init=5)
gmm.fit(X)
df['cluster_gmm'] = gmm.predict(X)
probas = gmm.predict_proba(X)

# Adicionar probabilidades
for i in range(best_n):
    df[f'prob_persona_{i}'] = probas[:, i].round(3)

print(f"\n📊 Distribuição GMM (N={best_n}):")
print(df['cluster_gmm'].value_counts().sort_index().to_string())

# Identificar pacientes "híbridos" (probabilidade < 80% para qualquer cluster)
max_probas = probas.max(axis=1)
hibridos = df[max_probas < 0.80]
print(f"\n🔀 Pacientes HÍBRIDOS (prob < 80%): {len(hibridos)}")
if len(hibridos) > 0:
    for _, row in hibridos.head(10).iterrows():
        probs_str = ' | '.join([f'P{i}={row[f"prob_persona_{i}"]*100:.0f}%' for i in range(best_n)])
        print(f"  • {row.get('nome', 'N/D')}: {probs_str}")

# Visualização GMM via PCA
pca = PCA(n_components=2)
X_pca = pca.fit_transform(X)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
fig.suptitle(f'GMM — {best_n} Personas', fontsize=15, fontweight='bold')

# Clusters
colors_list = ['#2196F3', '#4CAF50', '#FF9800', '#F44336', '#9C27B0', '#00BCD4', '#795548']
for i in range(best_n):
    mask = df['cluster_gmm'] == i
    ax1.scatter(X_pca[mask, 0], X_pca[mask, 1], c=colors_list[i % len(colors_list)],
               s=80, alpha=0.7, label=f'Persona {i} ({mask.sum()} pac.)', edgecolors='white')
ax1.set_xlabel(f'PC1 ({pca.explained_variance_ratio_[0]*100:.1f}%)')
ax1.set_ylabel(f'PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)')
ax1.set_title('Clusters GMM')
ax1.legend()
ax1.grid(True, alpha=0.2)

# Certeza (max probability)
sc = ax2.scatter(X_pca[:, 0], X_pca[:, 1], c=max_probas, cmap='RdYlGn',
                 s=80, alpha=0.7, edgecolors='white', vmin=0.3, vmax=1.0)
ax2.set_xlabel(f'PC1')
ax2.set_ylabel(f'PC2')
ax2.set_title('Certeza da Classificação')
plt.colorbar(sc, ax=ax2, label='Probabilidade máx.')
ax2.grid(True, alpha=0.2)

plt.tight_layout()
plt.savefig('gmm_clusters.png', dpi=150, bbox_inches='tight')
plt.close()
print("💾 gmm_clusters.png")

# Perfil GMM
print(f"\n📊 Perfil Médio por Persona GMM:")
perfil_cols = [
    'idade', 'total_consultas', 'taxa_faltas_pct', 'taxa_conclusao_pct',
    'dias_desde_ultima_consulta', 'valor_total_geral_eur',
    'fez_estetica', 'fez_implante', 'fez_ortodontia', 'fez_protese',
    'fez_cirurgia', 'fez_periodontologia'
]
perfil_ok = [c for c in perfil_cols if c in df.columns]
perfil_gmm = df.groupby('cluster_gmm')[perfil_ok].mean().round(2)
print(perfil_gmm.T.to_string())


# %% =====================================================================
# ALGORITMO 3: K-PROTOTYPES (Numérico + Categórico)
# =========================================================================
# Combina K-Means (numérico) + K-Modes (categórico) num só algoritmo.
# Permite usar sexo, profissão e outras variáveis categóricas diretamente.

print("\n\n" + "="*60)
print("3. K-PROTOTYPES (Numérico + Categórico)")
print("="*60)

from kmodes.kprototypes import KPrototypes

# Preparar features mistas
num_features = [
    'idade', 'total_consultas', 'taxa_faltas_pct', 'taxa_conclusao_pct',
    'dias_desde_ultima_consulta', 'valor_total_geral_eur',
    'medicos_distintos', 'duracao_media_min',
    'valor_total_aprovado_eur', 'taxa_aprovacao_orcamentos_pct'
]
cat_features = ['sexo']
# Adicionar categorias de tratamento como categóricas (0/1 → "Sim"/"Não")
for tc in ['fez_estetica', 'fez_implante', 'fez_ortodontia', 'fez_protese',
           'fez_cirurgia', 'fez_endodontia', 'fez_periodontologia', 'fez_branqueamento']:
    if tc in df.columns:
        cat_features.append(tc)

num_ok = [f for f in num_features if f in df.columns]
cat_ok = [f for f in cat_features if f in df.columns]
all_features = num_ok + cat_ok

X_mixed = df[all_features].copy()
# Tratar NaN numéricos
for col in num_ok:
    if X_mixed[col].isna().sum() > 0:
        X_mixed[col].fillna(X_mixed[col].median(), inplace=True)
# Tratar NaN categóricos
for col in cat_ok:
    if X_mixed[col].isna().sum() > 0:
        X_mixed[col].fillna('N/D', inplace=True)
    X_mixed[col] = X_mixed[col].astype(str)

# Índices das colunas categóricas
cat_indices = list(range(len(num_ok), len(num_ok) + len(cat_ok)))

print(f"  Features numéricas: {len(num_ok)} | Categóricas: {len(cat_ok)}")

# Testar K de 2 a 6
costs = []
for k in range(2, 7):
    kp = KPrototypes(n_clusters=k, init='Cao', n_init=5, random_state=42, verbose=0)
    kp.fit(X_mixed.values, categorical=cat_indices)
    costs.append(kp.cost_)
    print(f"  K={k}: Custo={kp.cost_:.0f}")

# Melhor K pelo cotovelo
best_k_kp = 3  # Valor padrão razoável para personas
# Heurística: segunda derivada
diffs = np.diff(costs)
diffs2 = np.diff(diffs)
if len(diffs2) > 0:
    best_k_kp = list(range(2, 7))[np.argmax(np.abs(diffs2)) + 1]
    if best_k_kp < 2:
        best_k_kp = 3

print(f"\n🎯 K selecionado: {best_k_kp}")

# Aplicar K-Prototypes
kp_final = KPrototypes(n_clusters=best_k_kp, init='Cao', n_init=10, random_state=42, verbose=0)
df['cluster_kprototypes'] = kp_final.fit_predict(X_mixed.values, categorical=cat_indices)

print(f"\n📊 Distribuição K-Prototypes (K={best_k_kp}):")
print(df['cluster_kprototypes'].value_counts().sort_index().to_string())

# Perfil K-Prototypes
print(f"\n📊 Perfil Numérico por Cluster:")
kp_perfil_num = df.groupby('cluster_kprototypes')[num_ok].mean().round(2)
print(kp_perfil_num.T.to_string())

print(f"\n📊 Perfil Categórico (moda por cluster):")
for cid in sorted(df['cluster_kprototypes'].unique()):
    membros = df[df['cluster_kprototypes'] == cid]
    print(f"\n  Cluster {cid} ({len(membros)} pac.):")
    if 'sexo' in df.columns:
        print(f"    Sexo: {membros['sexo'].value_counts().to_dict()}")
    for tc in ['fez_estetica', 'fez_implante', 'fez_ortodontia', 'fez_protese',
               'fez_cirurgia', 'fez_periodontologia', 'fez_branqueamento']:
        if tc in df.columns:
            pct = membros[tc].mean() * 100
            nome_trat = tc.replace('fez_', '').title()
            if pct > 10:
                print(f"    {nome_trat}: {pct:.0f}%")


# %% =====================================================================
# SÍNTESE: COMPARAÇÃO DOS 3 ALGORITMOS + PERSONAS FINAIS
# =========================================================================

print("\n\n" + "="*60)
print("SÍNTESE — COMPARAÇÃO DOS 3 ALGORITMOS")
print("="*60)

from sklearn.metrics import silhouette_score

print("\n📊 Scores de Validação:")
print(f"  K-Means (do script anterior): ver clustering_pacientes.py")
print(f"  GMM (N={best_n}): Silhouette = {silhouette_score(X, df['cluster_gmm']):.3f}")

# K-Prototypes precisa de dados normalizados para silhouette
scaler_kp = StandardScaler()
X_num_only = scaler_kp.fit_transform(df[num_ok].fillna(0))
print(f"  K-Prototypes (K={best_k_kp}): Silhouette = {silhouette_score(X_num_only, df['cluster_kprototypes']):.3f}")

# Quadro comparativo
print("\n📊 Personas Identificadas:")
print("-"*60)

# GMM personas
for cid in sorted(df['cluster_gmm'].unique()):
    m = df[df['cluster_gmm'] == cid]
    print(f"\n🔹 GMM Persona {cid} ({len(m)} pac.):")
    print(f"   Idade: {m['idade'].mean():.0f} | Consultas: {m['total_consultas'].mean():.0f} | Valor: €{m['valor_total_geral_eur'].mean():,.2f}")
    print(f"   Faltas: {m['taxa_faltas_pct'].mean():.1f}% | Recência: {m['dias_desde_ultima_consulta'].mean():.0f} dias")

# Radar comparativo GMM
radar_features = ['total_consultas', 'valor_total_geral_eur', 'taxa_faltas_pct',
                   'taxa_conclusao_pct', 'dias_desde_ultima_consulta',
                   'fez_estetica', 'fez_implante', 'fez_ortodontia']
radar_labels_list = ['Consultas', 'Valor €', 'Faltas %', 'Conclusão %',
                     'Recência', 'Estética', 'Implante', 'Ortodontia']
radar_ok = [r for r in radar_features if r in df.columns]
radar_lbl = [radar_labels_list[radar_features.index(r)] for r in radar_ok]

if len(radar_ok) >= 3:
    fig, axes_r = plt.subplots(1, best_n, figsize=(6*best_n, 6),
                               subplot_kw={"projection": "polar"})
    if best_n == 1:
        axes_r = [axes_r]
    radar_data = df.groupby('cluster_gmm')[radar_ok].mean()
    r_min, r_max = radar_data.min(), radar_data.max()
    r_range = r_max - r_min
    r_range[r_range == 0] = 1
    radar_norm = (radar_data - r_min) / r_range
    angles = np.linspace(0, 2*np.pi, len(radar_ok), endpoint=False).tolist()
    angles += angles[:1]
    for idx, ax in enumerate(axes_r):
        if idx >= best_n:
            break
        vals = radar_norm.iloc[idx].tolist() + [radar_norm.iloc[idx].iloc[0]]
        ax.plot(angles, vals, 'o-', linewidth=2, color=colors_list[idx % len(colors_list)])
        ax.fill(angles, vals, alpha=0.2, color=colors_list[idx % len(colors_list)])
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(radar_lbl, fontsize=8)
        n_m = (df['cluster_gmm'] == idx).sum()
        ax.set_title(f'Persona {idx}\n({n_m} pac.)', fontsize=12, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig('personas_radar.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("\n💾 personas_radar.png")

# %% Exportar CSV final com TUDO
df_export = df.copy()
# Adicionar segmentos RFM
df_export = df_export.merge(rfm[['nome', 'R_score', 'F_score', 'M_score', 'RFM_score', 'Segmento_RFM']],
                            on='nome', how='left')

df_export.to_csv('personas_resultado.csv', index=False)
print(f"\n💾 personas_resultado.csv ({len(df_export)} registros)")
print("   Contém: cluster_kmeans (do script anterior), cluster_gmm, cluster_kprototypes,")
print("   probabilidades GMM, scores RFM e Segmento_RFM")

# %% RESUMO FINAL PRÁTICO
print("\n\n" + "="*60)
print("📋 RESUMO PRÁTICO — AÇÕES RECOMENDADAS")
print("="*60)

print("""
┌─────────────────────────────────────────────────────────┐
│ ALGORITMO    │ MELHOR PARA                              │
├─────────────────────────────────────────────────────────┤
│ RFM          │ Ações de marketing diretas               │
│              │ (SMS, email, campanhas de reativação)     │
├─────────────────────────────────────────────────────────┤
│ GMM          │ Identificar pacientes "entre perfis"     │
│              │ (híbridos que podem migrar de persona)    │
├─────────────────────────────────────────────────────────┤
│ K-Prototypes │ Incluir sexo e tipo de tratamento        │
│              │ diretamente na segmentação                │
└─────────────────────────────────────────────────────────┘
""")

# Segmentos acionáveis
if len(campeoes) > 0:
    print(f"✅ {len(campeoes)} CAMPEÕES → Programa de fidelidade VIP")
if len(adormecidos) > 0:
    print(f"⚠️  {len(adormecidos)} ADORMECIDOS/EM RISCO → Campanha de reativação urgente")
print(f"📊 {len(hibridos)} HÍBRIDOS (GMM) → Monitorar — podem migrar entre personas")
