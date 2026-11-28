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
          title: "",
          style: "soft",
          background: "#000000",
          secondsPerPoint: 1.2,
          points: [
            { x: 0.34, y: 0.09, w: 0.64, h: 0.22, label: "뭉게구름" },
            { x: 0.38, y: 0.29, w: 0.11, h: 0.14, label: "빨간 철탑" },
            { x: 0.35, y: 0.44, w: 0.37, h: 0.18, label: "하얀 기와집" },
            { x: 0.66, y: 0.47, w: 0.26, h: 0.13, label: "녹슨 표지판" },
            { x: 0.2, y: 0.57, w: 0.42, h: 0.25, label: "하얀 난간" },
            { x: 0.68, y: 0.61, w: 0.32, h: 0.33, label: "줄지은 오토바이" },
          ],
        }}
      />
    </>
  );
};
