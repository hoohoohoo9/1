import { Composition } from "remotion";
import { calculatePointRevealMetadata, PointReveal } from "./PointReveal";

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
          title: "골목 풍경 포인트 6",
          secondsPerPoint: 1.2,
          points: [
            { x: 0.38, y: 0.12, w: 0.565, h: 0.16, label: "뭉게구름" },
            { x: 0.405, y: 0.305, w: 0.06, h: 0.11, label: "빨간 철탑" },
            { x: 0.385, y: 0.46, w: 0.305, h: 0.135, label: "하얀 기와집" },
            { x: 0.69, y: 0.49, w: 0.2, h: 0.085, label: "녹슨 표지판", labelPosition: "above" },
            { x: 0.235, y: 0.6, w: 0.355, h: 0.185, label: "하얀 난간" },
            { x: 0.72, y: 0.645, w: 0.28, h: 0.26, label: "줄지은 오토바이" },
          ],
        }}
      />
    </>
  );
};
