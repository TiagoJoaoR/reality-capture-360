"""
Extrator de Frames 360º para Fotogrametria (Insta360 X4 Air -> Agisoft Metashape)
--------------------------------------------------------------------------------
Extrai frames de vídeos 360º equirretangulares (exportados do Insta360 Studio)
usando FFmpeg. Se o OpenCV (cv2) estiver instalado, seleciona automaticamente
o frame MAIS NÍTIDO em cada intervalo de tempo (ignorando a parte inferior onde
aparece o operador / selfie stick).

Também pode gerar automaticamente uma máscara PNG compatível com o Metashape
para esconder o operador na parte inferior das fotos esféricas.

Exemplos de utilização:
  python extrair_frames_360.py video_8k.mp4
  python extrair_frames_360.py video_8k.mp4 --intervalo 0.5 --gerar-mascara
  python extrair_frames_360.py ./pasta_videos --formato png --mascara-altura 0.25
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import cv2
    import numpy as np
    TEM_CV2 = True
except ImportError:
    TEM_CV2 = False


EXTENSOES_VIDEO = {".mp4", ".mov", ".mkv", ".avi"}


def verificar_ffmpeg() -> None:
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print("ERRO: 'ffmpeg' ou 'ffprobe' não encontrado no PATH.")
        sys.exit(1)


def obter_info_video(caminho_video: Path) -> tuple[int, int, float]:
    """Devolve (largura, altura, duracao_segundos) via ffprobe."""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height:format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(caminho_video),
    ]
    resultado = subprocess.run(cmd, capture_output=True, text=True, check=True)
    linhas = [l.strip() for l in resultado.stdout.splitlines() if l.strip()]
    largura = int(linhas[0])
    altura = int(linhas[1])
    duracao = float(linhas[2]) if len(linhas) > 2 else 0.0
    return largura, altura, duracao


def calcular_nitidez(caminho_imagem: Path, ignorar_fundo_ratio: float = 0.25) -> float:
    """
    Calcula a nitidez (variância do Laplaciano) ignorando a faixa inferior
    onde normalmente está o operador / selfie stick.
    Redimensiona para largura máx. 1920px para ser muito rápido mesmo em 8K.
    """
    img = cv2.imread(str(caminho_imagem), cv2.IMREAD_GRAYSCALE)
    if img is None:
        return -1.0

    h, w = img.shape
    corte_h = int(h * (1.0 - ignorar_fundo_ratio))
    roi = img[:corte_h, :]

    if w > 1920:
        escala = 1920.0 / w
        roi = cv2.resize(roi, (1920, int(roi.shape[0] * escala)), interpolation=cv2.INTER_AREA)

    return float(cv2.Laplacian(roi, cv2.CV_64F).var())


def gerar_mascara_metashape(
    caminho_saida: Path, largura: int, altura: int, ratio_fundo: float = 0.22
) -> None:
    """
    Gera uma máscara PNG (branco = válido, preto = mascarado) para o Metashape.
    Esconde a zona inferior (nadir / operador / selfie stick).
    """
    if TEM_CV2:
        mascara = np.full((altura, largura), 255, dtype=np.uint8)
        inicio_preto = int(altura * (1.0 - ratio_fundo))
        mascara[inicio_preto:, :] = 0
        cv2.imwrite(str(caminho_saida), mascara)
    else:
        # Fallback usando FFmpeg puro (sem precisar de OpenCV)
        altura_branca = int(altura * (1.0 - ratio_fundo))
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi", "-i", f"color=c=black:s={largura}x{altura}:d=1",
            "-vf", f"drawbox=x=0:y=0:w={largura}:h={altura_branca}:color=white:t=fill",
            "-frames:v", "1",
            str(caminho_saida),
        ]
        subprocess.run(cmd, check=True)


def extrair_fixo(
    video: Path, pasta_saida: Path, intervalo: float, formato: str, qualidade_jpg: int
) -> int:
    """Extrai 1 frame a cada `intervalo` segundos diretamente via FFmpeg."""
    fps = 1.0 / intervalo
    padrao = pasta_saida / f"{video.stem}_%05d.{formato}"

    cmd = [
        "ffmpeg", "-y", "-v", "warning", "-stats",
        "-i", str(video),
        "-vf", f"fps={fps:.6f}",
    ]
    if formato == "jpg":
        cmd += ["-q:v", str(qualidade_jpg)]
    cmd.append(str(padrao))

    subprocess.run(cmd, check=True)
    return len(list(pasta_saida.glob(f"{video.stem}_*.{formato}")))


def extrair_mais_nitidos(
    video: Path,
    pasta_saida: Path,
    intervalo: float,
    candidatos_por_intervalo: int,
    formato: str,
    qualidade_jpg: int,
    ignorar_fundo: float,
) -> int:
    """
    Extrai vários frames candidatos por intervalo, mede a nitidez de cada um
    e guarda apenas o mais nítido de cada janela temporal.
    """
    fps_amostragem = candidatos_por_intervalo / intervalo

    with tempfile.TemporaryDirectory(prefix="frames360_") as tmp_dir:
        tmp_path = Path(tmp_dir)
        padrao_tmp = tmp_path / f"cand_%06d.{formato}"

        print(f"  [1/2] A extrair candidatos ({fps_amostragem:.2f} fps) com FFmpeg...")
        cmd = [
            "ffmpeg", "-y", "-v", "warning", "-stats",
            "-i", str(video),
            "-vf", f"fps={fps_amostragem:.6f}",
        ]
        if formato == "jpg":
            cmd += ["-q:v", str(qualidade_jpg)]
        cmd.append(str(padrao_tmp))
        subprocess.run(cmd, check=True)

        candidatos = sorted(tmp_path.glob(f"cand_*.{formato}"))
        if not candidatos:
            return 0

        print(f"  [2/2] A avaliar nitidez de {len(candidatos)} candidatos (1 melhor a cada {candidatos_por_intervalo})...")
        guardados = 0

        for idx_janela in range(0, len(candidatos), candidatos_por_intervalo):
            grupo = candidatos[idx_janela : idx_janela + candidatos_por_intervalo]
            melhor_img = None
            melhor_score = -1.0

            for img_path in grupo:
                score = calcular_nitidez(img_path, ignorar_fundo_ratio=ignorar_fundo)
                if score > melhor_score:
                    melhor_score = score
                    melhor_img = img_path

            if melhor_img is not None:
                guardados += 1
                destino = pasta_saida / f"{video.stem}_{guardados:05d}.{formato}"
                shutil.move(str(melhor_img), str(destino))

        return guardados


def processar_video(video: Path, args: argparse.Namespace) -> None:
    largura, altura, duracao = obter_info_video(video)
    pasta_saida = (
        Path(args.saida) / video.stem
        if args.saida
        else video.parent / f"{video.stem}_frames"
    )
    pasta_saida.mkdir(parents=True, exist_ok=True)

    print(f"\nVídeo: {video.name} ({largura}x{altura}, {duracao:.1f}s)")
    print(f"Pasta de saída: {pasta_saida}")

    if args.modo == "nitido" and TEM_CV2:
        total = extrair_mais_nitidos(
            video=video,
            pasta_saida=pasta_saida,
            intervalo=args.intervalo,
            candidatos_por_intervalo=args.candidatos,
            formato=args.formato,
            qualidade_jpg=args.qualidade,
            ignorar_fundo=args.mascara_altura,
        )
    else:
        if args.modo == "nitido" and not TEM_CV2:
            print(
                "  [Aviso] OpenCV (cv2) não está instalado — a usar extração fixa via FFmpeg.\n"
                "          Para ativar seleção automática do frame mais nítido, corre:\n"
                "          pip install opencv-python"
            )
        total = extrair_fixo(
            video=video,
            pasta_saida=pasta_saida,
            intervalo=args.intervalo,
            formato=args.formato,
            qualidade_jpg=args.qualidade,
        )

    print(f"  Concluído: {total} frames guardados em {pasta_saida}")

    if args.gerar_mascara:
        caminho_mascara = pasta_saida / "mascara_operador.png"
        gerar_mascara_metashape(
            caminho_mascara, largura, altura, ratio_fundo=args.mascara_altura
        )
        print(
            f"  Máscara Metashape criada: {caminho_mascara} "
            f"(esconde {int(args.mascara_altura * 100)}% inferiores)"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extrai frames de vídeos 360º (Insta360 X4 Air) para o Agisoft Metashape."
    )
    parser.add_argument(
        "entrada",
        help="Ficheiro de vídeo (.mp4/.mov) ou pasta com vídeos exportados do Insta360 Studio.",
    )
    parser.add_argument(
        "-o", "--saida",
        default=None,
        help="Pasta base de saída (por defeito cria '<nome_video>_frames' junto ao vídeo).",
    )
    parser.add_argument(
        "-i", "--intervalo",
        type=float,
        default=1.0,
        help="Intervalo em segundos entre frames guardados (por defeito: 1.0s; usa 0.5s em interiores apertados).",
    )
    parser.add_argument(
        "-m", "--modo",
        choices=["nitido", "fixo"],
        default="nitido",
        help="'nitido' escolhe o melhor frame por intervalo (requer opencv-python); 'fixo' extrai direto.",
    )
    parser.add_argument(
        "-c", "--candidatos",
        type=int,
        default=4,
        help="Nº de frames candidatos avaliados por intervalo no modo 'nitido' (por defeito: 4).",
    )
    parser.add_argument(
        "-f", "--formato",
        choices=["jpg", "png"],
        default="jpg",
        help="Formato de saída: 'jpg' (rápido e leve, recomendado) ou 'png' (sem perdas).",
    )
    parser.add_argument(
        "-q", "--qualidade",
        type=int,
        default=2,
        help="Qualidade JPEG do FFmpeg (2 = máxima qualidade recomendada, 31 = pior).",
    )
    parser.add_argument(
        "--gerar-mascara",
        action="store_true",
        help="Gera também 'mascara_operador.png' para importar no Agisoft Metashape.",
    )
    parser.add_argument(
        "--mascara-altura",
        type=float,
        default=0.22,
        help="Fração inferior da imagem a mascarar/ignorar (por defeito: 0.22 = 22%% inferiores).",
    )

    args = parser.parse_args()
    verificar_ffmpeg()

    caminho = Path(args.entrada)
    if not caminho.exists():
        print(f"ERRO: Caminho não encontrado: {caminho}")
        sys.exit(1)

    if caminho.is_dir():
        videos = sorted(p for p in caminho.iterdir() if p.suffix.lower() in EXTENSOES_VIDEO)
        if not videos:
            print(f"Nenhum vídeo ({', '.join(EXTENSOES_VIDEO)}) encontrado em {caminho}")
            sys.exit(1)
    else:
        videos = [caminho]

    for video in videos:
        processar_video(video, args)


if __name__ == "__main__":
    main()
