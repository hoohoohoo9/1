import React from "react";
import {
  AbsoluteFill,
  CalculateMetadataFunction,
  Easing,
  Img,
  interpolate,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Caption } from "./PointReveal";

// 릴스2: the 1080×1920 frame is split into stacked panels (2 halves or 3 thirds).
// Each panel holds a photo or a video. All start blurred together and become sharp
// within UNBLUR_SECONDS, then stay sharp until the end. No zoom: the framing never moves.

export type Reels2Item = {
  readonly src: string; // file inside public/
  readonly type: "image" | "video";
};

export type Reels2Props = {
  readonly items: Reels2Item[];
  // Same caption look and position as 릴스1 (e.g. a place name). Empty = none.
  readonly caption?: string;
  // Length of this part in seconds (default 7).
  readonly durationSeconds?: number;
};

export const calculateReels2Metadata: CalculateMetadataFunction<Reels2Props> = ({
  props,
}) => {
  const fps = 30;
  return { durationInFrames: Math.round((props.durationSeconds ?? 7) * fps), fps };
};

export const UNBLUR_SECONDS = 3;
const MAX_BLUR = 30; // px at the start

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.37, 0, 0.63, 1); // gentle ease-in-out

export const Reels2: React.FC<Reels2Props> = ({ items, caption }) => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#000000" }}>
      {items.slice(0, 3).map((item, i, all) => (
        <Panel
          key={i}
          id={i}
          item={item}
          top={(i * 1920) / all.length}
          height={1920 / all.length}
        />
      ))}
      {caption ? <Caption text={caption} /> : null}
    </AbsoluteFill>
  );
};

const Panel: React.FC<{ item: Reels2Item; top: number; height: number; id: number }> = ({
  item,
  top,
  height,
  id,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = [0, UNBLUR_SECONDS * fps];
  const blur = interpolate(frame, t, [MAX_BLUR, 0], { ...clamp, easing: ease });
  const filterId = `reels2-blur-${id}`;
  const style: React.CSSProperties = {
    position: "absolute",
    inset: 0,
    width: "100%",
    height: "100%",
    objectFit: "cover",
    // SVG blur with edgeMode="duplicate": edges stay solid without zooming the picture.
    filter: blur > 0.05 ? `url(#${filterId})` : "none",
  };
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top,
        width: 1080,
        height,
        overflow: "hidden",
      }}
    >
      <svg width="0" height="0" style={{ position: "absolute" }}>
        <filter id={filterId} x="0" y="0" width="100%" height="100%">
          <feGaussianBlur stdDeviation={blur / 2} edgeMode="duplicate" />
        </filter>
      </svg>
      {item.type === "video" ? (
        <OffthreadVideo src={staticFile(item.src)} muted style={style} />
      ) : (
        <Img src={staticFile(item.src)} style={style} />
      )}
    </div>
  );
};
