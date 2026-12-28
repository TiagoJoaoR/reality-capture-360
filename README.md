# Reality Capture 360° — Fotogrametria Híbrida (Drone + 360°) & Engenharia Reversa BIM/MCP

> **Caso Real de Campo vs. Edição Pública:** Este pipeline nasceu num levantamento real de engenharia reversa de uma estrutura metálica industrial (voo em malha cruzada DJI Mini 3 + caminhada terrestre em vídeo esférico 8K 360° de ~40 minutos). Por confidencialidade de cliente e dimensão dos ficheiros brutos (>1,7 GB + nuvens `.e57`), apenas o **código Python de curadoria**, o **protocolo operacional** e a **estação interativa web** são publicados neste repositório.

**Experimentar Estação Online:** [https://tiagojoaor.github.io/reality-capture-360/](https://tiagojoaor.github.io/reality-capture-360/) · **Portfólio:** [tiagojoaor.github.io](https://tiagojoaor.github.io/)

---

## O Problema de Engenharia que Resolve
Ao combinar levantamentos aéreos (drone) com caminhadas terrestres em vídeo 360° (8K), extrair frames de forma cega introduz *motion blur* dos passos e inclui o operador/selfie-stick no nadir — degradando o alinhamento fotogramétrico no RealityScan/Metashape.

O script `extrair_frames_360.py` resolve ambos os pontos:
- Divide o vídeo 360° em janelas temporais configuráveis via `FFmpeg` e seleciona automaticamente o frame de **maior Variância do Laplaciano** (máxima nitidez) em cada janela via `OpenCV`.
- Gera automaticamente a máscara `mascara_operador.png` (faixa nadir oculta) compatível com RealityScan / Metashape.
- Integra-se num fluxo completo: **RealityScan → CloudCompare → Autodesk ReCap (`.e57` / `.rcp`) → Modelação Paramétrica em Revit, Rhino & Grasshopper assistida por MCP**.

## Validação & Limitações Conhecidas
- **Sensibilidade da Variância do Laplaciano:** o valor absoluto varia consoante textura e iluminação da cena (estruturas metálicas contra céu limpo têm scores distintos de fachadas texturadas), pelo que o script escolhe o *máximo relativo por janela temporal* em vez de depender apenas de um limiar fixo.
- **Precisão métrica:** fotogrametria passiva sem RTK/GCP exige sempre **barras de escala medidas em campo** (distanciómetro laser entre pilares/arestas fixas) aplicadas no RealityScan (*Define Distance*) antes de exportar para Revit/Rhino.

## Autoria, Contribuições & Uso de Agentes de IA
- **Conceção, Operação de Campo, Protocolo Fotogramétrico & Modelação BIM:** [Tiago Rodrigues](https://github.com/TiagoJoaoR) — planeamento de voo e caminhada 360°, captura real em terreno, definição dos requisitos de máscara e integração no fluxo RealityScan / Revit / Rhino / MCP.
- **Contribuidores Técnicos (Agentes de IA):** [Antigravity / Gemini](https://deepmind.google) — suporte à implementação do script Python (`extrair_frames_360.py`) e construção da estação web interativa `index.html`.
