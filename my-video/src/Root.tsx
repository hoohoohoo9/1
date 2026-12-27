import { Composition } from "remotion";
import { calculatePointRevealMetadata, PointReveal } from "./PointReveal";
import { calculateReels2Metadata, Reels2 } from "./Reels2";
import { CaptionPreview } from "./CaptionPreview";
import { CaptionOverlay } from "./CaptionOverlay";
import { calculateReels4Metadata, Reels4 } from "./Reels4";
import { calculateReels7Metadata, Reels7 } from "./Reels7";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="PointReveal"
        component={PointReveal}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
        calculateMetadata={calculatePointRevealMetadata}
        defaultProps={{
          photo: "photo.jpg",
          photoWidth: 1080,
          photoHeight: 1350,
          title: "내 책상 포인트 5",
          secondsPerPoint: 1.2,
          points: [
            { x: 0.39, y: 0.08, w: 0.22, h: 0.18, label: "미니멀 벽시계" },
            { x: 0.27, y: 0.375, w: 0.5, h: 0.27, label: "작업용 노트북" },
            { x: 0.065, y: 0.555, w: 0.2, h: 0.155, label: "아침 커피 한 잔" },
            { x: 0.75, y: 0.325, w: 0.22, h: 0.385, label: "초록 화분", labelPosition: "above" },
            { x: 0.88, y: 0.645, w: 0.1, h: 0.06, label: "스마트폰" },
          ],
        }}
      />
      <Composition
        id="StreetReel"
        component={PointReveal}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
        calculateMetadata={calculatePointRevealMetadata}
        defaultProps={{
          photo: "street.jpg",
          photoWidth: 1500,
          photoHeight: 2000,
          title: "",
          style: "soft",
          background: "#000000",
          secondsPerPoint: 0.6,
          points: [
            { x: 0.4, y: 0.11, w: 0.55, h: 0.17, label: "큰 구름", step: 0 },
            { x: 0.07, y: 0.1, w: 0.3, h: 0.16, label: "왼쪽 구름", step: 0 },
            { x: 0.27, y: 0.2, w: 0.17, h: 0.16, label: "전봇대", step: 1 },
            { x: 0.11, y: 0.27, w: 0.1, h: 0.2, label: "소나무", step: 2 },
            { x: 0.4, y: 0.3, w: 0.08, h: 0.13, label: "빨간 철탑", step: 2 },
            { x: 0.52, y: 0.33, w: 0.25, h: 0.17, label: "뒤 건물들", step: 3 },
            { x: 0.38, y: 0.45, w: 0.32, h: 0.15, label: "하얀 기와집", step: 3 },
            { x: 0.68, y: 0.48, w: 0.24, h: 0.11, label: "녹슨 표지판", step: 4 },
            { x: 0.0, y: 0.47, w: 0.15, h: 0.12, label: "가게 간판", step: 5 },
            { x: 0.12, y: 0.54, w: 0.14, h: 0.07, label: "주차 간판", step: 5 },
            { x: 0.22, y: 0.59, w: 0.38, h: 0.2, label: "하얀 난간", step: 6 },
            { x: 0.85, y: 0.52, w: 0.15, h: 0.12, label: "초록 나무", step: 6 },
            { x: 0.7, y: 0.62, w: 0.3, h: 0.3, label: "오토바이", step: 7 },
            { x: 0.0, y: 0.7, w: 0.55, h: 0.28, label: "골목길", step: 8 },
          ],
        }}
      />
      <Composition
        id="StreetGrid"
        component={PointReveal}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
        calculateMetadata={calculatePointRevealMetadata}
        defaultProps={{
          photo: "street.jpg",
          photoWidth: 1500,
          photoHeight: 2000,
          title: "",
          style: "grid",
          underlay: "blur",
          order: [1, 5, 3, 7, 6, 8, 2, 4, 9],
          background: "#000000",
          secondsPerPoint: 0.55,
          points: [],
        }}
      />
      {/* 릴스1: the standard recipe. scripts/reels1.sh renders it for any photo. */}
      <Composition
        id="Reels1"
        component={PointReveal}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
        calculateMetadata={calculatePointRevealMetadata}
        defaultProps={{
          photo: "street.jpg",
          photoWidth: 1500,
          photoHeight: 2000,
          title: "",
          style: "grid",
          underlay: "blur",
          order: [1, 5, 3, 7, 6, 8, 2, 4, 9],
          background: "#000000",
          secondsPerPoint: 0.55,
          points: [],
          // Ends ~0.3 s after the last tile is in (agreed with the user).
          durationSeconds: 6.77,
          caption: "",
        }}
      />
      {/* 릴스2: three stacked panels, blurred → sharp within 3 s, 7 s total. scripts/reels2.sh */}
      <Composition
        id="Reels2"
        component={Reels2}
        durationInFrames={210}
        fps={30}
        width={1080}
        height={1920}
        calculateMetadata={calculateReels2Metadata}
        defaultProps={{
          items: [
            { src: "reels2/sample-1.jpg", type: "image" as const },
            { src: "reels2/sample-2.jpg", type: "image" as const },
            { src: "reels2/sample-3.jpg", type: "image" as const },
          ],
          caption: "",
          durationSeconds: 7,
        }}
      />
      {/* Render with `npx remotion still CaptionPreview --frame=90` (caption fully faded in). */}
      <Composition
        id="CaptionPreview"
        component={CaptionPreview}
        durationInFrames={120}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ image: "preview/first.png", text: "Budapest", top: 960 }}
      />
      {/* Transparent caption layer used by scripts/reels3.sh -c */}
      <Composition
        id="CaptionOverlay"
        component={CaptionOverlay}
        durationInFrames={1800}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ text: "Budapest", top: 960, size: 93 }}
      />
      {/* 릴스4: viewfinder frame on the whole photo → push → framed part full screen. scripts/reels4.sh */}
      <Composition
        id="Reels4"
        component={Reels4}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
        calculateMetadata={calculateReels4Metadata}
        defaultProps={{ items: [], holdSeconds: 1, pushSeconds: 0.3, background: "#ffffff" }}
      />
      {/* 릴스7: photos pile up behind a big word, then come off. scripts/reels7.sh */}
      <Composition
        id="Reels7"
        component={Reels7}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
        calculateMetadata={calculateReels7Metadata}
        defaultProps={{ photos: [], text: "PORTO" }}
      />
    </>
  );
};
