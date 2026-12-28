# Checklist de Levantamento Fotogramétrico
**Equipamento:** DJI Mini 3 (Comando RC-N1) + Insta360 X4 Air  
**Pipeline:** Agisoft Metashape → Autodesk ReCap / Revit / Rhino + Grasshopper

---

## 1. Preparação Antes de Sair (Em Casa / Escritório)

- [ ] **Baterias a 100%:** Drone (Mini 3), comando RC-N1, telemóvel/tablet, Insta360 X4 Air (+ powerbank se for obra longa).
- [ ] **Cartões microSD formatados e com espaço livre:**
  - Mini 3: recomendado V30 / U3 (ex.: 64–128 GB).
  - X4 Air: vídeo 8K ocupa ~1 GB por minuto — levar cartão de 128–256 GB (V30/A2).
- [ ] **Kit de Escala e Precisão (Obrigatório para Revit/Rhino):**
  - Distanciômetro laser (ex.: Leica Disto / Bosch) ou fita métrica de 5–10 m.
  - Bloco de notas ou telemóvel para anotar medidas + tirar foto de referência dos pontos medidos.
  - *(Opcional mas excelente)* 3 a 6 alvos impressos em A4 (padrão xadrez ou *Coded Targets* gerados no Metashape em `Tools → Markers → Print Markers`) + fita cola de pintor / pesos para não voarem.
- [ ] **Acessórios:** *Selfie stick* invisível para a X4 Air, pano de microfibra para limpar lentes (lentes 360º sujas arruínam o alinhamento).
- [ ] **Meteorologia e Legalidade:**
  - Preferir **dia nublado** (luz difusa, sem sombras duras). Se houver sol, evitar o meio-dia ou horas em que as sombras mudem rápido.
  - Verificar vento (< 25–30 km/h para o Mini 3) e restrições de espaço aéreo (app **Voa na Boa** em Portugal).

---

## 2. Medições de Escala em Campo (Scale Bars)

> Sem isto, o modelo 3D terá escala aproximada (GPS do Mini 3 tem erro de 1–3 m; a X4 Air não tem escala).

- [ ] Escolher **pelo menos 3 distâncias** bem visíveis nas fotos (idealmente nos 3 eixos: X, Y e Z):
  - Exemplo horizontal (X/Y): largura de uma fachada, distância entre dois pilares, ou entre dois alvos colocados no chão.
  - Exemplo vertical (Z): altura de uma porta, pé-direito, ou altura de um pilar.
- [ ] Registar cada distância ao milímetro (ex.: `A–B = 4,825 m`).
- [ ] Tirar uma foto rápida com o telemóvel a marcar onde estão os pontos A, B, C para não haver dúvidas no Metashape.

---

## 3. Captura com DJI Mini 3 (Exterior / Cobertura / Fachadas)

### Definições da Câmara
- [ ] **Modo:** Fotografia (evitar vídeo).
- [ ] **Resolução:** 12 MP (mais rápido a disparar e menos ruído) ou 48 MP apenas se houver muita luz e tempo. Formato **JPG + RAW (DNG)** se quiseres corrigir sombras.
- [ ] **Exposição:** Modo **Manual** (ISO 100–200, obturador ≥ `1/250s` para evitar fotos tremidas).
- [ ] **Balanço de Brancos (WB):** Fixo (ex.: *Cloudy* ou *5500K* — nunca em Auto).
- [ ] **Disparo:** *Timed Shot* a cada **2 segundos** (voo manual lento) ou missão automática em **Dronelink / Litchi Pilot** (usando telemóvel Android ligado ao RC-N1).

### Padrão de Voo (Regra dos 75–80% de Sobreposição)
- [ ] **1. Grelha Nadir (-90º):** Cobrir toda a cobertura e envolvente imediata (margem extra de 20–30% para fora do edifício).
- [ ] **2. Órbita Alta (-45º a -60º):** Volta completa ao edifício captando cobertura + parte superior das fachadas.
- [ ] **3. Órbita Baixa (-20º a -35º):** Volta mais próxima para detalhes das fachadas, janelas e ligações ao solo (isto ajuda o Metashape a alinhar o drone com a X4 Air!).
- [ ] **4. Fotos de Ligação (Transição):** Se vais juntar interior + exterior, garante fotos do drone a apontar para portas/entradas abertas.

---

## 4. Captura com Insta360 X4 Air (Interiores / Rés-do-Chão / Detalhes)

### Definições da Câmara
- [ ] **Modo:** Vídeo 360º em **8K a 30 fps** (ou *Interval Photo* 29 MP a cada 1–2s para espaços pequenos com máxima qualidade).
- [ ] **Exposição:** Se possível, bloquear **WB** e manter obturador rápido (≥ `1/200s` em exterior; ≥ `1/100s` em interior bem iluminado para evitar *motion blur*).
- [ ] **Estabilização:** FlowState ativo (facilita o nivelamento horizontal).

### Técnica de Caminhada
- [ ] Montar a X4 Air no *selfie stick* **acima da cabeça** (reduz a tua silhueta e melhora a visão sobre mesas/móveis).
- [ ] **Caminhar devagar e de forma contínua**, sem movimentos bruscos de pulso.
- [ ] **Ligação Exterior ↔ Interior:** Começa fora do edifício (onde o drone também vê), entra lentamente pela porta (fazendo uma pausa de 1–2 segundos no limiar da porta) e percorre o interior.
- [ ] **Em cada divisão:** Faz um percurso em "loop" fechado (passando perto das paredes a ~1–1,5 m de distância) e volta a passar pelo corredor/porta de entrada para fechar o ciclo.
- [ ] **Atenção a espelhos, vidros e superfícies brancas lisas:** São o ponto fraco da fotogrametria — passa mais devagar nessas zonas ou coloca temporariamente um objeto/alvo no chão para dar referência visual.

---

## 5. Pós-Produção Rápida (No Portátil)

### Passo A — Preparar Ficheiros da X4 Air
1. Abrir os ficheiros `.insv` no **Insta360 Studio**.
2. Exportar em **360º Equirretangular** (MP4 / ProRes, 8K, bitrate alto, *Stitching: Optical Flow* ou *AI Stitch*).
3. Correr o script `extrair_frames_360.py` nesta pasta para extrair os frames mais nítidos + a máscara automática do operador.

### Passo B — Agisoft Metashape
1. Verificar GPU em `Tools → Preferences → GPU` (RTX 5070 Ti ativa, CPU desmarcado).
2. Importar fotos do Mini 3 num **Camera Group** (`Drone`) e frames da X4 Air noutro (`360`).
3. Em `Tools → Camera Calibration`, mudar o grupo `360` de `Frame` para **`Spherical`**.
4. Importar a máscara gerada (`mascara_operador.png`) no grupo `360` (`File → Import → Import Masks → From File`, aplicar ao grupo).
5. **Align Photos** (*High*, *Generic preselection* ativo).
6. Colocar **Markers** nos pontos medidos em campo → criar **Scale Bars** com as distâncias reais → **Optimize Cameras**.
7. Gerar **Point Cloud** e/ou **Model (Depth Maps)** + **Orthomosaic** (planta de cobertura e alçados de fachadas).

### Passo C — Exportação para Revit / Rhino / Grasshopper
- **Revit:** Exportar Point Cloud em `.e57` → converter no **Autodesk ReCap** para `.rcp` → `Insert → Point Cloud` no Revit.
- **Rhino / Grasshopper:** Importar `.e57` (nuvem) ou `.obj` (malha) diretamente; usar `ShrinkWrap` (Rhino 8), `Cockroach` (GH) e `CloudCompare` para limpeza/subsampling.
