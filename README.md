# Reality Capture 360° — Fotogrametria Híbrida (Drone + 360°) & Engenharia Reversa BIM/MCP

**Ferramenta Interativa Online:** [https://tiagojoaor.github.io/reality-capture-360/](https://tiagojoaor.github.io/reality-capture-360/)

Pipeline de levantamento tridimensional e engenharia reversa de estruturas existentes combinando **voo fotogramétrico (DJI)** com **vídeo esférico terrestre 360° (8K)**, seleção automatizada de keyframes por nitidez em Python/OpenCV, reconstrução de nuvem de pontos no **RealityScan** e modelação paramétrica assistida por **Model Context Protocol (MCP)** em Revit, Rhino e Grasshopper.

## Experimentar no Browser (`index.html`)
- **01 · Avaliador de Nitidez Laplaciana & Gerador de Máscara 360°:** teste a deteção de *motion blur* sobre frames equiretangulares 2:1 (aceita upload de imagens 360° próprias) e descarregue a máscara `mascara_operador.png` pronta para o RealityScan / Metashape.
- **02 · Calculadora de Missão Híbrida:** cálculo imediato de GSD aéreo, número de keyframes extraídos, baseline de caminhada e espaço NVMe necessário.
- **03 · Checklist Operacional & Arquitetura MCP:** guia interativo de campo e fluxo `.e57` / `.rcp` → BIM.

## Scripts & Guias
- `extrair_frames_360.py` — Extração inteligente de keyframes via `FFmpeg` + `OpenCV` (máxima variância do Laplaciano por janela temporal) e geração automática de `mascara_operador.png`.
- `checklist_levantamento.md` — Protocolo técnico completo de captura híbrida e alinhamento multi-sensor.

---
*Desenvolvido por [Tiago Rodrigues](https://tiagojoaor.github.io) · Engenharia Civil, Dados & IA para AEC*
