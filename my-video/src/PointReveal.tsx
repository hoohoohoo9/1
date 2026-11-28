import React from "react";
import {
  AbsoluteFill,
  CalculateMetadataFunction,
  Easing,
  Img,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// A point is a rectangle of the photo, given as fractions (0–1) of its width/height.
export type Point = {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly label: string;
  readonly labelPosition?: "above" | "below"; // optional; picked automatically if omitted
};

export type PointRevealProps = {
  readonly photo: string; // file name inside public/
  readonly photoWidth: number;
  readonly photoHeight: number;
  readonly title: string;
  readonly points: Point[];
  readonly secondsPerPoint: number;
  // "pop": outlined pieces with labels. "soft": borderless pieces that fade in with feathered edges.
  readonly style?: "pop" | "soft";
  readonly background?: string;
};

const INTRO_SECONDS = 0.6;
const REVEAL_SECONDS = 1.2;
const HOLD_SECONDS = 2;

const FONT =
  '"Pretendard", "Noto Sans KR", "Apple SD Gothic Neo", "Malgun Gothic", "WenQuanYi Zen Hei", sans-serif';
const ACCENT = "#ff4d6d";
const INK = "#1d1d1f";

const BOX_WIDTH = 920; // photo width on screen (1080 frame, 80px side margins)
const BOX_TOP = 400;

export const calculatePointRevealMetadata: CalculateMetadataFunction<
  PointRevealProps
> = ({ props }) => {
  const fps = 30;
  const seconds =
    INTRO_SECONDS +
    props.points.length * props.secondsPerPoint +
    REVEAL_SECONDS +
    HOLD_SECONDS;
  return { durationInFrames: Math.ceil(seconds * fps), fps };
};

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export const PointReveal: React.FC<PointRevealProps> = ({
  photo,
  photoWidth,
  photoHeight,
  title,
  points,
  secondsPerPoint,
  style = "pop",
  background = "#ffffff",
}) => {
  const { fps } = useVideoConfig();
  const soft = style === "soft";
  const boxWidth = soft ? 1080 : BOX_WIDTH;
  const boxHeight = (boxWidth * photoHeight) / photoWidth;
  const revealStart = (INTRO_SECONDS + points.length * secondsPerPoint) * fps;

  return (
    <AbsoluteFill style={{ backgroundColor: background, fontFamily: FONT }}>
      {title ? <Title text={title} /> : null}
      <div
        style={{
          position: "absolute",
          left: (1080 - boxWidth) / 2,
          top: soft ? (1920 - boxHeight) / 2 : BOX_TOP,
          width: boxWidth,
          height: boxHeight,
        }}
      >
        <Sequence from={Math.round(revealStart)} layout="none">
          <FullPhoto src={staticFile(photo)} soft={soft} />
        </Sequence>
        {points.map((p, i) => (
          <Sequence
            key={i}
            from={Math.round((INTRO_SECONDS + i * secondsPerPoint) * fps)}
            layout="none"
          >
            <PointPiece
              soft={soft}
              point={p}
              index={i}
              src={staticFile(photo)}
              boxWidth={boxWidth}
              boxHeight={boxHeight}
              revealAt={Math.round(
                revealStart - (INTRO_SECONDS + i * secondsPerPoint) * fps,
              )}
            />
          </Sequence>
        ))}
      </div>
    </AbsoluteFill>
  );
};

const Title: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <div
      style={{
        position: "absolute",
        top: 170,
        left: 80,
        right: 80,
        textAlign: "center",
        fontSize: 84,
        fontWeight: 800,
        color: INK,
        letterSpacing: -2,
        opacity: interpolate(frame, [0, 0.6 * fps], [0, 1], clamp),
        translate: interpolate(frame, [0, 0.6 * fps], ["0px 40px", "0px 0px"], {
          ...clamp,
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        }),
      }}
    >
      {text}
    </div>
  );
};

const FullPhoto: React.FC<{ src: string; soft: boolean }> = ({ src, soft }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <Img
      src={src}
      style={{
        position: "absolute",
        inset: 0,
        width: "100%",
        height: "100%",
        objectFit: "cover",
        borderRadius: soft ? 0 : 32,
        boxShadow: soft ? "none" : "0 30px 80px rgba(0,0,0,0.18)",
        opacity: interpolate(frame, [0, (soft ? 1.6 : REVEAL_SECONDS) * fps], [0, 1], {
          ...clamp,
          easing: Easing.bezier(0.33, 1, 0.68, 1),
        }),
        scale: interpolate(frame, [0, REVEAL_SECONDS * fps], [soft ? 1 : 0.96, 1], {
          ...clamp,
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        }),
      }}
    />
  );
};

const SOFT_EDGE =
  "radial-gradient(ellipse closest-side at center, black 40%, transparent 100%)";

const PointPiece: React.FC<{
  soft: boolean;
  point: Point;
  index: number;
  src: string;
  boxWidth: number;
  boxHeight: number;
  revealAt: number; // frame (local) when the full photo starts appearing
}> = ({ soft, point, index, src, boxWidth, boxHeight, revealAt }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const left = point.x * boxWidth;
  const top = point.y * boxHeight;
  const width = point.w * boxWidth;
  const height = point.h * boxHeight;

  if (soft) {
    return (
      <div
        style={{
          position: "absolute",
          left,
          top,
          width,
          height,
          overflow: "hidden",
          maskImage: SOFT_EDGE,
          WebkitMaskImage: SOFT_EDGE,
          opacity: interpolate(frame, [0, 1.1 * fps], [0, 1], {
            ...clamp,
            easing: Easing.bezier(0.45, 0, 0.55, 1),
          }),
          filter: `blur(${interpolate(frame, [0, 1.1 * fps], [8, 0], clamp)}px)`,
        }}
      >
        <Img
          src={src}
          style={{
            position: "absolute",
            left: -left,
            top: -top,
            width: boxWidth,
            height: boxHeight,
            objectFit: "cover",
            maxWidth: "none",
          }}
        />
      </div>
    );
  }

  const pop = interpolate(frame, [0, 0.5 * fps], [0, 1], {
    ...clamp,
    easing: Easing.spring({ damping: 12, mass: 0.6 }),
  });
  // Piece outline fades out as the whole photo comes in, so the result looks seamless.
  const merge = interpolate(frame, [revealAt, revealAt + REVEAL_SECONDS * fps], [1, 0], clamp);

  // Label goes below the piece when there's room, otherwise above it.
  const labelBelow = point.labelPosition
    ? point.labelPosition === "below"
    : top + height + 90 < boxHeight;
  const labelCenter = Math.min(Math.max(left + width / 2, 150), boxWidth - 150);

  return (
    <>
      <div
        style={{
          position: "absolute",
          left,
          top,
          width,
          height,
          overflow: "hidden",
          borderRadius: 20 * merge,
          outline: `${6 * merge}px solid ${ACCENT}`,
          boxShadow: `0 20px 50px rgba(0,0,0,${0.22 * merge})`,
          opacity: interpolate(frame, [0, 0.2 * fps], [0, 1], clamp),
          scale: pop,
          zIndex: 1,
        }}
      >
        <Img
          src={src}
          style={{
            position: "absolute",
            left: -left,
            top: -top,
            width: boxWidth,
            height: boxHeight,
            objectFit: "cover",
            maxWidth: "none",
          }}
        />
      </div>
      <div
        style={{
          position: "absolute",
          left: labelCenter,
          top: labelBelow ? top + height + 20 : top - 20,
          translate: labelBelow ? "-50% 0" : "-50% -100%",
          display: "flex",
          alignItems: "center",
          gap: 14,
          padding: "12px 26px 12px 14px",
          borderRadius: 999,
          backgroundColor: INK,
          color: "#ffffff",
          fontSize: 44,
          fontWeight: 700,
          whiteSpace: "nowrap",
          zIndex: 2,
          opacity: interpolate(frame, [0.25 * fps, 0.55 * fps], [0, 1], clamp),
          scale: interpolate(frame, [0.25 * fps, 0.55 * fps], [0.7, 1], {
            ...clamp,
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          }),
        }}
      >
        <span
          style={{
            width: 52,
            height: 52,
            borderRadius: 999,
            backgroundColor: ACCENT,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: 32,
          }}
        >
          {index + 1}
        </span>
        {point.label}
      </div>
    </>
  );
};
