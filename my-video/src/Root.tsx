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
    </>
  );
};
